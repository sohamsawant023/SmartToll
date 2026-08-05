from typing import Dict, Any
import pandas as pd
from datetime import datetime, timedelta
from database.db_manager import DBManager
from utils.logger import setup_logger

logger = setup_logger("traffic_analytics")

class TrafficAnalytics:
    def __init__(self, db_manager: DBManager):
        self.db = db_manager

    def get_vehicles_per_interval(self, minutes: int = 60) -> int:
        """Returns the number of vehicles detected in the last N minutes."""
        time_threshold = datetime.now() - timedelta(minutes=minutes)
        query = f"SELECT COUNT(*) as count FROM vehicle_detection WHERE timestamp >= '{time_threshold.strftime('%Y-%m-%d %H:%M:%S')}'"
        result = self.db.fetch_all(query)
        return result[0]['count'] if result else 0

    def generate_daily_statistics(self) -> Dict[str, Any]:
        """Generates comprehensive daily statistics."""
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        query = f"SELECT * FROM vehicle_detection WHERE timestamp >= '{today_start.strftime('%Y-%m-%d %H:%M:%S')}'"
        records = self.db.fetch_all(query)
        
        if not records:
            return {"message": "No data available for today."}
        
        df = pd.DataFrame(records)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # VPM, VPH, VPD
        vpd = len(df)
        vph = vpd / 24.0 # approximate
        
        # Peak Hour
        df['hour'] = df['timestamp'].dt.hour
        peak_hour = df['hour'].value_counts().idxmax()
        
        # Peak Lane
        peak_lane = df['lane_id'].value_counts().idxmax()
        
        # Vehicle Distribution
        distribution = df['vehicle_type'].value_counts().to_dict()
        
        # Heavy Vehicle Percentage (Truck, Bus)
        heavy_vehicles = df[df['vehicle_type'].isin(['Truck', 'Bus'])]
        heavy_vehicle_percentage = (len(heavy_vehicles) / vpd) * 100 if vpd > 0 else 0
        
        stats = {
            "vehicles_per_day": vpd,
            "vehicles_per_hour_avg": round(vph, 2),
            "peak_hour": int(peak_hour),
            "peak_lane": int(peak_lane),
            "distribution": distribution,
            "heavy_vehicle_percentage": round(heavy_vehicle_percentage, 2)
        }
        
        # Get actual queue length: count vehicles with speed < 5.0 in the last 15 minutes
        queue_time_threshold = datetime.now() - timedelta(minutes=15)
        queue_query = f"SELECT COUNT(*) as count FROM vehicle_detection WHERE timestamp >= '{queue_time_threshold.strftime('%Y-%m-%d %H:%M:%S')}' AND speed < 5.0"
        queue_result = self.db.fetch_all(queue_query)
        average_queue_length = float(queue_result[0]['count']) if queue_result else 0.0

        # Save to DB
        self.db.insert_record("traffic_statistics", {
            "interval_type": "day",
            "vehicles_per_interval": vpd,
            "peak_lane": int(peak_lane),
            "average_queue_length": average_queue_length,
            "heavy_vehicle_percentage": round(heavy_vehicle_percentage, 2)
        })
        
        logger.info("Generated daily traffic statistics.")
        return stats
