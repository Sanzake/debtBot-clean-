from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def generate_debtors_keyboard(debtor_sums):
    buttons = [
        [
            InlineKeyboardButton(
                text=f"{name} ({currency}) - {total:.2f}",
                callback_data=f"debtor:{name}"
            )
        ]
        for (name, currency), total in debtor_sums.items()
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def generate_debt_keyboard(debts):
    buttons = [
        [
            InlineKeyboardButton(
                text=f"{abs(debt[3])} {debt[4]}",
                callback_data=f"debt:{debt[0]}"
            )
        ]
        for debt in debts
    ]
    buttons.append([
        InlineKeyboardButton(
            text="Назад",
            callback_data="back_to_debtors"
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def generate_debt_menu(debt_id):
    buttons = [
        [
            InlineKeyboardButton(
                text="Редактировать",
                callback_data=f"edit:{debt_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="Удалить",
                callback_data=f"delete:{debt_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="Назад",
                callback_data="back_to_debts"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
