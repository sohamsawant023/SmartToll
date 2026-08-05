"""
Shared vehicle validation for SmartToll AI.
Only these classes are valid for toll processing, DB storage, and analytics.
"""

# Canonical valid toll vehicle types (lowercase keys for matching)
VALID_TOLL_CLASSES = {
    "car", "bus", "truck", "motorcycle",
    # Common aliases YOLO/ByteTrack may emit:
    "suv", "jeep", "van", "pickup",
    "auto rickshaw", "auto",
    "mini bus", "mini truck", "tractor", "tempo"
}

# Human-friendly display names → canonical toll class
CLASS_ALIAS_MAP = {
    "car":           "Car",
    "suv":           "SUV",
    "jeep":          "SUV",
    "van":           "Van",
    "pickup":        "Pickup",
    "mini bus":      "Bus",
    "bus":           "Bus",
    "truck":         "Truck",
    "mini truck":    "Truck",
    "tractor":       "Truck",
    "tempo":         "Truck",
    "motorcycle":    "Motorcycle",
    "bike":          "Motorcycle",
    "auto rickshaw": "Auto Rickshaw",
    "auto":          "Auto Rickshaw",
}

# Toll rates (INR) per valid class
TOLL_RATES = {
    "Motorcycle":    0,
    "Auto Rickshaw": 0,
    "Car":           80,
    "SUV":           120,
    "Van":           150,
    "Pickup":        180,
    "Bus":           250,
    "Truck":         350,
}

# Classes that must NEVER be stored (display only)
INVALID_CLASSES = {
    "person", "pedestrian", "bicycle", "dog", "cat", "bird",
    "traffic light", "stop sign", "fire hydrant", "parking meter",
    "backpack", "umbrella", "handbag", "suitcase", "bench",
    "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe",
    "airplane", "train", "boat",
    "unknown", "other"
}


def is_valid_toll_vehicle(cls_name: str) -> bool:
    """
    Returns True only if cls_name represents a valid toll vehicle.
    Rejects persons, non-vehicle YOLO objects, and unknowns.
    """
    return cls_name.strip().lower() in VALID_TOLL_CLASSES


def canonical_name(cls_name: str) -> str:
    """
    Returns the canonical display name (e.g. 'car' → 'Car', 'suv' → 'SUV').
    Falls back to title-case if not in alias map.
    """
    return CLASS_ALIAS_MAP.get(cls_name.strip().lower(), cls_name.strip().title())


def get_toll_amount(cls_name: str) -> int:
    """
    Returns the toll amount for a canonical vehicle name.
    Returns 80 (Car rate) as default for unknown valid vehicles.
    """
    return TOLL_RATES.get(canonical_name(cls_name), 80)
