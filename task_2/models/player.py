from datetime import date
from typing import List, Optional

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


from sqlalchemy import Index, UniqueConstraint

class Player(Base):
    __tablename__ = "player"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)

    player_levels: Mapped[List["PlayerLevel"]] = relationship(
        back_populates="player", cascade="all, delete-orphan"
    )


class Level(Base):
    __tablename__ = "level"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    order: Mapped[int] = mapped_column(Integer, default=0, index=True)

    player_levels: Mapped[List["PlayerLevel"]] = relationship(
        back_populates="level", cascade="all, delete-orphan"
    )
    level_prizes: Mapped[List["LevelPrize"]] = relationship(
        back_populates="level", cascade="all, delete-orphan"
    )


class Prize(Base):
    __tablename__ = "prize"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    # __table_args__ = (Index("ix_prize_title", "title"),)


class PlayerLevel(Base):
    __tablename__ = "playerlevel"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("player.id", ondelete="CASCADE"), index=True)
    level_id: Mapped[int] = mapped_column(ForeignKey("level.id", ondelete="CASCADE"), index=True)
    completed: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    score: Mapped[int] = mapped_column(Integer, default=0)

    player: Mapped["Player"] = relationship(back_populates="player_levels")
    level: Mapped["Level"] = relationship(back_populates="player_levels")

    __table_args__ = (
        UniqueConstraint("player_id", "level_id", name="uq_player_level"),
    )


class LevelPrize(Base):
    __tablename__ = "levelprize"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    level_id: Mapped[int] = mapped_column(ForeignKey("level.id", ondelete="CASCADE"), index=True)
    prize_id: Mapped[int] = mapped_column(ForeignKey("prize.id", ondelete="CASCADE"), index=True)
    received: Mapped[date] = mapped_column(Date, index=True)

    level: Mapped["Level"] = relationship(back_populates="level_prizes")
    prize: Mapped["Prize"] = relationship()

    __table_args__ = (
        UniqueConstraint("level_id", "prize_id", name="uq_level_prize"),
    )
