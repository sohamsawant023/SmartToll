import sqlite3
import time
from database.db_manager import DBManager
from config.config import DB_PATH
from utils.logger import setup_logger

logger = setup_logger("database_service")

class DatabaseService(DBManager):
    """Service layer extending DBManager with connection pooling (thread safety) and retries."""
    
    def __init__(self):
        from config.config import DB_PATH
        super().__init__(DB_PATH)
        self._optimize_db()
        
    def _optimize_db(self):
        """Optimizes SQLite database for performance."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Enable Write-Ahead Logging (WAL) for better concurrency
            cursor.execute("PRAGMA journal_mode=WAL;")
            
            # Create indexes on timestamp and frequently queried columns
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_traffic_timestamp ON traffic_statistics (timestamp);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_revenue_timestamp ON revenue_statistics (timestamp);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON predictions (timestamp);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_recommendations_timestamp ON recommendations (timestamp);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_vehicle_detection_time ON vehicle_detection (timestamp);")
            
            conn.commit()
            conn.close()
            logger.info("Database optimized successfully (WAL enabled & Indexes created).")
        except Exception as e:
            logger.error(f"Failed to optimize database: {e}")

    def get_connection(self) -> sqlite3.Connection:
        max_retries = 3
        for attempt in range(max_retries):
            try:
                from config.config import DB_PATH
                conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
                conn.row_factory = sqlite3.Row
                return conn
            except sqlite3.Error as e:
                logger.error(f"Database connection error (Attempt {attempt+1}/{max_retries}): {e}")
                time.sleep(1)
        raise ConnectionError("Failed to connect to the database after retries.")

# Singleton instance for the app
db_service = DatabaseService()

