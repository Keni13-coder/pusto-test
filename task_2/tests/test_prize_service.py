import pytest
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from task_2.services.prize import PrizeService
from task_2.tests.conftest import Level, PlayerLevel, LevelPrize


@pytest.mark.asyncio
async def test_assign_prizes_completed_level(session: AsyncSession, seed_basic_data):
    """
    Check that assign_prizes_for_completed_level sets today's date
    for all LevelPrize records related to the given level.
    """
    player = seed_basic_data["player"]
    level_completed = seed_basic_data["level_completed"]

    await PrizeService.assign_prizes_for_completed_level(session, player.id, level_completed.id)
    await session.commit()

    prizes = (
        await session.execute(
            select(LevelPrize).where(LevelPrize.level_id == level_completed.id)
        )
    ).scalars().all()
    assert prizes
    assert all(p.received == date.today() for p in prizes)


@pytest.mark.asyncio
async def test_assign_prizes_not_completed_level(session: AsyncSession, seed_basic_data):
    """
    Check that assign_prizes_for_completed_level doesn't update LevelPrize.received
    if the given level is not completed by the player.
    """
    player = seed_basic_data["player"]
    level_not_completed = seed_basic_data["level_not_completed"]

    await PrizeService.assign_prizes_for_completed_level(session, player.id, level_not_completed.id)
    await session.commit()

    prizes = (
        await session.execute(
            select(LevelPrize).where(LevelPrize.level_id == level_not_completed.id)
        )
    ).scalars().all()
    
    assert all(p.received != date.today() for p in prizes)

@pytest.mark.asyncio
async def test_assign_prizes_level_without_prizes(session: AsyncSession, seed_basic_data):

    """
    Test that assign_prizes_for_completed_level does not create any records in
    LevelPrize when there are no prizes for the given level.
    """
    player = seed_basic_data["player"]

    new_level = Level(title="No prizes", order=99)
    session.add(new_level)
    await session.flush()

    pl = PlayerLevel(
        player_id=player.id,
        level_id=new_level.id,
        completed=date.today(),
        is_completed=True,
        score=10,
    )
    session.add(pl)
    await session.commit()

    await PrizeService.assign_prizes_for_completed_level(session, player.id, new_level.id)
    await session.commit()

    prizes = (
        await session.execute(
            select(LevelPrize).where(LevelPrize.level_id == new_level.id)
        )
    ).scalars().all()
    assert prizes == []

@pytest.mark.asyncio
async def test_assign_prizes_twice_idempotent(session: AsyncSession, seed_basic_data):
    """
    Check that assign_prizes_for_completed_level is idempotent, i.e. assigning
    prizes twice does not create duplicate records in LevelPrize.

    :param session: SQLAlchemy Session
    :param seed_basic_data: data fixture: player and two levels (one completed)
    """
    player = seed_basic_data["player"]
    level_completed = seed_basic_data["level_completed"]

    await PrizeService.assign_prizes_for_completed_level(session, player.id, level_completed.id)
    await session.commit()
    await PrizeService.assign_prizes_for_completed_level(session, player.id, level_completed.id)
    await session.commit()

    prizes = (
        await session.execute(
            select(LevelPrize).where(LevelPrize.level_id == level_completed.id)
        )
    ).scalars().all()
    assert prizes
    assert all(p.received == date.today() for p in prizes)