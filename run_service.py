#!/usr/bin/env python3
"""
Script to run the Parking Service daemon
"""

import sys
import os

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.service.parking_service import ParkingService

if __name__ == "__main__":
    print("Starting Parking Management Service...")
    service = ParkingService()
    try:
        service.start_service()
    except KeyboardInterrupt:
        print("\nShutting down Parking Service...")
        service.stop_service()