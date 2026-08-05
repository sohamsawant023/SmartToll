import pandas as pd
from typing import Dict, Any
from datetime import datetime, timedelta
from database.db_manager import DBManager
from utils.logger import setup_logger

logger = setup_logger("revenue_analytics")

class RevenueAnalytics:
    def __init__(self, db_manager: DBManager):
        self.db = db_manager

    def generate_revenue_report(self, days: int = 1) -> Dict[str, Any]:
        """Generates revenue analytics for the past N days."""
        time_threshold = datetime.now() - timedelta(days=days)
        query = f"SELECT * FROM transactions WHERE timestamp >= '{time_threshold.strftime('%Y-%m-%d %H:%M:%S')}'"
        records = self.db.fetch_all(query)
        
        if not records:
            return {"message": f"No transaction data available for the last {days} days."}
        
        df = pd.DataFrame(records)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        
        total_revenue = df['toll_amount'].sum()
        
        # Hourly Revenue
        hourly_revenue = df.groupby('hour')['toll_amount'].sum().to_dict()
        
        # Lane-wise Revenue
        lane_revenue = df.groupby('lane_id')['toll_amount'].sum().to_dict()
        
        # Revenue Loss (exempted vehicles)
        exempt_transactions = df[(df['is_exempt'] == 1) & (df['toll_amount'] == 0)]
        
        static_rates = {
            "Car": 50,
            "Truck": 150,
            "Bus": 120,
            "Motorcycle": 20
        }
        
        revenue_loss = 0
        for _, row in exempt_transactions.iterrows():
            revenue_loss += static_rates.get(row['vehicle_type'], 0)

        stats = {
            "total_revenue": round(total_revenue, 2),
            "hourly_revenue": hourly_revenue,
            "lane_wise_revenue": lane_revenue,
            "revenue_loss": round(revenue_loss, 2)
        }
        
        logger.info(f"Generated revenue analytics for the last {days} days.")
        return stats
