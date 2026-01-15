import re
import pytz

from aiogram import Dispatcher
from aiogram.fsm.context import FSMContext
from aiogram import types
from aiogram.filters import Command, StateFilter

from timezonefinder import TimezoneFinder
from datetime import datetime

from bot.keyboards.replay import mainmenu_keyboard, get_location_or_utc_keyboard, get_utc_keyboard
from database.db import add_or_update_timezone
from bot.handlers.states import Form


async def start_command(message: types.Message, state: FSMContext):
    user_name = message.from_user.first_name or message.from_user.username or "друг"

    await message.answer(
        f'Привет, {user_name}! Как ты хочешь выбрать свой часовой пояс?\n'
        'Это нужно для корректной записи времени долга:',
        reply_markup=get_location_or_utc_keyboard
    )
    await state.set_state(Form.timezone_choice)


async def handle_timezone_choice(message: types.Message, state: FSMContext):
    if message.text == "Выбрать часовой пояс вручную":
        await message.answer("Пожалуйста, выберите ваш часовой пояс:", reply_markup=get_utc_keyboard())
        await state.set_state(Form.waiting_for_timezone)

    elif message.content_type == types.ContentType.LOCATION:
        latitude = message.location.latitude
        longitude = message.location.longitude

        # Используем библиотеку timezonefinder для нахождения часового пояса
        tz_finder = TimezoneFinder()
        timezone_str = tz_finder.timezone_at(lng=longitude, lat=latitude)

        if timezone_str:
            # Преобразуем в часовой пояс UTC
            tz = pytz.timezone(timezone_str)
            local_time = datetime.now(tz)
            utc_offset = round(local_time.utcoffset().total_seconds() / 3600)  # Округляем до целого числа
            user_timezone = f"UTC{utc_offset:+d}"

            # Сохраняем часовой пояс пользователя
            user_id = message.from_user.id
            add_or_update_timezone(user_id, int(utc_offset))

            await message.answer(f'Ваш часовой пояс {user_timezone} определен по локации и сохранен.',
                                 reply_markup=mainmenu_keyboard)
        else:
            await message.answer("Не удалось определить ваш часовой пояс по локации. Вы можете выбрать его вручную.",
                                 reply_markup=get_utc_keyboard())

        await state.clear()
    else:
        await message.answer("Пожалуйста, выберите один из предложенных вариантов.")


async def handle_timezone_selection(message: types.Message, state: FSMContext):
    if message.text == "Назад":
        await start_command(message, state)
        return

    if not re.match(r"^UTC([+-]?\d+)$", message.text):
        await message.answer("Ошибка! Пожалуйста, используйте доступные команды или кнопки:",
                             reply_markup=get_utc_keyboard())
        return

    timezone = message.text  # Считываем выбранный часовой пояс

    tz_offset = int(timezone.replace("UTC", "").replace(":", ""))

    user_id = message.from_user.id
    add_or_update_timezone(user_id, tz_offset)

    await message.answer(f'Ваш часовой пояс {timezone} выбран и сохранен.', reply_markup=mainmenu_keyboard)

    await state.clear()


# Отмена операции
async def cancel(message: types.Message, state: FSMContext):
    await message.answer(
        'Операция отменена.',
        reply_markup=mainmenu_keyboard
    )
    await state.clear()


def register_command_handlers(dp: Dispatcher):
    dp.message.register(start_command, Command("start"))
    dp.message.register(handle_timezone_choice, StateFilter(Form.timezone_choice))
    dp.message.register(handle_timezone_selection, StateFilter(Form.waiting_for_timezone))
