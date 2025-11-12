"""
Manages parking slots and allocation logic (now persisted with SQLite via SQLAlchemy)
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from src.common.constants import *
from src.common.models import ParkingSlot, ParkingRequest, ParkingResponse
from src.common.db import SessionLocal, init_db
from src.common.db_models import ParkingSlotDB

class SlotManager:
    """Manages parking slots and allocation strategies"""
    
    def __init__(self):
        self.slots: Dict[str, ParkingSlot] = {}
        self.logger = logging.getLogger(__name__)
        # Ensure DB is initialized and load slots from DB (seed if empty)
        init_db()
        self._load_or_seed_slots()
    
    def initialize_slots(self):
        """Initialize in-memory parking slots from DEFAULT_CAPACITIES (not touching DB)."""
        self.slots.clear()
        for level, capacities in DEFAULT_CAPACITIES.items():
            for slot_type, count in capacities.items():
                for i in range(count):
                    slot_number = f"{level}_{slot_type}_{i+1}"
                    self.slots[slot_number] = ParkingSlot(
                        slot_id=slot_number,
                        slot_type=slot_type,
                        level=level
                    )

    def _load_or_seed_slots(self):
        """Load slots from DB; if none exist, seed from defaults into DB and memory."""
        with SessionLocal() as db:
            existing = db.query(ParkingSlotDB).limit(1).all()
            if not existing:
                # Seed DB
                to_add = []
                for level, capacities in DEFAULT_CAPACITIES.items():
                    for slot_type, count in capacities.items():
                        for i in range(count):
                            slot_number = f"{level}_{slot_type}_{i+1}"
                            to_add.append(ParkingSlotDB(
                                slot_id=slot_number,
                                slot_type=slot_type,
                                level=level,
                                is_occupied=False,
                                vehicle_id=None,
                                entry_time=None,
                            ))
                if to_add:
                    db.add_all(to_add)
                    db.commit()
            # Load all into memory cache
            self.slots.clear()
            for row in db.query(ParkingSlotDB).all():
                self.slots[row.slot_id] = ParkingSlot(
                    slot_id=row.slot_id,
                    slot_type=row.slot_type,
                    level=row.level,
                    is_occupied=row.is_occupied,
                    vehicle_id=row.vehicle_id,
                    entry_time=row.entry_time,
                )
    
    def find_optimal_slot(self, request: ParkingRequest) -> Optional[ParkingSlot]:
        """Find optimal parking slot based on vehicle type and customer priority"""
        suitable_slot_types = VEHICLE_SLOT_MAPPING.get(request.vehicle_type, [])
        
        if not suitable_slot_types:
            self.logger.error(f"No suitable slot types for vehicle: {request.vehicle_type}")
            return None
        
        # Strategy: Prefer exact slot type match first, then consider VIP priority
        for slot_type in suitable_slot_types:
            available_slots = self.get_available_slots_by_type(slot_type)
            
            if available_slots:
                # For VIP customers, prefer level 1 slots
                if request.customer_type == VIP_CUSTOMER:
                    level1_slots = [s for s in available_slots if s.level == LEVEL_1]
                    if level1_slots:
                        return level1_slots[0]
                
                # Return first available slot (FIFO strategy)
                return available_slots[0]
        
        return None
    
    def get_available_slots_by_type(self, slot_type: str) -> List[ParkingSlot]:
        """Get all available slots of a specific type"""
        return [
            slot for slot in self.slots.values() 
            if slot.slot_type == slot_type and not slot.is_occupied
        ]
    
    def allocate_slot(self, request: ParkingRequest) -> ParkingResponse:
        """Allocate a parking slot for the request"""
        try:
            # Validate request
            if not self.validate_request(request):
                return ParkingResponse(
                    request_id=request.request_id,
                    success=False,
                    message="Invalid parking request"
                )
            
            # Find optimal slot
            slot = self.find_optimal_slot(request)
            
            if not slot:
                return ParkingResponse(
                    request_id=request.request_id,
                    success=False,
                    message="No available parking slots"
                )
            
            # Allocate the slot (update cache and DB)
            slot.is_occupied = True
            slot.vehicle_id = request.vehicle_id
            slot.entry_time = request.entry_time

            with SessionLocal() as db:
                db_slot = db.get(ParkingSlotDB, slot.slot_id)
                if db_slot is None:
                    # In case of mismatch, create it (shouldn't happen after seeding)
                    db_slot = ParkingSlotDB(
                        slot_id=slot.slot_id,
                        slot_type=slot.slot_type,
                        level=slot.level,
                    )
                    db.add(db_slot)
                db_slot.is_occupied = True
                db_slot.vehicle_id = request.vehicle_id
                db_slot.entry_time = request.entry_time
                db.commit()

            self.logger.info(f"Allocated slot {slot.slot_id} to vehicle {request.vehicle_id}")

            return ParkingResponse(
                request_id=request.request_id,
                success=True,
                slot_number=slot.slot_id,
                level=slot.level,
                message="Parking slot allocated successfully"
            )
            
        except Exception as e:
            self.logger.error(f"Error allocating slot: {str(e)}")
            return ParkingResponse(
                request_id=request.request_id,
                success=False,
                message=f"Internal error: {str(e)}"
            )
    
    def release_slot(self, slot_id: str) -> bool:
        """Release a parking slot"""
        try:
            if slot_id in self.slots and self.slots[slot_id].is_occupied:
                # Update cache
                self.slots[slot_id].is_occupied = False
                self.slots[slot_id].vehicle_id = None
                self.slots[slot_id].entry_time = None
                # Update DB
                with SessionLocal() as db:
                    db_slot = db.get(ParkingSlotDB, slot_id)
                    if db_slot is None:
                        return False
                    db_slot.is_occupied = False
                    db_slot.vehicle_id = None
                    db_slot.entry_time = None
                    db.commit()
                self.logger.info(f"Released slot {slot_id}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error releasing slot {slot_id}: {str(e)}")
            return False
    
    def validate_request(self, request: ParkingRequest) -> bool:
        """Validate parking request"""
        if request.vehicle_type not in [SMALL_VEHICLE, MEDIUM_VEHICLE, LARGE_VEHICLE]:
            return False
        
        if request.customer_type not in [REGULAR_CUSTOMER, VIP_CUSTOMER]:
            return False
        
        if not request.vehicle_id or not request.request_id:
            return False
        
        return True
    
    def get_available_slots_count(self) -> Dict[str, int]:
        """Get count of available slots by type"""
        available = {}
        for slot in self.slots.values():
            key = f"{slot.level}_{slot.slot_type}"
            if not slot.is_occupied:
                available[key] = available.get(key, 0) + 1
        return available