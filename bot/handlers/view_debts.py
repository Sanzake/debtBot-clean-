from aiogram.types import CallbackQuery
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram import Dispatcher
from datetime import datetime, timedelta, timezone

from bot.handlers.commands import cancel
from bot.keyboards.replay import get_debt_type_keyboard
from database.db import get_debts, get_debt_by_id, get_timezone
from bot.keyboards.inline import *


def get_local_time(user_id):
    tz_offset = get_timezone(user_id)  # Получаем смещение часового пояса
    if tz_offset is None:
        return datetime.now(timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S")  # Если не найден часовой пояс, возвращаем UTC время

    utc_time = datetime.now(timezone.utc)

    # Применяем смещение часового пояса (в часах)
    offset = timedelta(hours=tz_offset)
    local_time = utc_time + offset
    return local_time.strftime("%Y-%m-%d %H:%M:%S")


# Просмотр долгов
async def view_debts(message: types.Message):
    await message.answer(
        "Выберите категорию долгов:",
        reply_markup=get_debt_type_keyboard
    )


async def show_filtered_debts(message: types.Message, state: FSMContext):
    user_id = message.from_user.id  # Используем message.from_user.id по умолчанию

    if message.text in ["Я должен", "Мне должны"]:
        debt_type = message.text
        await state.update_data(debt_type=debt_type, user_id=user_id)  # Сохраняем тип долга в состоянии
    else:
        # Если пришли через кнопку назад, достаём debt_type из состояния
        user_data = await state.get_data()
        debt_type = user_data.get("debt_type")
        user_id = user_data.get("user_id")

    debts = get_debts(user_id)
    if not debt_type:  # Если debt_type не найден в состоянии
        await message.answer("Ошибка! Тип долгов не найден. Пожалуйста, выберите категорию снова:")
        return

    if debt_type == "Мне должны":
        filtered_debts = [debt for debt in debts if debt[3] > 0]
        if not filtered_debts:
            await message.answer("У вас нет долгов, которые должны вам!")
            return
        header = "Список долгов, которые должны вам:"
    else:
        filtered_debts = [debt for debt in debts if debt[3] < 0]  # Только отрицательные суммы
        if not filtered_debts:
            await message.answer("У вас нет долгов, которые вы должны!")
            return
        # Убираем минус при отображении
        filtered_debts = [(debt[0], debt[1], debt[2], abs(debt[3]), debt[4], debt[5], debt[6]) for debt in
                          filtered_debts]

        header = "Список долгов, которые вы должны:"

    debtor_sums = {}
    for debt in filtered_debts:
        name = debt[2]
        currency = debt[4]
        amount = debt[3]
        key = (name, currency)
        debtor_sums[key] = debtor_sums.get(key, 0) + amount

    keyboard = generate_debtors_keyboard(debtor_sums)
    await message.answer(header, reply_markup=keyboard)


async def handle_back_to_debtors(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()
    await show_filtered_debts(callback_query.message, state)


# Получаем долги конкретного должника и обновляем состояние с клавиатурой.
async def show_debtor_debts(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()

    _, debtor_name = callback_query.data.split(":")
    user_id = callback_query.from_user.id

    # Получаем debt_type из состояния
    user_data = await state.get_data()
    debt_type = user_data.get("debt_type")

    # Получаем долги и сразу обрабатываем их
    await get_debtor_debts_by_name(user_id, debtor_name, state, callback_query, debt_type)


async def get_debtor_debts_by_name(user_id, debtor_name, state, callback_query, debt_type):
    debts = get_debts(user_id)  # Получаем все долги пользователя

    # Фильтруем долги по имени должника и debt_type
    if debt_type == "Мне должны":
        debtor_debts = [debt for debt in debts if debt[2] == debtor_name and debt[3] > 0]
    else:
        debtor_debts = [debt for debt in debts if debt[2] == debtor_name and debt[3] < 0]  # Только отрицательные суммы

    # Обновляем состояние с именем должника
    await state.update_data(current_debtor=debtor_name)

    keyboard = generate_debt_keyboard(debtor_debts)

    await callback_query.message.edit_text(f"Долги {debtor_name}:", reply_markup=keyboard)

    return debtor_debts  # Возвращаем долги должника


# Обработчик для возврата к списку долгов определенного должника.
async def handle_back_to_debts(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()

    # Получаем имя должника из состояния
    user_data = await state.get_data()
    debtor_name = user_data.get("current_debtor")
    debt_type = user_data.get("debt_type")

    # Получаем долги и сразу обрабатываем их
    await get_debtor_debts_by_name(callback_query.from_user.id, debtor_name, state, callback_query, debt_type)


# Просмотр деталей долга
async def show_debt_details(callback_query: CallbackQuery):
    await callback_query.answer()

    _, debt_id = callback_query.data.split(":")
    debt_id = int(debt_id)
    debt = get_debt_by_id(debt_id)
    if not debt:
        await callback_query.message.edit_text("Ошибка: долг не найден.")
        return

    debtor, amount, currency, description, date = debt[2], abs(debt[3]), debt[4], debt[5], debt[6]

    user_id = callback_query.from_user.id
    local_time = get_local_time(user_id)  # Время в локальном часовом поясе пользователя

    response = (
        f"Долг:\n"
        f"Должник: {debtor}\n"
        f"Сумма: {amount} {currency}\n"
        f"Описание: {description}\n"
        f"Дата: {local_time}"
    )
    keyboard = generate_debt_menu(debt_id)
    await callback_query.message.edit_text(response, reply_markup=keyboard)


def register_debt_handlers(dp: Dispatcher):
    dp.message.register(view_debts, lambda message: message.text == "Посмотреть долги")
    dp.message.register(show_filtered_debts, lambda message: message.text in ["Я должен", "Мне должны"])
    dp.message.register(cancel, lambda message: message.text == "Отмена")
    dp.callback_query.register(show_debtor_debts, lambda callback_query: callback_query.data.startswith("debtor:"))
    dp.callback_query.register(show_debt_details, lambda callback_query: callback_query.data.startswith("debt:"))
    dp.callback_query.register(handle_back_to_debtors, lambda callback_query: callback_query.data == "back_to_debtors")
    dp.callback_query.register(handle_back_to_debts, lambda callback_query: callback_query.data == "back_to_debts")
