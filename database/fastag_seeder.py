import sqlite3
import random
import uuid
import os
import sys

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database_service import db_service
from utils.logger import setup_logger

logger = setup_logger("fastag_seeder")

INDIAN_STATES = ["MH", "KA", "DL", "TN", "UP", "AP", "GJ", "RJ", "PB", "TS", "HR", "WB", "CG", "MP", "KL", "OD"]
NAMES = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan", 
         "Saanvi", "Aadya", "Kiara", "Diya", "Pihu", "Prisha", "Ananya", "Avni", "Kavya", "Myra",
         "Rajesh", "Suresh", "Ramesh", "Priya", "Neha", "Pooja", "Rahul", "Amit", "Vikram", "Sunita"]
SURNAMES = ["Patil", "Deshmukh", "Sharma", "Verma", "Singh", "Reddy", "Rao", "Nair", "Menon", "Iyer",
            "Gupta", "Agarwal", "Jain", "Shah", "Patel", "Gowda", "Bhat", "Hegde", "Joshi", "Kulkarni"]
VEHICLE_TYPES = ["Car", "Bus", "Truck", "Motorcycle", "Van", "LCV"]

def generate_indian_plate():
    state = random.choice(INDIAN_STATES)
    rto = f"{random.randint(1, 99):02d}"
    letters = f"{chr(random.randint(65, 90))}{chr(random.randint(65, 90))}"
    numbers = f"{random.randint(1000, 9999)}"
    return f"{state}{rto}{letters}{numbers}"

def generate_fastag_data(count=100):
    data = []
    for _ in range(count):
        plate = generate_indian_plate()
        owner = f"{random.choice(NAMES)} {random.choice(SURNAMES)}"
        v_type = random.choice(VEHICLE_TYPES)
        fastag_id = f"FT-{uuid.uuid4().hex[:8].upper()}"
        
        # 80% chance of healthy balance, 15% low balance, 5% negative/blacklisted
        rand_val = random.random()
        if rand_val < 0.8:
            balance = random.uniform(500, 5000)
            status = "Active"
        elif rand_val < 0.95:
            balance = random.uniform(0, 150)
            status = "Low Balance"
        else:
            balance = random.uniform(-100, 0)
            status = "Blacklisted"
            
        data.append({
            "fastag_id": fastag_id,
            "plate_number": plate,
            "owner_name": owner,
            "vehicle_type": v_type,
            "balance": round(balance, 2),
            "status": status
        })
    return data

def seed_fastag():
    # Check if we already have records
    existing = db_service.fetch_all("SELECT COUNT(*) as cnt FROM fastag")
    if existing and existing[0]['cnt'] > 0:
        logger.info(f"Fastag table already contains {existing[0]['cnt']} records. Skipping seeding.")
        return

    data = generate_fastag_data(100)
    
    # Also add some specific hardcoded plates for easy testing
    data.append({
        "fastag_id": "FT-TEST001",
        "plate_number": "MH01AB1234",
        "owner_name": "Soham Developer",
        "vehicle_type": "Car",
        "balance": 5000.0,
        "status": "Active"
    })
    
    data.append({
        "fastag_id": "FT-TEST002",
        "plate_number": "KA05XYZ9999",
        "owner_name": "Test Truck",
        "vehicle_type": "Truck",
        "balance": 50.0,
        "status": "Low Balance"
    })
    
    inserted = 0
    for record in data:
        res = db_service.insert_record("fastag", record)
        if res:
            inserted += 1
            
    logger.info(f"Successfully seeded {inserted} Fastag records.")

if __name__ == "__main__":
    seed_fastag()
