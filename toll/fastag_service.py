import time
from typing import Dict, Any, Optional, Tuple
from database.database_service import db_service
from utils.logger import setup_logger

logger = setup_logger("fastag_service")

class FastagService:
    def __init__(self):
        # Time window in seconds for duplicate checks (e.g. 5 minutes)
        self.duplicate_window = 300

    def get_fastag_info(self, plate_number: str) -> Optional[Dict[str, Any]]:
        """Retrieve Fastag info for a given plate."""
        query = "SELECT * FROM fastag WHERE plate_number = ?"
        results = db_service.fetch_all(query, (plate_number,))
        if results:
            return results[0]
        return None

    def check_duplicate(self, plate_number: str) -> bool:
        """Check if the vehicle was charged recently."""
        if not plate_number:
            return False
            
        query = """
            SELECT timestamp FROM transactions 
            WHERE plate_number = ? 
            ORDER BY id DESC LIMIT 1
        """
        results = db_service.fetch_all(query, (plate_number,))
        
        if results:
            last_timestamp_str = results[0]['timestamp']
            try:
                # Basic parsing, depends on how sqlite stores timestamp string
                import datetime
                last_time = datetime.datetime.strptime(last_timestamp_str, "%Y-%m-%d %H:%M:%S")
                delta = (datetime.datetime.now() - last_time).total_seconds()
                if delta < self.duplicate_window:
                    logger.info(f"Duplicate toll attempt for {plate_number}. Ignored.")
                    return True
            except Exception as e:
                logger.error(f"Error parsing timestamp {last_timestamp_str}: {e}")
                
        return False

    def process_fastag_payment(self, plate_number: str, toll_amount: float) -> Tuple[bool, str, float]:
        """
        Deduct toll from Fastag.
        Returns: (success, status_message, new_balance)
        """
        info = self.get_fastag_info(plate_number)
        if not info:
            return False, "No Fastag", 0.0
            
        fastag_id = info['fastag_id']
        current_balance = info['balance']
        status = info['status']
        
        if status == "Blacklisted":
            return False, "Blacklisted Fastag", current_balance
            
        if current_balance >= toll_amount:
            new_balance = current_balance - toll_amount
            new_status = "Active" if new_balance > 200 else "Low Balance"
            
            # Update DB
            query = "UPDATE fastag SET balance = ?, status = ?, last_updated = CURRENT_TIMESTAMP WHERE fastag_id = ?"
            db_service.execute_query(query, (new_balance, new_status, fastag_id))
            
            return True, "Success", new_balance
        else:
            return False, "Insufficient Balance", current_balance

fastag_service = FastagService()
