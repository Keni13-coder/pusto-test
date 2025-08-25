from datetime import datetime
from enum import Enum
from typing import List, Optional

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    Index,
    UniqueConstraint,
    
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, created_at, updated_at

class BoostAcquisitionSource(Enum):
    LEVEL_COMPLETION = "level_completion"
    MANUAL = "manual"


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="Уникальный ID игрока")
    username: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False, comment="Имя игрока (уникальное)"
    )
    points: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="Количество очков игрока")
    first_login: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, comment="Дата первого входа (для аналитики)"
    )
    last_login: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, comment="Дата последнего входа (для начисления ежедневных бонусов)"
    )

    created_at: Mapped[datetime] = created_at
    updated_at: Mapped[datetime] = updated_at

    boosts: Mapped[List["PlayerBoost"]] = relationship(
        back_populates="player",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_player_last_login", "last_login"),
    )

    def __repr__(self) -> str:
        return f"<Player(id={self.id}, username={self.username}, points={self.points})>"


class Boost(Base):
    __tablename__ = "boosts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="Уникальный ID буста")
    name: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False, comment="Название буста (уникальное)"
    )
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="Описание буста")

    created_at: Mapped[datetime] = created_at
    updated_at: Mapped[datetime] = updated_at

    player_boosts: Mapped[List["PlayerBoost"]] = relationship(
        back_populates="boost",
    )

    def __repr__(self) -> str:
        return f"<Boost(id={self.id}, name={self.name})>"


class PlayerBoost(Base):
    __tablename__ = "player_boosts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="Уникальный ID записи")
    player_id: Mapped[int] = mapped_column(
        ForeignKey("players.id", ondelete="CASCADE"),
        nullable=False,
        comment="ID игрока (FK -> players.id)",
    )
    boost_id: Mapped[int] = mapped_column(
        ForeignKey("boosts.id", ondelete="CASCADE"),
        nullable=False,
        comment="ID буста (FK -> boosts.id)",
    )
    quantity: Mapped[int] = mapped_column(
        Integer, default=1, nullable=False, comment="Количество бустов у игрока"
    )
    source: Mapped[BoostAcquisitionSource] = mapped_column(
        SQLEnum(BoostAcquisitionSource, native_enum=False),
        nullable=False,
        comment="Источник получения буста (level_completion/manual)",
    )

    created_at: Mapped[datetime] = created_at
    updated_at: Mapped[datetime] = updated_at

    player: Mapped["Player"] = relationship(back_populates="boosts")
    boost: Mapped["Boost"] = relationship(back_populates="player_boosts")

    __table_args__ = (
        Index("ix_playerboost_player_id", "player_id"),
        Index("ix_playerboost_boost_id", "boost_id"),
        Index("ix_playerboost_created_at", "created_at"),
        UniqueConstraint("player_id", "boost_id", name="uq_player_boost_unique"),
    )

    def __repr__(self) -> str:
        return f"<PlayerBoost(player_id={self.player_id}, boost_id={self.boost_id}, source={self.source.value})>"
