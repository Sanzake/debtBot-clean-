from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

mainmenu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Добавить долг"), KeyboardButton(text="Посмотреть долги")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

get_cancel_button = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Отмена")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

get_currency_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="USD"), KeyboardButton(text="ILS")],
        [KeyboardButton(text="Ввести вручную")],
        [KeyboardButton(text="Отмена")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)


def get_utc_keyboard():
    # Генерируем кнопки для выбора часового пояса от UTC-12 до UTC+14
    buttons = [
        [KeyboardButton(text=f"UTC{offset:+d}") for offset in range(i, min(i + 6, 15))]
        for i in range(-12, 15, 6)
    ]
    buttons.append([KeyboardButton(text="Назад")])
    keyboard = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)
    return keyboard


get_location_or_utc_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Отправить локацию", request_location=True)],
        [KeyboardButton(text="Выбрать часовой пояс вручную")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

get_debt_type_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Я должен"), KeyboardButton(text="Мне должны")],
        [KeyboardButton(text="Отмена")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)
