from app.database.models import async_session
from app.database.models import UserBase
from sqlalchemy import select

from typing import Union


async def set_user(tg_id: int) -> None:  # добавление юзера в бд
    async with async_session() as session:
        user = await session.scalar(select(UserBase).where(UserBase.tg_id == tg_id))

        if not user:
            session.add(UserBase(tg_id=tg_id))
            await session.commit()


async def set_timing(tg_id: int, timing: Union[str, None]) -> None:  # изменение времени отправки напоминания
    async with async_session() as session:
        record = await session.scalar(select(UserBase).where(UserBase.tg_id == tg_id))
        record.timing = timing
        await session.commit()


async def get_timing(tg_id: int) -> Union[str, None]:  # получение времени отправки напоминания
    async with async_session() as session:
        record = await session.scalar(select(UserBase).where(UserBase.tg_id == tg_id))
        return record.timing


async def get_table():  # получение таблицы бд
    async with async_session() as session:
        table = await session.execute(select(UserBase.tg_id))
        user_id_list = [person[0] for person in table.fetchall()]
        return user_id_list

