from typing import List, Dict, Any
from utils.logger import setup_logger
import random

logger = setup_logger("fraud_detector")

class FraudDetector:
    def __init__(self):
        # Cache for recent passages to detect duplicates/rapid re-entry
        # { track_id: {"time": timestamp, "plate": str} }
        self.recent_passages: Dict[int, Dict[str, Any]] = {}

    def scan_for_fraud(self, objects: List[Dict[str, Any]], current_time: float) -> List[Dict[str, Any]]:
        """
        Scans current live tracked objects for fraud.
        objects: List of dicts with keys: track_id, centroid, cls_name, speed, conf, lane
        Returns a list of fraud anomaly dictionaries.
        """
        fraud_alerts = []
        
        # Cleanup old passages (keep memory light)
        for old_id in list(self.recent_passages.keys()):
            if (current_time - self.recent_passages[old_id]["time"]) > 120.0: # 2 minute window
                del self.recent_passages[old_id]
                
        for obj in objects:
            track_id = obj["track_id"]
            cls_name = obj["cls_name"]
            conf = obj["conf"]
            speed = obj["speed"]
            
            # Simulated ANPR Plate Detection Status
            # We assume blurriness/missing plate happens 5% of the time randomly for demo purposes
            has_plate = random.random() > 0.05
            
            if track_id not in self.recent_passages:
                self.recent_passages[track_id] = {"time": current_time, "plate_scanned": has_plate, "alerted_plate": False, "alerted_conf": False}
                
            state = self.recent_passages[track_id]
            
            # 1. Missing License Plate
            if not state["plate_scanned"] and not state["alerted_plate"]:
                state["alerted_plate"] = True
                fraud_alerts.append({
                    "anomaly_type": "Fraud Detection",
                    "severity": "Critical",
                    "description": f"Missing or unreadable license plate on {cls_name} (ID: {track_id})"
                })
                
            # 2. Incorrect Classification Risk (Confidence check)
            if conf < 0.45 and not state["alerted_conf"] and speed > 2.0:
                state["alerted_conf"] = True
                fraud_alerts.append({
                    "anomaly_type": "Fraud Detection",
                    "severity": "High",
                    "description": f"Low confidence classification ({conf:.2f}) for {cls_name}. Possible toll evasion."
                })
                
            # 3. Duplicate/Repeated Passage
            # If the same vehicle ID is seen again but speed dropped to 0 and spiked back up rapidly
            # We simulate "tailgating" (two cars very close merged into one track) if speed variance is erratic
            
        return fraud_alerts

fraud_detector = FraudDetector()
