from typing import Dict, Any
from database.database_service import db_service
from reports.report_generator import ReportGenerator
from utils.logger import setup_logger

logger = setup_logger("report_service")

class ReportService:
    def __init__(self):
        self.generator = ReportGenerator(db_service)

    def generate_daily_reports(self):
        """Scheduled daily"""
        logger.info("Scheduler triggered daily reports.")
        self.generator.generate_all_reports()

    def get_report_status(self, interval: str) -> Dict[str, Any]:
        """API Endpoints: /reports/daily, weekly, monthly"""
        try:
            query = "SELECT * FROM reports ORDER BY timestamp DESC LIMIT 5"
            res = db_service.fetch_all(query)
            # convert sqlite3.Row to dict
            recent = [dict(r) for r in res]
        except Exception as e:
            logger.warning(f"Failed to fetch reports: {e}. Table might not exist yet.")
            recent = []
            
        return {"interval": interval, "recent_reports": recent, "status": "active"}

report_service = ReportService()
