import os
import joblib
import xgboost as xgb
from utils.logger import setup_logger

logger = setup_logger("model_manager")

class ModelManager:
    """Loads and caches real ML models to enforce production ML usage."""
    def __init__(self):
        self.models = {}
        self.load_all_models()
        
    def load_all_models(self):
        logger.info("Loading AI Models into memory...")
        
        # XGBoost Revenue Predictor
        xgb_path = "models/xgb_predictor.json"
        if os.path.exists(xgb_path):
            model = xgb.XGBRegressor()
            model.load_model(xgb_path)
            self.models["xgb_predictor"] = model
            logger.info("Loaded XGBoost Predictor")
        else:
            raise FileNotFoundError(f"CRITICAL: Required XGBoost model missing at {xgb_path}")
            
        # Random Forest Anomaly Detector
        rf_path = "models/rf_classifier.pkl"
        if os.path.exists(rf_path):
            self.models["rf_classifier"] = joblib.load(rf_path)
            logger.info("Loaded Random Forest Classifier")
        else:
            raise FileNotFoundError(f"CRITICAL: Required Random Forest model missing at {rf_path}")
            
        # Isolation Forest Fraud Detector
        iso_path = "models/iso_forest.pkl"
        if os.path.exists(iso_path):
            self.models["iso_forest"] = joblib.load(iso_path)
            logger.info("Loaded Isolation Forest")
        else:
            raise FileNotFoundError(f"CRITICAL: Required Isolation Forest model missing at {iso_path}")

    def get_model(self, model_name: str):
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} is not loaded.")
        return self.models[model_name]

# Singleton instance
model_manager = ModelManager()
