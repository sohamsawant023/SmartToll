import cv2
import numpy as np
import base64
from datetime import datetime, timedelta
from database.database_service import db_service
from utils.logger import setup_logger

logger = setup_logger("heatmap_service")

class HeatmapService:
    def __init__(self):
        self.width = 1280
        self.height = 720
        self.lookback_seconds = 10 # Accumulate last 10 seconds for live positions

    def generate_heatmap(self) -> str:
        # Get points from DB
        now = datetime.now()
        min_ago = now - timedelta(seconds=self.lookback_seconds)
        
        query = f"SELECT x, y FROM vehicle_positions WHERE timestamp >= '{min_ago.strftime('%Y-%m-%d %H:%M:%S')}'"
        try:
            res = db_service.fetch_all(query)
        except Exception as e:
            logger.error(f"Failed to fetch vehicle positions: {e}")
            res = []
            
        # Create blank density map
        density = np.zeros((self.height, self.width), dtype=np.float32)
        
        # Add points
        for row in res:
            x, y = row['x'], row['y']
            if 0 <= x < self.width and 0 <= y < self.height:
                density[y, x] += 25.0 # Weight per vehicle
                
        # Apply Gaussian Blur
        if len(res) > 0:
            density = cv2.GaussianBlur(density, (91, 91), 35)
            
        # Normalize to 0-255 using a FIXED max density threshold, so 1 vehicle isn't RED
        # Blue -> Green -> Yellow -> Red
        FIXED_MAX_DENSITY = 100.0
        
        # Cap at FIXED_MAX_DENSITY, then scale to 255
        density = np.clip(density, 0, FIXED_MAX_DENSITY)
        density = (density / FIXED_MAX_DENSITY) * 255.0
            
        density_8u = np.uint8(density)
        
        # Apply Jet Colormap (Blue -> Green -> Yellow -> Orange -> Red)
        heatmap = cv2.applyColorMap(density_8u, cv2.COLORMAP_JET)
        
        # Set alpha channel: transparent where density is low
        # We need a smooth alpha transition
        b_channel, g_channel, r_channel = cv2.split(heatmap)
        alpha = np.where(density_8u > 1, np.clip(density_8u * 1.5, 0, 255), 0).astype(np.uint8)
        
        heatmap_rgba = cv2.merge((b_channel, g_channel, r_channel, alpha))
        
        ret, buf = cv2.imencode(".png", heatmap_rgba)
        if not ret:
            return ""
        return base64.b64encode(buf.tobytes()).decode("utf-8")

heatmap_service = HeatmapService()
