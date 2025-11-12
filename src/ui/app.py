"""
Web UI for the Parking Management System using Flask
"""

from __future__ import annotations

import os
import uuid
from datetime import datetime
from typing import Dict, Any

from flask import Flask, render_template, request, redirect, url_for, flash

# Ensure src is importable when running from project root
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../src
PROJECT_ROOT = os.path.dirname(BASE_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from src.service.parking_lot import ParkingLot
from src.common.db import init_db
from src.common.constants import SMALL_VEHICLE, MEDIUM_VEHICLE, LARGE_VEHICLE, REGULAR_CUSTOMER, VIP_CUSTOMER


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.secret_key = os.environ.get("PARKING_UI_SECRET", "dev-secret-key")

    # Ensure DB is initialized
    init_db()
    # Single shared ParkingLot instance for this UI process
    parking_lot = ParkingLot()

    VEHICLE_TYPES = [SMALL_VEHICLE, MEDIUM_VEHICLE, LARGE_VEHICLE]
    CUSTOMER_TYPES = [REGULAR_CUSTOMER, VIP_CUSTOMER]

    def _collect_slots_snapshot() -> Dict[str, Any]:
        # Reach into SlotManager to get current slot snapshot for display
        slots = parking_lot.slot_manager.slots
        occupied = []
        available = []
        for s in slots.values():
            rec = {
                "slot_id": s.slot_id,
                "slot_type": s.slot_type,
                "level": s.level,
                "is_occupied": s.is_occupied,
                "vehicle_id": s.vehicle_id,
                "entry_time": s.entry_time,
            }
            if s.is_occupied:
                occupied.append(rec)
            else:
                available.append(rec)
        # Sort for stable display
        occupied.sort(key=lambda r: (r["level"], r["slot_type"], r["slot_id"]))
        available.sort(key=lambda r: (r["level"], r["slot_type"], r["slot_id"]))
        return {"occupied": occupied, "available": available}

    @app.get("/")
    def index():
        status = parking_lot.get_parking_status()
        snapshot = _collect_slots_snapshot()
        return render_template(
            "index.html",
            status=status,
            occupied=snapshot["occupied"],
            available=snapshot["available"],
            vehicle_types=VEHICLE_TYPES,
            customer_types=CUSTOMER_TYPES,
        )

    @app.post("/park")
    def park():
        vehicle_id = request.form.get("vehicle_id", "").strip()
        vehicle_type = request.form.get("vehicle_type", "").strip()
        customer_type = request.form.get("customer_type", "").strip()
        
        if not vehicle_id or vehicle_type not in VEHICLE_TYPES or customer_type not in CUSTOMER_TYPES:
            flash("Please provide a valid vehicle id, vehicle type, and customer type.", "error")
            return redirect(url_for("index"))

        from src.common.models import ParkingRequest

        req = ParkingRequest(
            vehicle_id=vehicle_id,
            vehicle_type=vehicle_type,
            customer_type=customer_type,
            entry_time=datetime.now(),
            request_id=str(uuid.uuid4()),
        )
        resp = parking_lot.process_parking_request(req)
        if resp.success:
            flash(f"Allocated {resp.slot_number} on {resp.level}.", "success")
        else:
            flash(resp.message or "Failed to allocate slot.", "error")
        return redirect(url_for("index"))

    @app.post("/release")
    def release():
        slot_id = request.form.get("slot_id", "").strip()
        if not slot_id:
            flash("Please enter a slot id to release.", "error")
            return redirect(url_for("index"))
        ok = parking_lot.release_parking_slot(slot_id)
        if ok:
            flash(f"Released {slot_id}.", "success")
        else:
            flash(f"Failed to release {slot_id}. It may be already free or invalid.", "error")
        return redirect(url_for("index"))

    return app


# Allow `python -m src.ui.app` or `python src/ui/app.py`
if __name__ == "__main__":
    app = create_app()
    # Use PORT env if provided; default 5000
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
