from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command, StateFilter
from aiogram import Dispatcher

from bot.handlers.commands import cancel
from bot.handlers.errors import unknown_message
from database.db import add_debt
from bot.keyboards.replay import mainmenu_keyboard, get_cancel_button, get_currency_keyboard, get_debt_type_keyboard
from bot.handlers.states import DebtForm


# Стартовая команда для начала диалога
async def start_debt_conversation(message: types.Message, state: FSMContext):
    await message.answer(
        "Выберите тип долга:",
        reply_markup=get_debt_type_keyboard
    )
    await state.set_state(DebtForm.debt_type)


async def get_debt_type(message: types.Message, state: FSMContext):
    if message.text == 'Отмена':
        await cancel(message, state)
        return

    if message.text not in ["Я должен", "Мне должны"]:
        await unknown_message(message)
        return

    debt_type = "owe" if message.text == "Я должен" else "owed"
    await state.update_data(debt_type=debt_type)

    await message.answer(
        "Введите имя должника:",
        reply_markup=get_cancel_button
    )

    await state.set_state(DebtForm.name)


# Получение имени должника
async def get_name(message: types.Message, state: FSMContext):
    if message.text == 'Отмена':
        await cancel(message, state)
        return

    await state.update_data(name=message.text)
    await message.answer(
        'Выберите валюту или нажмите "Ввести вручную":',
        reply_markup=get_currency_keyboard
    )
    await state.set_state(DebtForm.currency)  # Исправлено: Используем set_state


# Получение валюты
async def get_currency(message: types.Message, state: FSMContext):
    user_choice = message.text
    if user_choice == 'Отмена':
        await cancel(message, state)
        return

    # Если выбрана валюта из предложенного списка
    elif user_choice in ["USD", "ILS"]:
        await state.update_data(currency=user_choice)
        await message.answer(
            'Введите сумму:',
            reply_markup=get_cancel_button
        )
        await state.set_state(DebtForm.amount)  # Переходим к вводу суммы

    # Если выбрана опция "Ввести вручную"
    elif user_choice == "Ввести вручную":
        await message.answer(
            'Введите валюту вручную:',
            reply_markup=get_cancel_button
        )
        await state.set_state(DebtForm.currency_manual)  # Ожидаем ввод валюты вручную

    else:
        await message.answer(
            'Ошибка! Пожалуйста, выберите валюту из предложенного списка или нажмите "Ввести вручную".'
        )


# Новый обработчик для ввода валюты вручную
async def get_currency_manual(message: types.Message, state: FSMContext):
    user_currency = message.text
    await state.update_data(currency=user_currency)  # Сохраняем введенную вручную валюту
    await message.answer(
        'Введите сумму:',
        reply_markup=get_cancel_button
    )
    await state.set_state(DebtForm.amount)  # Переходим к вводу суммы


# Получение суммы долга
async def get_amount(message: types.Message, state: FSMContext):
    if message.text == 'Отмена':
        await cancel(message, state)
        return

    try:
        amount = float(message.text)

        if amount <= 0:
            await message.answer("Ошибка! Введите положительное число.")
            return

        user_data = await state.get_data()
        debt_type = user_data.get("debt_type")

        if debt_type == "owe":
            amount = -abs(amount)

        await state.update_data(amount=amount)
        await message.answer(
            'Введите описание:',
            reply_markup=get_cancel_button
        )
        await state.set_state(DebtForm.description)
    except ValueError:
        await message.answer('Ошибка! Сумма должна быть числом! Введите сумму еще раз.')


# Получение описания долга
async def get_description(message: types.Message, state: FSMContext):
    if message.text == 'Отмена':
        await cancel(message, state)
        return

    user_data = await state.get_data()
    debtor_name = user_data['name']
    amount = user_data['amount']
    currency = user_data['currency']
    description = message.text
    user_id = message.from_user.id  # Получаем user_id

    # Здесь добавляем долг в БД
    add_debt(user_id, debtor_name, amount, currency, description)

    await message.answer('Долг записан!', reply_markup=mainmenu_keyboard)
    await state.clear()


# Регистрация обработчиков
def register_add_debt(dp: Dispatcher):
    dp.message.register(start_debt_conversation, lambda message: message.text == "Добавить долг")
    dp.message.register(get_debt_type, StateFilter(DebtForm.debt_type))
    dp.message.register(get_name, StateFilter(DebtForm.name))
    dp.message.register(get_currency, StateFilter(DebtForm.currency))
    dp.message.register(get_currency_manual, StateFilter(DebtForm.currency_manual))
    dp.message.register(get_amount, StateFilter(DebtForm.amount))
    dp.message.register(get_description, StateFilter(DebtForm.description))
    dp.message.register(cancel, Command("cancel"), StateFilter("*"))
