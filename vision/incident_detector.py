from typing import List, Dict, Tuple, Any
from utils.logger import setup_logger

logger = setup_logger("incident_detector")

class IncidentDetector:
    def __init__(self):
        # Stores track of vehicles: {obj_id: [(x, y, timestamp, speed)]}
        self.vehicle_history: Dict[int, List[Tuple[int, int, float, float]]] = {}
        self.stationary_threshold = 3.0 # seconds (lowered for demo)
        self.wrong_way_y_threshold = -15 # negative change in y
        self.speed_limit = 80.0

    def detect_incidents(self, objects: List[Tuple[int, Tuple[int, int], str, float]], current_time: float) -> List[Dict[str, Any]]:
        """
        objects: List of (track_id, (cx, cy), class_name, speed)
        Returns a list of incident dictionaries.
        """
        incidents = []
        
        # Cleanup old tracks to prevent memory leak
        current_ids = set([obj[0] for obj in objects])
        for old_id in list(self.vehicle_history.keys()):
            if old_id not in current_ids and (current_time - self.vehicle_history[old_id][-1][2]) > 5.0:
                del self.vehicle_history[old_id]

        for obj_id, centroid, cls_name, speed in objects:
            if obj_id not in self.vehicle_history:
                self.vehicle_history[obj_id] = []
            
            self.vehicle_history[obj_id].append((centroid[0], centroid[1], current_time, speed))
            
            if len(self.vehicle_history[obj_id]) > 30:
                self.vehicle_history[obj_id].pop(0)
                
            history = self.vehicle_history[obj_id]
            
            # Emergency Protocol
            if cls_name in ["Ambulance", "Fire Truck", "Police Vehicle"]:
                incidents.append({
                    "id": obj_id,
                    "type": "Emergency Protocol",
                    "severity": "Critical",
                    "message": f"{cls_name} detected! Open emergency lane.",
                    "is_emergency": True
                })

            # Pedestrian Protocol
            if cls_name in ["Person", "Bicycle"]:
                incidents.append({
                    "id": obj_id,
                    "type": "Restricted Area Breach",
                    "severity": "Critical",
                    "message": "Pedestrian detected on highway!",
                    "is_emergency": False
                })

            if len(history) >= 10:
                start_x, start_y, start_t, start_s = history[0]
                curr_x, curr_y, curr_t, curr_s = history[-1]
                
                # Check for stationary vehicle (ignoring pedestrians for traffic jams)
                if cls_name not in ["Person", "Bicycle"] and abs(curr_x - start_x) < 15 and abs(curr_y - start_y) < 15:
                    if (curr_t - start_t) > self.stationary_threshold:
                        incidents.append({
                            "id": obj_id,
                            "type": "Stopped Vehicle",
                            "severity": "High",
                            "message": f"Stopped {cls_name} (ID: {obj_id})",
                            "is_emergency": False
                        })
                        
                # Check for wrong way / reversing
                # Assuming vehicles should move positive y (down the image)
                if (curr_y - start_y) < self.wrong_way_y_threshold and speed > 5:
                    incidents.append({
                        "id": obj_id,
                        "type": "Wrong Way",
                        "severity": "High",
                        "message": f"Wrong Way Driving (ID: {obj_id})",
                        "is_emergency": False
                    })
                    
                # Overspeed
                if speed > self.speed_limit:
                    incidents.append({
                        "id": obj_id,
                        "type": "Overspeed",
                        "severity": "Medium",
                        "message": f"Overspeeding {cls_name} ({speed:.1f} km/h)",
                        "is_emergency": False
                    })

        # Remove duplicate incidents for the same ID and Type
        unique_incidents = {}
        for inc in incidents:
            key = f"{inc['id']}_{inc['type']}"
            unique_incidents[key] = inc

        final_incidents = list(unique_incidents.values())
        for inc in final_incidents:
            logger.warning(f"[{inc['severity']}] {inc['type']}: {inc['message']}")
                
        return final_incidents
