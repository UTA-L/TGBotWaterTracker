from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

import asyncio
import datetime

import app.keyboards as kb
import app.database.request as rq

from app.config import TOKEN
from aiogram import Bot

bot = Bot(token=TOKEN)


async def send_reminder(user_id):  # отправка напоминаний
    while True:
        now = datetime.datetime.now()
        reminder_time = await rq.get_timing(user_id)

        if reminder_time is not None:
            now_time = now.time()
            reminder_time_obj = datetime.datetime.strptime(reminder_time, "%H:%M").time()

            if now_time.hour == reminder_time_obj.hour and now_time.minute == reminder_time_obj.minute:
                await bot.send_message(chat_id=user_id, text="💧 Пора попить воды! 💧")
            await asyncio.sleep(60)
        else:
            break


Tasks = {}  # словарь с корутинами отправки напоминаний


async def loading_bot_reminds():  # запуск корутин отправки напоминаний при запуске бота
    table = await rq.get_table()
    for user_id in table:
        task = asyncio.create_task(send_reminder(user_id))
        Tasks[user_id] = task


router = Router()


class Reg(StatesGroup):
    weight = State()
    timing = State()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await rq.set_user(message.from_user.id)
    await message.answer('Привет!👋\nЭто трекер воды.', reply_markup=kb.main_keyboard)


@router.message(F.text == '💧Рассчитать норму💧')
async def standard(message: Message, state: FSMContext):
    await state.set_state(Reg.weight)
    await message.answer('Трекер воды рассчитает дневную норму воды для вас\n\nВведите ваш вес в килограммах')


@router.message(Reg.weight)
async def weight_catching(message: Message, state: FSMContext):
    try:
        await state.update_data(weight=message.text)
        data = await state.get_data()
        await message.answer(f'Ваша норма около {int(data["weight"]) * 35}мл в день', reply_markup=kb.main_keyboard)
        await state.clear()
    except(IndexError, ValueError):
        await message.reply("Неверный формат ввода. Введите число без лишних символов, например 67")
        await state.clear()


@router.message(F.text == '🗓Расписание🗓')
async def scheduling(message: Message):
    await message.answer('Здесь можно установить время для отправки напоминания', reply_markup=kb.schedule_keyboard)


@router.callback_query(F.data == 'set_timing')
async def timing_setting(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Reg.timing)
    await callback.message.edit_text('Введи время в формате ЧЧ:ММ\n(Например 10:00)')


@router.message(Reg.timing)
async def timing_catching(message: Message, state: FSMContext):
    try:
        time_str = message.text  # Получаем время из сообщения
        datetime.datetime.strptime(time_str, "%H:%M")  # Проверяем формат времени
        await state.update_data(timing=message.text)
        await rq.set_timing(message.from_user.id, time_str)
        await message.answer(f"Напоминание установлено на {time_str}", reply_markup=kb.main_keyboard)
        await state.clear()

        if Tasks.__contains__(message.from_user.id):
            task = Tasks[message.from_user.id]
            task.cancel()
            del Tasks[message.from_user.id]
        Tasks[message.from_user.id] = asyncio.create_task(send_reminder(message.from_user.id))


    except (IndexError, ValueError):
        await message.reply("Неверный формат времени. Используйте HH:MM (например, 10:00).")


@router.callback_query(F.data == 'reset')
async def reset_catching(callback: CallbackQuery):
    await rq.set_timing(callback.from_user.id, None)
    task = Tasks[callback.from_user.id]
    task.cancel()
    del Tasks[callback.from_user.id]
    await callback.message.edit_text('Вы сброcили время напоминания')
