from aiogram.fsm.state import StatesGroup, State


class DebtForm(StatesGroup):
    debt_type = State()
    name = State()  # Состояние для имени
    currency = State()  # Состояние для валюты
    currency_manual = State()  # Ожидание ввода валюты вручную
    amount = State()  # Состояние для суммы
    description = State()  # Состояние для описания
    EDIT_AMOUNT = State()  # Состояние для редактирования суммы


class Form(StatesGroup):
    timezone_choice = State()
    waiting_for_timezone = State()
