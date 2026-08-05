import numpy as np
from datetime import datetime
from database.database_service import db_service
from utils.logger import setup_logger

logger = setup_logger("traffic_control_engine")

class TrafficControlEngine:
    def __init__(self, db_manager):
        self.db = db_manager

    def get_live_control_data(self):
        """Generates real-time traffic control analytics, signals, and diversions."""
        # We query the last 200 vehicles from the detection table
        query_recent = "SELECT * FROM vehicle_detection ORDER BY timestamp DESC LIMIT 200"
        recent_vehicles = self.db.fetch_all(query_recent)
        
        # Initialize 4 lanes
        lanes = {
            1: {"id": 1, "queue_length": 0, "density": 0.0, "status": "Green", "emergency": False},
            2: {"id": 2, "queue_length": 0, "density": 0.0, "status": "Green", "emergency": False},
            3: {"id": 3, "queue_length": 0, "density": 0.0, "status": "Green", "emergency": False},
            4: {"id": 4, "queue_length": 0, "density": 0.0, "status": "Green", "emergency": False},
        }
        
        alerts = []
        diversion_recommendation = None
        
        if not recent_vehicles:
            return {
                "lanes": list(lanes.values()),
                "alerts": alerts,
                "diversion": "Normal flow. No diversions active."
            }

        # Analyze vehicles
        total_vehicles = len(recent_vehicles)
        
        for v in recent_vehicles:
            lane_id = v.get('lane_id', 1)
            # Default to lane 1 if missing or out of bounds
            if lane_id not in lanes:
                lane_id = 1
                
            lanes[lane_id]["density"] += (1.0 / total_vehicles) * 100
            
            speed = v.get('speed', 30.0) or 30.0
            if speed < 5.0:
                lanes[lane_id]["queue_length"] += 1
                
            # Emergency Vehicle Check
            if v.get('vehicle_type') in ['Ambulance', 'Emergency Vehicle', 'Fire Truck']:
                lanes[lane_id]["emergency"] = True
                alerts.append(f"EMERGENCY PRIORITY: Ambulance detected in Lane {lane_id}.")

        # Signal Logic and Diversions
        for lane_id, data in lanes.items():
            data["density"] = round(data["density"], 1)
            
            # Emergency override
            if data["emergency"]:
                data["status"] = "Priority Green"
                continue
                
            # Queue threshold logic
            if data["queue_length"] > 15:
                data["status"] = "Red"
                alerts.append(f"Severe congestion in Lane {lane_id}. Switching signal to Red.")
            elif data["queue_length"] > 8:
                data["status"] = "Yellow"
            else:
                data["status"] = "Green"
                
        # Diversion Recommendation
        red_lanes = [l["id"] for l in lanes.values() if l["status"] == "Red"]
        green_lanes = [l["id"] for l in lanes.values() if l["status"] == "Green"]
        
        if len(red_lanes) > 0 and len(green_lanes) > 0:
            diversion_recommendation = f"Divert traffic from Lane(s) {', '.join(map(str, red_lanes))} to Lane(s) {', '.join(map(str, green_lanes))}."
        elif len(red_lanes) == 4:
            diversion_recommendation = "CRITICAL: All lanes congested. Open emergency shoulder lane."
        else:
            diversion_recommendation = "Traffic flow is balanced. No diversions needed."

        return {
            "lanes": list(lanes.values()),
            "alerts": alerts,
            "diversion": diversion_recommendation,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

# Singleton instance
traffic_control_engine = TrafficControlEngine(db_service)
