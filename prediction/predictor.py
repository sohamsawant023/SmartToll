"""
SystemPredictor — uses the centralized model_manager instead of loading
TensorFlow/joblib models independently.  TensorFlow (ANN) is NOT used;
XGBoost and Random Forest are loaded via model_manager.
"""
import numpy as np
from datetime import datetime
from database.db_manager import DBManager
from ml.model_manager import model_manager
from utils.logger import setup_logger

logger = setup_logger("predictor")


class SystemPredictor:
    def __init__(self, db_manager: DBManager):
        self.db = db_manager

    def run_all_predictions(self):
        """Runs predictions and stores them in the database."""
        logger.info("Running hourly predictions via model_manager...")
        now = datetime.now()
        current_hour = now.hour
        day_of_week = now.weekday()

        # Query recent vehicle count for feature construction
        query = "SELECT COUNT(*) as count FROM vehicle_detection WHERE timestamp >= datetime('now', '-1 hour')"
        res = self.db.fetch_all(query)
        prev_count = res[0]["count"] if res else 0

        # 1. Traffic Prediction (XGBoost)
        try:
            model = model_manager.get_model("xgb_predictor")
            X = np.array([[current_hour, prev_count, day_of_week, prev_count]])
            predicted_traffic = max(0.0, float(model.predict(X)[0]))
            self.db.insert_record("predictions", {
                "prediction_type": "Traffic",
                "target_time": now.strftime("%Y-%m-%d %H:%M:%S"),
                "predicted_value": predicted_traffic
            })
            logger.info(f"XGBoost Traffic Prediction: {predicted_traffic:.2f}")
        except Exception as e:
            logger.error(f"Traffic prediction failed: {e}")

        # 2. Revenue Prediction (XGBoost)
        try:
            model = model_manager.get_model("xgb_predictor")
            X = np.array([[current_hour, 5, day_of_week, prev_count]])
            predicted_revenue = max(0.0, float(model.predict(X)[0]) * 100)
            self.db.insert_record("predictions", {
                "prediction_type": "Revenue",
                "target_time": now.strftime("%Y-%m-%d %H:%M:%S"),
                "predicted_value": predicted_revenue
            })
            logger.info(f"XGBoost Revenue Prediction: ₹{predicted_revenue:.2f}")
        except Exception as e:
            logger.error(f"Revenue prediction failed: {e}")
