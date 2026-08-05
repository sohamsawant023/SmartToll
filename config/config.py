import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

# Camera settings
import json
# Preconfigured external cameras (IP, RTSP, CCTV, Video Files)
# Can be configured via an environment variable as JSON, or defaulted
default_camera_sources = {
    "ip_cam_1": "http://192.168.1.100/video",
    "rtsp_cam_1": "rtsp://admin:password@192.168.1.101/stream1",
    "test_video": "datasets/test_traffic.mp4"
}
raw_sources = os.getenv("CAMERA_SOURCES")
CAMERA_SOURCES = json.loads(raw_sources) if raw_sources else default_camera_sources
DEFAULT_CAMERA = os.getenv("CAMERA_SOURCE", 0)

# Path settings
DB_PATH = os.getenv("DB_PATH", os.path.join(BASE_DIR, "database", "smart_toll.db"))
YOLO_MODEL_PATH = os.getenv("YOLO_MODEL_PATH", os.path.join(BASE_DIR, "models", "yolov8n.pt"))

MODELS_DIR = os.path.join(BASE_DIR, "models")
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")

for path in [MODELS_DIR, DATASETS_DIR, OUTPUTS_DIR]:
    os.makedirs(path, exist_ok=True)

# Detection settings
CONFIDENCE_THRESHOLD = float(os.getenv("YOLO_CONFIDENCE_THRESHOLD", 0.5))

# Security
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "secret")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1440))
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
