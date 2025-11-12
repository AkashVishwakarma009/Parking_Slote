"""
Data models for the parking management system
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class ParkingRequest:
    """Represents a parking request from an agent"""
    vehicle_id: str
    vehicle_type: str  # small, medium, large
    customer_type: str  # regular, vip
    entry_time: datetime
    request_id: str

@dataclass
class ParkingResponse:
    """Represents response to parking request"""
    request_id: str
    success: bool
    slot_number: Optional[str] = None
    level: Optional[str] = None
    message: Optional[str] = None

@dataclass
class ParkingSlot:
    """Represents a parking slot"""
    slot_id: str
    slot_type: str
    level: str
    is_occupied: bool = False
    vehicle_id: Optional[str] = None
    entry_time: Optional[datetime] = None