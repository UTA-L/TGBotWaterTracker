from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

main_keyboard = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text='🗓Расписание🗓'), KeyboardButton(text='💧Рассчитать норму💧')]

])

schedule_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Установить', callback_data='set_timing')],
    [InlineKeyboardButton(text='Сбросить', callback_data='reset')]
])
