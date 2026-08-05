import logging
import os
from datetime import datetime

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

# Centralized loggers dictionary to prevent duplicate handlers
_loggers = {}

def get_specific_logger(name: str, log_file: str) -> logging.Logger:
    if name in _loggers:
        return _loggers[name]
        
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    if not logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Specific File Handler
        file_path = os.path.join(LOGS_DIR, f"{log_file}_{datetime.now().strftime('%Y-%m-%d')}.log")
        file_handler = logging.FileHandler(file_path)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Error File Handler (Catches all errors across the app)
        error_path = os.path.join(LOGS_DIR, f"error_{datetime.now().strftime('%Y-%m-%d')}.log")
        error_handler = logging.FileHandler(error_path)
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        
        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(error_handler)
        logger.addHandler(console_handler)
        
    _loggers[name] = logger
    return logger

def setup_logger(name: str) -> logging.Logger:
    """Legacy compatibility for existing modules. Maps to system.log mostly."""
    if "predict" in name or "engine" in name:
        return get_specific_logger(name, "predictions")
    elif "camera" in name or "detector" in name or "tracker" in name:
        return get_specific_logger(name, "camera")
    else:
        return get_specific_logger(name, "system")
