import numpy as np
from datetime import datetime
from database.database_service import db_service
from ml.model_manager import model_manager
from utils.logger import setup_logger

logger = setup_logger("recommendation_engine")

class RecommendationEngine:
    def __init__(self, db_service):
        self.db = db_service

    def generate_recommendations(self):
        """Generates AI-driven recommendations based on current data and ML predictions."""
        # Query today's detections
        query_recent = f"SELECT * FROM vehicle_detection ORDER BY timestamp DESC LIMIT 100"
        recent_vehicles = self.db.fetch_all(query_recent)
        
        if not recent_vehicles:
            logger.info("No vehicles detected yet. Skipping recommendations generation.")
            return []
            
        logger.info("Generating intelligent recommendations...")
        recommendations = []
        
        # 1. Congestion Prediction using RF model and actual metrics
        try:
            rf_model = model_manager.get_model("rf_classifier")
            current_hour = datetime.now().hour
            
            # Compute real features from last 100 detections
            speeds = [v['speed'] for v in recent_vehicles if v['speed'] is not None]
            avg_speed = np.mean(speeds) if speeds else 30.0
            
            # Queue length calculation
            queue_length = sum(1 for v in recent_vehicles if v['speed'] is not None and v['speed'] < 5.0)
            
            # Predict congestion anomaly
            X_cong = np.array([[avg_speed, float(queue_length), 1, current_hour]]) 
            cong_pred = rf_model.predict(X_cong)[0]
            if cong_pred == 1 or queue_length > 10:
                recommendations.append({
                    "text": f"High congestion predicted on Lane 1 (Queue: {queue_length}). Open one more lane or redirect to Lane 4.",
                    "category": "Traffic"
                })
        except Exception as e:
            logger.error(f"Failed to use RF model: {e}")
            
        # 2. Heavy vehicle check using real metrics
        heavy_count = sum(1 for v in recent_vehicles if v['vehicle_type'] in ['Truck', 'Bus', 'Trailer', 'LCV'])
        heavy_ratio = heavy_count / len(recent_vehicles)
        if heavy_ratio > 0.25:
            recommendations.append({
                "text": f"Heavy vehicle congestion detected ({heavy_ratio*100:.1f}%). Suggest allocating Lane 3 for heavy trucks.",
                "category": "Operations"
            })
            
        # 3. Anomaly detection checks using Isolation Forest and real metrics
        try:
            iso_model = model_manager.get_model("iso_forest")
            # Query recent transaction amounts
            txns = self.db.fetch_all("SELECT toll_amount, lane_id FROM transactions ORDER BY id DESC LIMIT 10")
            if txns:
                avg_toll = np.mean([t['toll_amount'] for t in txns])
                lane_id = txns[0]['lane_id']
                X_anom = np.array([[avg_toll, 5.0, lane_id]]) # amount, time_diff, lane_id
                is_anom = iso_model.predict(X_anom)[0]
                if is_anom == -1:
                    recommendations.append({
                        "text": f"Suspicious transaction anomaly flagged by Isolation Forest on Lane {lane_id}. Manual audit recommended.",
                        "category": "Revenue"
                    })
        except Exception as e:
            logger.error(f"Failed to use Isolation Forest: {e}")

        # 4. Traffic prediction check using XGBoost model
        try:
            xgb_model = model_manager.get_model("xgb_predictor")
            current_hour = datetime.now().hour
            
            # Simple VPM check from timestamps
            vpm = 0
            for v in recent_vehicles:
                try:
                    # SQLite timestamp format: 2026-08-04 10:27:35
                    last_time = datetime.strptime(v['timestamp'], "%Y-%m-%d %H:%M:%S")
                    if (datetime.now() - last_time).total_seconds() < 60:
                        vpm += 1
                except Exception:
                    pass
                    
            features = np.array([[current_hour, 5, 1, max(1, vpm)]])
            pred_traffic = xgb_model.predict(features)[0]
            if pred_traffic > 10.0:
                recommendations.append({
                    "text": f"Peak traffic expected in next hour (Predicted rate: {pred_traffic:.1f} vehicles/min). Prepare additional booths.",
                    "category": "Traffic"
                })
        except Exception as e:
            pass

        # Save to database
        for rec in recommendations:
            self.db.insert_record("recommendations", {
                "recommendation_text": rec['text'],
                "category": rec['category'],
                "is_implemented": 0
            })
            logger.info(f"Generated Recommendation: {rec['text']}")

        return recommendations
