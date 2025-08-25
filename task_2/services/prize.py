from datetime import date

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from task_2.models import LevelPrize, PlayerLevel


class PrizeService:
    @staticmethod
    async def assign_prizes_for_completed_level(
        session: AsyncSession, player_id: int, level_id: int
    ) -> int:
        """
        Присвоить игроку призы за прохождение уровня.
        
        :param session: SQLAlchemy Session
        :param player_id: id игрока
        :param level_id: id уровня
        :return: количество обновленных записей (выданных призов)
        """

        stmt_check = (
            select(PlayerLevel.id)
            .where(
                PlayerLevel.player_id == player_id,
                PlayerLevel.level_id == level_id,
                PlayerLevel.is_completed.is_(True),
            )
        )
        pl_id = await session.scalar(stmt_check)
        if not pl_id:
            return 0

        stmt_update = (
            update(LevelPrize)
            .where(LevelPrize.level_id == level_id)
            .values(received=date.today())
        )
        await session.execute(stmt_update)

