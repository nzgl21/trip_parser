from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Index, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from trip_parser.database.base import Base
from trip_parser.core.enums import TripStatus

class Trip(Base):
    __tablename__ = 'trip'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    
    driver_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Храним список объектов: [{"type": "phone", "value": "8937..."}, {"type": "tg", "value": "username"}]
    contacts: Mapped[str] = mapped_column(nullable=False)
    car: Mapped[Optional[str]] = mapped_column(String(100))
    departure_time: Mapped[datetime] = mapped_column(DateTime, index=True)
    source_platform_name: Mapped[str] = mapped_column(String(32), nullable=False)
    
    has_cargo: Mapped[bool] = mapped_column(default=False)
    has_child_seat: Mapped[bool] = mapped_column(default=False)
    is_taxi: Mapped[bool] = mapped_column(default=False)

    
    raw_text: Mapped[Optional[str]] = mapped_column(String)
    
    status: Mapped[str] = mapped_column(String, default=TripStatus.ACTIVE.value, server_default=TripStatus.ACTIVE.value, index=True, nullable=False)
    
    
    
    # Посты поездок
    tg_post_link: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    vk_post_link: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    
    # Ссылка на оригинальный пост
    message_link: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    
    
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    
    stops: Mapped[list["TripStop"]] = relationship(
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="TripStop.stop_order",
    )
    

class TripStop(Base):
    __tablename__ = 'trip_stops'

    id: Mapped[int] = mapped_column(primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey('trip.id', ondelete="CASCADE"))
    
    city_name: Mapped[str] = mapped_column(String(100), index=True) 
    arrival_time: Mapped[datetime] = mapped_column(DateTime, index=True)
    stop_order: Mapped[int] = mapped_column(Integer)

    trip: Mapped["Trip"] = relationship(back_populates="stops")

    # Составной индекс для супер-быстрого поиска "Город + Время"
    __table_args__ = (
        Index(
            'idx_search_route',
            'trip_id',
            'city_name',
            'stop_order',
            'arrival_time'
        ),
    )