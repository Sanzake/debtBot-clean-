from aiogram import types, Dispatcher


async def unknown_message(message: types.Message):
    await message.reply("Ошибка! Пожалуйста, используйте доступные команды или кнопки:")


def register_default_handler(dp: Dispatcher):
    dp.message.register(unknown_message)
