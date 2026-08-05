import os
import pandas as pd
from datetime import datetime
from database.db_manager import DBManager
from utils.logger import setup_logger
from config.config import OUTPUTS_DIR

logger = setup_logger("report_generator")

class ReportGenerator:
    def __init__(self, db_manager: DBManager):
        self.db = db_manager

    def generate_csv_report(self, table_name: str, report_type: str):
        """Fetches data from a given table and exports it to CSV."""
        logger.info(f"Generating {report_type} report from {table_name}...")
        
        query = f"SELECT * FROM {table_name} ORDER BY timestamp DESC LIMIT 1000"
        records = self.db.fetch_all(query)
        
        if not records:
            logger.warning(f"No data found for report {report_type}.")
            return None
        
        df = pd.DataFrame(records)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_type}_report_{timestamp}.csv"
        filepath = os.path.join(OUTPUTS_DIR, filename)
        
        df.to_csv(filepath, index=False)
        logger.info(f"Report saved to {filepath}")
        
        # Log report generation in DB
        self.db.insert_record("reports", {
            "report_type": report_type,
            "file_path": filepath
        })
        
        return filepath

    def generate_all_reports(self):
        reports = {
            "Traffic": "traffic_statistics",
            "Revenue": "transactions",
            "Recommendations": "recommendations",
            "Anomalies": "anomalies",
            "System Logs": "system_logs"
        }
        
        for rep_name, table in reports.items():
            self.generate_csv_report(table, rep_name)
