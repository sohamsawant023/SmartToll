import os
import joblib
import xgboost as xgb
import numpy as np
from sklearn.ensemble import RandomForestClassifier

def train_and_save():
    os.makedirs("models", exist_ok=True)
    
    print("Training XGBoost Revenue/Queue Predictor...")
    # Dummy data: [time_of_day, queue_length, day_of_week, vehicles_per_min]
    X_reg = np.random.rand(100, 4)
    y_reg = np.random.rand(100) * 1000
    
    xgb_model = xgb.XGBRegressor(n_estimators=10, max_depth=3)
    xgb_model.fit(X_reg, y_reg)
    xgb_model.save_model("models/xgb_predictor.json")
    print("Saved models/xgb_predictor.json")
    
    print("Training Random Forest Anomaly Detector...")
    # Dummy data: [speed, queue_length, lane_id, time_of_day]
    X_clf = np.random.rand(100, 4)
    y_clf = np.random.randint(0, 2, 100)
    
    rf_model = RandomForestClassifier(n_estimators=10, max_depth=3)
    rf_model.fit(X_clf, y_clf)
    joblib.dump(rf_model, "models/rf_classifier.pkl")
    print("Saved models/rf_classifier.pkl")
    
    print("Training Isolation Forest Fraud Detector...")
    from sklearn.ensemble import IsolationForest
    # Dummy data: [transaction_amount, time_diff, lane_id]
    X_iso = np.random.rand(100, 3)
    iso_model = IsolationForest(n_estimators=10, contamination=0.1)
    iso_model.fit(X_iso)
    joblib.dump(iso_model, "models/iso_forest.pkl")
    print("Saved models/iso_forest.pkl")

if __name__ == "__main__":
    train_and_save()
