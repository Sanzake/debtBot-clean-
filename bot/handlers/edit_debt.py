from aiogram import types
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram import Dispatcher

from database.db import update_debt_amount, get_debt_by_id
from bot.keyboards.inline import generate_debt_menu
from bot.handlers.states import DebtForm


async def edit_debt(callback_query: CallbackQuery, state: FSMContext):
    """
    Начальный этап редактирования долга. Пользователь выбирает долг для редактирования.
    """
    # Подтверждаем получение callback-запроса
    await callback_query.answer()

    # Получаем ID долга из callback_data
    _, debt_id = callback_query.data.split(":")
    debt_id = int(debt_id)

    # Сохраняем ID долга в user_data для дальнейшего использования
    await state.update_data(debt_id=debt_id)

    # Отправляем запрос на новую сумму
    await callback_query.message.edit_text("Введите новую сумму долга:")
    await state.set_state(DebtForm.EDIT_AMOUNT)


async def edit_debt_amount(message: types.Message, state: FSMContext):
    """
    Обработчик для ввода новой суммы долга.
    """
    new_amount_text = message.text

    try:
        # Преобразуем введенную сумму в число
        new_amount = float(new_amount_text)
    except ValueError:
        # Если введенная сумма не является числом
        await message.reply("Ошибка! Сумма должна быть числом! Введите сумму еще раз.")
        return

    if new_amount <= 0:
        await message.reply("Ошибка! Сумма должна быть положительным числом. Введите сумму еще раз.")
        return

    # Получаем ID долга из состояния FSM
    user_data = await state.get_data()
    debt_id = user_data['debt_id']

    # Обновляем сумму в базе данных
    update_debt_amount(debt_id, new_amount)

    # Получаем обновленный долг из базы данных
    debt = get_debt_by_id(debt_id)
    debtor, amount, currency, description, date = debt[2], debt[3], debt[4], debt[5], debt[6]

    # Отправляем сообщение с обновленной информацией о долге
    response = (
        f"Долг обновлен:\n"
        f"Должник: {debtor}\n"
        f"Сумма: {new_amount} {currency}\n"
        f"Описание: {description}\n"
        f"Дата: {date}"
    )
    await state.update_data(current_debtor=debtor)

    # Генерируем клавиатуру для редактирования или удаления долга
    keyboard = generate_debt_menu(debt_id)
    await message.reply(response, reply_markup=keyboard)


def register_edit_debt(dp: Dispatcher):
    dp.callback_query.register(edit_debt, lambda callback_query: callback_query.data.startswith("edit:"))
    dp.message.register(edit_debt_amount, StateFilter(DebtForm.EDIT_AMOUNT))
