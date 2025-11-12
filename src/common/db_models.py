"""SQLAlchemy ORM models for Parking System."""
from __future__ import annotations

from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Boolean, DateTime
from typing import Optional
from datetime import datetime

Base = declarative_base()


class ParkingSlotDB(Base):
    __tablename__ = "parking_slots"

    slot_id: Mapped[str] = mapped_column(String, primary_key=True)
    slot_type: Mapped[str] = mapped_column(String, nullable=False)
    level: Mapped[str] = mapped_column(String, nullable=False)
    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    vehicle_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    entry_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class ParkingRequestDB(Base):
    __tablename__ = "parking_requests"

    request_id: Mapped[str] = mapped_column(String, primary_key=True)
    vehicle_id: Mapped[str] = mapped_column(String, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String, nullable=False)
    customer_type: Mapped[str] = mapped_column(String, nullable=False)
    entry_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    allocated_slot_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    success: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    message: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
