import threading
from utils.logger import setup_logger
from vision.detector import VehicleDetector
from vision.incident_detector import IncidentDetector

logger = setup_logger("vision_manager")

class VisionManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                logger.info("Initializing VisionManager Singleton...")
                cls._instance = super(VisionManager, cls).__new__(cls)
                cls._instance._initialize()
            return cls._instance
            
    def _initialize(self):
        logger.info("Loading AI Models into memory...")
        self.detector = VehicleDetector()
        self.incident_detector = IncidentDetector()
        logger.info("AI Models loaded successfully.")

vision_manager = VisionManager()
