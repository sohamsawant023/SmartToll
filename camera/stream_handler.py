import cv2
import time
from utils.logger import setup_logger

logger = setup_logger("stream_handler")

class StreamHandler:
    def __init__(self, source: str | int = 0):
        self.source = source
        self.cap = None
        self.running = False
        
        # Auto-fallback logic
        sources_to_try = [self.source]
        if str(self.source) == '0':
            sources_to_try = [0, 1, 2, "datasets/test_traffic.mp4"]
            
        for s in sources_to_try:
            logger.info(f"Attempting to open video source: {s}")
            import os
            # Use CAP_DSHOW on Windows for fast/stable local cam loading
            if os.name == 'nt' and isinstance(s, int):
                self.cap = cv2.VideoCapture(s, cv2.CAP_DSHOW)
            else:
                self.cap = cv2.VideoCapture(s)
            
            if self.cap and self.cap.isOpened():
                self.source = s
                self.running = True
                width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = self.cap.get(cv2.CAP_PROP_FPS)
                logger.info(f"Camera opened successfully: {s}. Resolution: {width}x{height}, Target FPS: {fps}")
                break
            else:
                logger.warning(f"Failed to open video source: {s}")
                
        if not self.running:
            logger.error(f"All fallback video sources failed.")
            raise ValueError(f"Unable to open any video source (tried: {sources_to_try})")

    def get_frame(self):
        """Yields frames from the video synchronously to avoid dropping frames."""
        retry_count = 0
        while self.running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                if isinstance(self.source, str) and not self.source.startswith("http"):
                    # Loop video file seamlessly
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    retry_count += 1
                    logger.warning(f"Unable to read frame (Retry {retry_count}/15).")
                    if retry_count > 15:
                        logger.error("Camera disconnected permanently.")
                        self.running = False
                        break
                    time.sleep(2.0)
                    
                    # Try to reinitialize camera if disconnected
                    self.cap.release()
                    self.cap = cv2.VideoCapture(self.source)
                    continue
            
            retry_count = 0
            if frame is not None and frame.size > 0:
                yield frame
            else:
                time.sleep(0.01)

    def get_fps(self):
        return self.cap.get(cv2.CAP_PROP_FPS) if self.cap else 0

    def release(self):
        self.running = False
        if self.cap:
            self.cap.release()
        logger.info(f"Released video source: {self.source}")

    def get_resolution(self):
        if self.cap and self.cap.isOpened():
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return f"{width}x{height}"
        return "Unknown"

    @staticmethod
    def detect_local_cameras(max_cameras=5):
        available_cameras = []
        for i in range(max_cameras):
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened():
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                available_cameras.append({
                    "id": i,
                    "name": f"Local Camera {i}",
                    "type": "Webcam/USB",
                    "resolution": f"{width}x{height}",
                    "fps": fps if fps > 0 else 30,
                    "status": "Available"
                })
                cap.release()
        return available_cameras
