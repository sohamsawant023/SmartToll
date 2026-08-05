from typing import Dict, Any, Optional
import uuid
import random
from toll.fastag_service import fastag_service

class TollCalculator:
    def __init__(self):
        self.rates = {
            "Car": 80.0,
            "SUV": 120.0,
            "Jeep": 120.0,
            "Van": 150.0,
            "Pickup": 180.0,
            "Pickup Truck": 180.0,
            "Bus": 250.0,
            "Truck": 350.0,
            "Multi-Axle Vehicle": 350.0,
            "Oversized Vehicle": 400.0,
            "Trailer": 350.0,
            "Motorcycle": 0.0,
            "Auto Rickshaw": 0.0,
            "Bicycle": 0.0,
            "Ambulance": 0.0,
            "Fire Truck": 0.0,
            "Police Vehicle": 0.0,
            "Person": 0.0
        }
        
        self.exempt_classes = ["Ambulance", "Fire Truck", "Police Vehicle", "Motorcycle", "Bicycle", "Person", "Auto Rickshaw"]

    def process_vehicle(self, vehicle_type: str, lane_id: int, confidence: float, plate_number: Optional[str] = None) -> Dict[str, Any]:
        """Calculates toll, processes Fastag, and generates a transaction record with real fraud checks."""
        amount = self.rates.get(vehicle_type, 50.0)
        is_exempt = vehicle_type in self.exempt_classes
        
        if is_exempt:
            amount = 0.0
            
        # Check duplicate (Repeated FASTag fraud)
        if plate_number and fastag_service.check_duplicate(plate_number):
            from database.database_service import db_service
            db_service.insert_record("anomalies", {
                "anomaly_type": "Fraud Detection",
                "severity": "High",
                "description": f"Repeated FASTag alert: Plate {plate_number} re-entered Lane {lane_id} within 5 minutes. Transaction blocked."
            })
            return {
                "transaction_id": None,
                "fastag_id": None,
                "plate_number": plate_number,
                "lane_id": lane_id,
                "vehicle_type": vehicle_type,
                "toll_amount": 0.0,
                "is_exempt": is_exempt,
                "status": "Duplicate"
            }

        # Process payment & Class Mismatch check
        fastag_id = None
        status = "Success"
        if not is_exempt and plate_number:
            success, msg, new_balance = fastag_service.process_fastag_payment(plate_number, amount)
            info = fastag_service.get_fastag_info(plate_number)
            if info:
                fastag_id = info['fastag_id']
                # Class Mismatch Detection
                registered_type = info.get('vehicle_type')
                if registered_type and registered_type.lower() != vehicle_type.lower():
                    from database.database_service import db_service
                    db_service.insert_record("anomalies", {
                        "anomaly_type": "Fraud Detection",
                        "severity": "Critical",
                        "description": f"Vehicle class mismatch for plate {plate_number}. Registered as {registered_type}, but YOLO detected {vehicle_type}."
                    })
            if not success:
                status = f"Failed: {msg}"
                # If transaction failed because of low balance / blocklist, it's a suspicious transaction
                from database.database_service import db_service
                db_service.insert_record("anomalies", {
                    "anomaly_type": "Fraud Detection",
                    "severity": "High",
                    "description": f"Failed transaction for plate {plate_number} in Lane {lane_id}: {msg}."
                })
        elif not is_exempt and not plate_number:
            # Non-exempt vehicle without readable plate is a revenue mismatch/leakage anomaly
            status = "Unidentified"
            from database.database_service import db_service
            db_service.insert_record("anomalies", {
                "anomaly_type": "Fraud Detection",
                "severity": "Critical",
                "description": f"Suspicious transaction: Non-exempt {vehicle_type} passed Lane {lane_id} with unreadable plate. Revenue mismatch."
            })
                
        return {
            "transaction_id": f"TXN-{uuid.uuid4().hex[:8].upper()}",
            "fastag_id": fastag_id,
            "plate_number": plate_number,
            "lane_id": lane_id,
            "vehicle_type": vehicle_type,
            "toll_amount": amount,
            "is_exempt": is_exempt,
            "status": status
        }

toll_calculator = TollCalculator()
