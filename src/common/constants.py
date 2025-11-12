"""
Constants for the parking management system
"""

# Vehicle types
SMALL_VEHICLE = "small"
MEDIUM_VEHICLE = "medium" 
LARGE_VEHICLE = "large"

# Customer types
REGULAR_CUSTOMER = "regular"
VIP_CUSTOMER = "vip"

# Parking levels
LEVEL_1 = "level_1"
LEVEL_2 = "level_2"

# Slot types
SMALL_SLOT = "small_slot"
MEDIUM_SLOT = "medium_slot"
LARGE_SLOT = "large_slot"

# Default capacities
DEFAULT_CAPACITIES = {
    LEVEL_1: {
        SMALL_SLOT: 20,
        MEDIUM_SLOT: 30,
        LARGE_SLOT: 10
    },
    LEVEL_2: {
        SMALL_SLOT: 15,
        MEDIUM_SLOT: 0,
        LARGE_SLOT: 0
    }
}

# Vehicle to slot mapping
VEHICLE_SLOT_MAPPING = {
    SMALL_VEHICLE: [SMALL_SLOT, MEDIUM_SLOT, LARGE_SLOT],
    MEDIUM_VEHICLE: [MEDIUM_SLOT, LARGE_SLOT],
    LARGE_VEHICLE: [LARGE_SLOT]
}