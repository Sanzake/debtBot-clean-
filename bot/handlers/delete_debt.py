from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from aiogram import Dispatcher

from database.db import delete_debt_by_id, get_debts
from bot.keyboards.inline import generate_debtors_keyboard


async def delete_debt(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    # Получаем ID долга из callback_data
    _, debt_id = callback.data.split(":")
    debt_id = int(debt_id)

    # Удаляем долг из базы данных
    delete_debt_by_id(debt_id)

    user_data = await state.get_data()
    debt_type = user_data.get("debt_type")

    # Обновляем список долгов
    user_id = callback.from_user.id  # Получаем ID пользователя
    debts = get_debts(user_id)

    if debt_type == "Мне должны":
        filtered_debts = [debt for debt in debts if debt[3] > 0]
        header = "Список долгов, которые должны вам:"
    else:
        filtered_debts = [debt for debt in debts if debt[3] < 0]
        header = "Список долгов, которые вы должны:"

    if not filtered_debts:
        if debt_type == "Мне должны":
            await callback.message.edit_text("Поздравляю, у вас нет долгов, которые вам должны!")
        else:
            await callback.message.edit_text("Поздравляю, вы никому ничего не должны!")
        return

    # Пересчитываем суммы по должникам
    debtor_sums = {}
    for debt in filtered_debts:
        name = debt[2]
        currency = debt[4]
        amount = debt[3]
        key = (name, currency)
        debtor_sums[key] = debtor_sums.get(key, 0) + amount

    # Генерируем клавиатуру с должниками
    keyboard = generate_debtors_keyboard(debtor_sums)

    # Обновляем текст и клавиатуру сообщения
    await callback.message.edit_text(f"Долг был удален.\n{header}", reply_markup=keyboard)


def register_delete_debt(dp: Dispatcher):
    dp.callback_query.register(delete_debt, lambda callback_query: callback_query.data.startswith("delete:"))
