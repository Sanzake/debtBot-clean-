from aiogram import Dispatcher

from bot.handlers.add_debt import register_add_debt
from bot.handlers.commands import register_command_handlers
from bot.handlers.delete_debt import register_delete_debt
from bot.handlers.edit_debt import register_edit_debt
from bot.handlers.view_debts import register_debt_handlers
from bot.handlers.errors import register_default_handler


def register_handlers(dp: Dispatcher):
    register_command_handlers(dp)
    register_add_debt(dp)
    register_debt_handlers(dp)
    register_delete_debt(dp)
    register_edit_debt(dp)
    register_default_handler(dp)
