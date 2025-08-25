import asyncio
import pytest
from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from task_2.models import (
    Base,
    engine, async_session_maker,
    Player, Level, PlayerLevel, Prize, LevelPrize
    )


@pytest.fixture(scope="session")
def event_loop():
    """Отдельный event loop для pytest-asyncio на всю сессию."""
    loop = asyncio.new_event_loop()
    try:
        yield loop
    finally:
        loop.close()

@pytest.fixture(autouse=True, scope="function")
async def prepare_database():
    """Перед каждым тестом пересоздаём таблицы (чистая БД)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield

@pytest.fixture(scope="function")
async def session() -> AsyncSession:
    async with async_session_maker() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def seed_basic_data(session: AsyncSession):
    """
    Базовые данные для большинства тестов:
      - игрок
      - два уровня (один будет 'completed', второй 'not completed')
      - два приза, привязанные к 'completed' уровню
      - LevelPrize.received ставим на 'вчера', чтобы сервис обновил на today()
      - две записи PlayerLevel: одна завершена, другая нет
    """
    yesterday = date.today() - timedelta(days=1)

    player = Player(player_id="player_1")

    level_completed = Level(title="Level A", order=1)
    level_not_completed = Level(title="Level B", order=2)

    prize1 = Prize(title="Prize 1")
    prize2 = Prize(title="Prize 2")

    session.add_all([player, level_completed, level_not_completed, prize1, prize2])
    await session.flush()

    lp1 = LevelPrize(level_id=level_completed.id, prize_id=prize1.id, received=yesterday)
    lp2 = LevelPrize(level_id=level_completed.id, prize_id=prize2.id, received=yesterday)

    session.add_all([lp1, lp2])
    await session.flush()

    pl_completed = PlayerLevel(
        player_id=player.id,
        level_id=level_completed.id,
        completed=date.today(),
        is_completed=True,
        score=100,
    )
    pl_not_completed = PlayerLevel(
        player_id=player.id,
        level_id=level_not_completed.id,
        completed=None,
        is_completed=False,
        score=0,
    )
    session.add_all([pl_completed, pl_not_completed])
    await session.commit()

    return {
        "player": player,
        "level_completed": level_completed,
        "level_not_completed": level_not_completed,
        "prizes": [prize1, prize2],
        "yesterday": yesterday,
    }