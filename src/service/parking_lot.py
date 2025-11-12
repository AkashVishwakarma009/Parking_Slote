"""
Main parking lot service class
"""

import logging
import threading
from typing import Dict
from datetime import datetime

from src.common.models import ParkingRequest, ParkingResponse
from src.common.db import SessionLocal, init_db
from src.common.db_models import ParkingRequestDB
from src.service.slot_manager import SlotManager

class ParkingLot:
    """Main parking lot service that manages slot allocation"""
    
    def __init__(self):
        init_db()
        self.slot_manager = SlotManager()
        self.requests: Dict[str, ParkingRequest] = {}
        self.lock = threading.Lock()
        self.logger = logging.getLogger(__name__)
        self.logger.info("Parking lot service initialized")
    
    def process_parking_request(self, request: ParkingRequest) -> ParkingResponse:
        """Process incoming parking request with thread safety"""
        with self.lock:
            self.requests[request.request_id] = request
            self.logger.info(f"Processing request {request.request_id} for vehicle {request.vehicle_id}")
            
            response = self.slot_manager.allocate_slot(request)
            
            if response.success:
                self.logger.info(f"Successfully allocated slot {response.slot_number}")
            else:
                self.logger.warning(f"Failed to allocate slot: {response.message}")
            # Persist request log
            try:
                with SessionLocal() as db:
                    db.add(ParkingRequestDB(
                        request_id=request.request_id,
                        vehicle_id=request.vehicle_id,
                        vehicle_type=request.vehicle_type,
                        customer_type=request.customer_type,
                        entry_time=request.entry_time,
                        allocated_slot_id=response.slot_number,
                        success=response.success,
                        message=response.message,
                    ))
                    db.commit()
            except Exception as e:
                self.logger.error(f"Failed to log parking request: {e}")

            return response
    
    def release_parking_slot(self, slot_id: str) -> bool:
        """Release a parking slot"""
        with self.lock:
            return self.slot_manager.release_slot(slot_id)
    
    def get_parking_status(self) -> Dict:
        """Get current parking lot status"""
        with self.lock:
            total_slots = len(self.slot_manager.slots)
            occupied_slots = sum(1 for slot in self.slot_manager.slots.values() if slot.is_occupied)
            available_slots = self.slot_manager.get_available_slots_count()
            
            return {
                "total_slots": total_slots,
                "occupied_slots": occupied_slots,
                "available_slots": total_slots - occupied_slots,
                "available_by_type": available_slots
            }