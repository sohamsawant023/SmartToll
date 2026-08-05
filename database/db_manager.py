import sqlite3
from typing import List, Dict, Any, Optional
from utils.logger import setup_logger
from config.config import DB_PATH
import os

logger = setup_logger("db_manager")

class DBManager:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        # Ensure database directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        # Optimize SQLite for highly concurrent reads/writes
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def init_db(self):
        """Initializes all necessary tables in the SQLite database."""
        logger.info(f"Initializing database at {self.db_path}")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # vehicles (Phase 1 Requirement)
            # vehicles (For older queries)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_id TEXT,
                    track_id INTEGER,
                    vehicle_type TEXT,
                    confidence REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    direction TEXT,
                    bounding_box TEXT,
                    source TEXT,
                    speed REAL
                )
            ''')
            
            # vehicle_detection (For newer queries)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicle_detection (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_id TEXT,
                    track_id INTEGER,
                    vehicle_type TEXT,
                    confidence REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    direction TEXT,
                    bounding_box TEXT,
                    source TEXT,
                    speed REAL
                )
            ''')
            
            # Migrate existing tables safely
            try:
                cursor.execute("ALTER TABLE vehicle_detection ADD COLUMN speed REAL DEFAULT 0.0")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE vehicles ADD COLUMN speed REAL DEFAULT 0.0")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE vehicle_detection ADD COLUMN emergency_flag BOOLEAN DEFAULT 0")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE vehicle_detection ADD COLUMN person_detection BOOLEAN DEFAULT 0")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN plate_number TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN status TEXT DEFAULT 'Success'")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN hsrp_status BOOLEAN DEFAULT 0")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN confidence REAL DEFAULT 0.0")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN speed REAL DEFAULT 0.0")
            except sqlite3.OperationalError:
                pass
            try:
                pass # Removed lane_id migration
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN bounding_box TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN image_path TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE transactions ADD COLUMN track_id INTEGER DEFAULT 0")
            except sqlite3.OperationalError:
                pass

            # traffic_statistics
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS traffic_statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    interval_type TEXT, -- e.g., 'minute', 'hour', 'day'
                    vehicles_per_interval INTEGER,
                    peak_lane INTEGER,
                    average_queue_length REAL,
                    heavy_vehicle_percentage REAL
                )
            ''')

            # revenue_statistics
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS revenue_statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    interval_type TEXT,
                    total_revenue REAL,
                    total_vehicles INTEGER
                )
            ''')

            # transactions
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_id TEXT UNIQUE,
                    fastag_id TEXT,
                    plate_number TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    vehicle_type TEXT,
                    toll_amount REAL,
                    is_exempt BOOLEAN,
                    status TEXT DEFAULT 'Success'
                )
            ''')
            
            # fastag
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS fastag (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fastag_id TEXT UNIQUE,
                    plate_number TEXT UNIQUE,
                    owner_name TEXT,
                    vehicle_type TEXT,
                    balance REAL DEFAULT 0.0,
                    status TEXT DEFAULT 'Active',
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # plates (For ANPR Logs)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS plates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plate_number TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    confidence REAL,
                    vehicle_type TEXT,
                    image_path TEXT
                )
            ''')
            
            # Create Anomaly Logging Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS anomalies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    anomaly_type TEXT NOT NULL,
                    description TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create Vehicle Positions Table for Heatmap
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicle_positions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    track_id INTEGER NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    x INTEGER NOT NULL,
                    y INTEGER NOT NULL,
                    speed INTEGER NOT NULL
                )
            ''')

            # users (For Admin Panel)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password_hash TEXT,
                    role TEXT DEFAULT 'Admin',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # weather
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS weather (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    temperature REAL,
                    condition TEXT, -- 'Rain', 'Fog', 'Clear'
                    visibility REAL
                )
            ''')

            # predictions
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    prediction_type TEXT, -- 'Traffic', 'Revenue'
                    target_time DATETIME,
                    predicted_value REAL
                )
            ''')

            # congestion
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS congestion (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    lane_id INTEGER,
                    congestion_level TEXT, -- 'Low', 'Medium', 'High'
                    congestion_score REAL
                )
            ''')

            # anomalies
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS anomalies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    anomaly_type TEXT, -- 'Fraud', 'Traffic', 'Revenue'
                    description TEXT,
                    severity TEXT
                )
            ''')

            # recommendations
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    recommendation_text TEXT,
                    category TEXT, -- 'Operations', 'Revenue', 'Traffic'
                    is_implemented BOOLEAN DEFAULT 0
                )
            ''')
            
            # incidents
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    incident_type TEXT, -- 'Stopped Vehicle', 'Wrong Way', 'Emergency'
                    description TEXT,
                    severity TEXT
                )
            ''')

            # reports
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    report_type TEXT,
                    file_path TEXT
                )
            ''')

            # system_logs
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    module TEXT,
                    log_level TEXT,
                    message TEXT
                )
            ''')
            
            conn.commit()
            logger.info("Database initialization complete.")

    def execute_query(self, query: str, params: tuple = ()) -> None:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Database error during execute_query: {e}")

    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Database error during fetch_all: {e}")
            return []

    def insert_record(self, table: str, data: Dict[str, Any]) -> Optional[int]:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?'] * len(data))
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, tuple(data.values()))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"Database error during insert_record on {table}: {e}")
            return None

if __name__ == "__main__":
    db = DBManager()
