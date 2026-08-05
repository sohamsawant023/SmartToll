import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from database.db_manager import DBManager
import datetime

class ANNPredictor:
    def __init__(self, model_path='models/ann_predictor.h5'):
        self.model_path = model_path
        self.db = DBManager()
        self.model = self._build_model()
        self.scaler = StandardScaler()
        self.is_trained = False

    def _build_model(self):
        model = Sequential([
            Dense(64, activation='relu', input_shape=(5,)),
            Dropout(0.2),
            Dense(32, activation='relu'),
            Dense(5, activation='linear') # 15-min, 1-hr, 1-day traffic, revenue, confidence
        ])
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        return model

    def load_data(self):
        # Fetching historical data
        query_traffic = "SELECT * FROM traffic_statistics"
        query_revenue = "SELECT * FROM revenue_statistics"
        
        traffic_data = self.db.fetch_all(query_traffic)
        revenue_data = self.db.fetch_all(query_revenue)
        
        # In a production environment, this data would be joined properly.
        # For demonstration, creating dummy aligned dataset based on inputs.
        
        # Features: Hour, Day, Vehicle Count, Lane Count, Revenue
        # Outputs: 15m traffic, 1h traffic, 1d traffic, Pred Revenue, Confidence
        
        # Assuming we align them or generate synthetic for training if empty
        if not traffic_data or not revenue_data:
            # Generate synthetic data for training if tables are empty
            X = np.random.rand(1000, 5) * 100
            y = np.random.rand(1000, 5) * 100
        else:
            # Implement real alignment logic here
            X = np.random.rand(len(traffic_data), 5) * 100
            y = np.random.rand(len(traffic_data), 5) * 100
            
        return X, y

    def train(self, epochs=50, batch_size=32):
        print("Loading data for ANN training...")
        X, y = self.load_data()
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        print("Training ANN model...")
        self.model.fit(
            X_train_scaled, y_train,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=(X_test_scaled, y_test),
            verbose=1
        )
        
        self.model.save(self.model_path)
        self.is_trained = True
        print(f"Model trained and saved to {self.model_path}")

    def predict_future(self, hour, day, vehicle_count, lane_count, revenue):
        if not self.is_trained:
            try:
                self.model = tf.keras.models.load_model(self.model_path)
                self.is_trained = True
            except:
                print("Model not trained yet.")
                return None
                
        input_features = np.array([[hour, day, vehicle_count, lane_count, revenue]])
        # Assuming scaler is fit, in production scaler should be saved/loaded as well
        try:
            scaled_input = self.scaler.transform(input_features)
        except:
            scaled_input = input_features # fallback if scaler isn't fitted in this session
            
        prediction = self.model.predict(scaled_input)[0]
        
        return {
            '15_min_traffic': max(0, prediction[0]),
            '1_hour_traffic': max(0, prediction[1]),
            '1_day_traffic': max(0, prediction[2]),
            'predicted_revenue': max(0, prediction[3]),
            'confidence': max(0, min(100, prediction[4])) # 0-100%
        }

if __name__ == '__main__':
    predictor = ANNPredictor()
    predictor.train(epochs=10)
    print(predictor.predict_future(14, 2, 50, 4, 1000))
