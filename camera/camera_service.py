import time
import threading
import traceback
import torch
import cv2
import numpy as np
from utils.logger import setup_logger
from camera.stream_handler import StreamHandler
from database.database_service import db_service
from ocr.anpr_engine import anpr_engine
from utils.vehicle_filter import is_valid_toll_vehicle, canonical_name, get_toll_amount

logger = setup_logger("camera_service")

class CameraService:
    def __init__(self):
        self.running = False
        self.stream = None
        self.thread = None
        
        self.current_frame = None
        self.frame_condition = threading.Condition()
        
        from config.config import DEFAULT_CAMERA
        self.active_source = DEFAULT_CAMERA
        self._switch_requested = False
        
        # Telemetry & Diagnostics
        self.frames_received = 0
        self.frames_sent = 0
        self.dropped_frames = 0
        self.backend_status = "Initialized"
        self.stream_status = "Waiting"
        self.inference_time_ms = 0.0
        self.inference_fps = 0.0
        
        # Determine GPU/CPU mode
        self.hardware_mode = "GPU (CUDA)" if torch.cuda.is_available() else "CPU"
        
        # Tracking state for DB insertion and speed calculation
        self.tracker_state = {}
        
        # Initialize YOLO and Tracker
        from ultralytics import YOLO
        self.model = YOLO("datasets/best.pt" if torch.cuda.is_available() else "yolov8n.pt")
        
    def get_available_sources(self):
        from config.config import CAMERA_SOURCES
        sources = StreamHandler.detect_local_cameras()
        for name, url in CAMERA_SOURCES.items():
            cam_type = "IP/RTSP Camera" if str(url).startswith('http') or str(url).startswith('rtsp') else "Video File"
            sources.append({
                "id": url, "name": name, "type": cam_type, "resolution": "Unknown", "fps": 30, "status": "Configured"
            })
        for s in sources:
            if str(s["id"]) == str(self.active_source):
                s["status"] = "Active"
                if self.stream:
                    s["resolution"] = self.stream.get_resolution()
                    s["fps"] = self.stream.get_fps()
        return sources

    def switch_source(self, source_id):
        logger.info(f"Switching camera source to {source_id}")
        try: source_id = int(source_id)
        except ValueError: pass
        self.active_source = source_id
        self._switch_requested = True
        return {"status": "switching", "source": source_id}

    def generate_frames(self):
        while True:
            with self.frame_condition:
                self.frame_condition.wait(timeout=2.0)
                frame_to_encode = self.current_frame
                
            if frame_to_encode is not None:
                ret, buffer = cv2.imencode('.jpg', frame_to_encode, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if ret:
                    frame = buffer.tobytes()
                    self.frames_sent += 1
                    yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            else:
                time.sleep(0.5)

    def start(self):
        if self.running: return {"status": "already running"}
        self.running = True
        self.thread = threading.Thread(target=self._vision_loop, daemon=True)
        self.thread.start()
        logger.info("Camera service started.")
        return {"status": "started"}

    def stop(self):
        self.running = False
        if self.stream:
            self.stream.release()
            self.stream = None
        logger.info("Camera service stopped.")
        return {"status": "stopped"}

    def status(self):
        return {
            "status": "running" if self.running else "stopped", 
            "active_source": self.active_source,
            "stream_endpoint_status": self.stream_status,
            "resolution": self.stream.get_resolution() if self.stream else "Unknown",
            "fps": round(self.inference_fps, 1),
            "inference_time_ms": round(self.inference_time_ms, 1)
        }

    def _vision_loop(self):
        frame_times = []
        frame_count = 0
        
        while self.running:
            try:
                if self.stream is None or self._switch_requested:
                    if self.stream:
                        self.stream.release()
                        self.stream = None
                    self._switch_requested = False
                    self.backend_status = "Connecting"
                    logger.info(f"Attempting to connect to camera stream: {self.active_source}...")
                    self.stream = StreamHandler(source=self.active_source)
                    self.backend_status = "Connected"
                    self.stream_status = "Active"
                    self.tracker_state.clear()
                
                for frame in self.stream.get_frame():
                    if not self.running or self._switch_requested:
                        break
                        
                    start_time = time.time()
                    self.frames_received += 1
                    
                    # Performance Optimization: Frame Skipping
                    frame_count += 1
                    if frame_count % 2 != 0:
                        continue # Skip even frames to maintain 30+ FPS inference
                    
                    # Run YOLO Inference with native ByteTrack (Resized for speed)
                    small_frame = cv2.resize(frame, (640, 480))
                    results = self.model.track(small_frame, persist=True, tracker="bytetrack.yaml", verbose=False)
                    
                    tracked_objects = []
                    allowed_classes = [0, 1, 2, 3, 5, 7] # COCO: person, bicycle, car, motorcycle, bus, truck
                    
                    for r in results:
                        boxes = r.boxes
                        for box in boxes:
                            if box.id is not None:
                                conf = float(box.conf[0])
                                cls = int(box.cls[0])
                                track_id = int(box.id[0])
                                if cls in allowed_classes and conf > 0.4:
                                    x1, y1, x2, y2 = box.xyxy[0]
                                    # Scale back
                                    x1 = int(x1 * (frame.shape[1] / 640))
                                    y1 = int(y1 * (frame.shape[0] / 480))
                                    x2 = int(x2 * (frame.shape[1] / 640))
                                    y2 = int(y2 * (frame.shape[0] / 480))
                                    tracked_objects.append([x1, y1, x2, y2, track_id, cls, conf])
                    
                    annotated_frame = frame.copy()
                    
                    # Draw Lane Separators
                    lane_width = annotated_frame.shape[1] // 4
                    for i in range(1, 4):
                        cv2.line(annotated_frame, (i * lane_width, 0), (i * lane_width, annotated_frame.shape[0]), (50, 50, 50), 2)
                        cv2.putText(annotated_frame, f"LANE {i}", (i * lane_width - 80, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
                    cv2.putText(annotated_frame, "LANE 4", (annotated_frame.shape[1] - 80, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
                    
                    batch_records = []
                    current_ids = set()
                    
                    toll_line_y = int(annotated_frame.shape[0] * 0.70)
                    cv2.line(annotated_frame, (0, toll_line_y), (annotated_frame.shape[1], toll_line_y), (0, 255, 255), 2)
                    
                    for track in tracked_objects:
                        x1, y1, x2, y2, track_id, cls, conf = track
                        cls_name = self.model.names[cls] if hasattr(self.model, 'names') else str(cls)
                        
                        # Map generic COCO to SmartToll pricing classes
                        class_map = {0: "Person", 1: "Motorcycle", 2: "Car", 3: "Motorcycle", 5: "Bus", 7: "Truck"}
                        cls_name = class_map.get(cls, "Car")
                        
                        # ── Vehicle Filter ────────────────────────────────────
                        # Normalise to canonical name for DB/analytics
                        _is_toll = is_valid_toll_vehicle(cls_name)
                        if _is_toll:
                            cls_name = canonical_name(cls_name)
                        
                        cX = (x1 + x2) // 2
                        cY = (y1 + y2) // 2
                        lane_id = min((cX // lane_width) + 1, 4)
                        current_ids.add(track_id)
                        
                        speed = 0
                        direction = "Down"
                        status = "Moving"
                        alert = ""
                        
                        if track_id in self.tracker_state:
                            prev_cY = self.tracker_state[track_id]["y"]
                            prev_time = self.tracker_state[track_id]["time"]
                            time_diff = start_time - prev_time
                            pixel_diff = cY - prev_cY
                            
                            if time_diff > 0:
                                speed = min(120, max(0, int((abs(pixel_diff) / time_diff) * 0.15)))
                                
                            direction = "Down" if pixel_diff > 0 else "Up"
                            
                            # Advanced Detection (Phase 4)
                            if speed < 2:
                                self.tracker_state[track_id]["stopped_time"] = self.tracker_state[track_id].get("stopped_time", 0) + time_diff
                                if self.tracker_state[track_id]["stopped_time"] > 3:
                                    status = "STOPPED"
                                    alert = "STOPPED VEHICLE"
                            else:
                                self.tracker_state[track_id]["stopped_time"] = 0
                                
                            if direction == "Up" and cY > (annotated_frame.shape[0] * 0.3):
                                alert = "WRONG WAY"
                        else:
                            self.tracker_state[track_id] = {"x": cX, "y": cY, "time": start_time, "recorded": False, "stopped_time": 0}
                            
                        self.tracker_state[track_id].update({"x": cX, "y": cY, "time": start_time, "speed": speed, "direction": direction})
                        
                        # Phase 1: Record Detection — ONLY valid toll vehicles
                        if _is_toll and not self.tracker_state[track_id]["recorded"]:
                            self.tracker_state[track_id]["recorded"] = True
                            import uuid
                            vehicle_id = f"VEH-{uuid.uuid4().hex[:8].upper()}"
                            batch_records.append({
                                "vehicle_id": vehicle_id, "track_id": int(track_id), "vehicle_type": cls_name,
                                "confidence": float(conf), "direction": direction, "bounding_box": f"[{x1},{y1},{x2},{y2}]",
                                "source": "Camera" if str(self.active_source).isdigit() else "Video"
                            })
                            
                        # Store position for Heatmap — ONLY valid toll vehicles
                        if _is_toll:
                            threading.Thread(target=db_service.insert_record, args=("vehicle_positions", {
                                "track_id": int(track_id),
                                "x": cX,
                                "y": cY,
                                "lane": lane_id,
                                "speed": speed
                            }), daemon=True).start()
                            
                        # Phase 2: Virtual Toll Line crossing — ONLY valid toll vehicles
                        if _is_toll and y2 > toll_line_y and not self.tracker_state[track_id].get("tolled", False) and direction == "Down":
                            self.tracker_state[track_id]["tolled"] = True
                            cv2.line(annotated_frame, (0, toll_line_y), (annotated_frame.shape[1], toll_line_y), (255, 255, 255), 4)
                            
                            amount = get_toll_amount(cls_name)
                            
                            # Phase 4: Read Number Plate — only for valid vehicles
                            plate_text, plate_conf = anpr_engine.read_plate(frame, (x1, y1, x2, y2))
                            if not plate_text:
                                plate_text = "Plate Not Visible"
                            hsrp_status = plate_text != "Plate Not Visible"
                            
                            import uuid
                            threading.Thread(target=db_service.insert_record, args=("transactions", {
                                "transaction_id": f"TXN-{uuid.uuid4().hex[:10].upper()}", "lane_id": lane_id, 
                                "vehicle_type": cls_name, "toll_amount": amount, "status": "Success",
                                "plate_number": plate_text, "hsrp_status": hsrp_status,
                                "track_id": int(track_id), "confidence": float(conf), "speed": speed,
                                "bounding_box": f"[{x1},{y1},{x2},{y2}]", "image_path": "Camera"
                            }), daemon=True).start()
                            
                        # Phase 4: Alert Logging
                        if alert and not self.tracker_state[track_id].get("alert_logged", False):
                            self.tracker_state[track_id]["alert_logged"] = True
                            threading.Thread(target=db_service.insert_record, args=("anomalies", {
                                "anomaly_type": "Traffic", "description": f"{alert} detected in Lane {lane_id}", "severity": "CRITICAL"
                            }), daemon=True).start()
                            
                        # Draw Phase 4 HUD
                        color = (0, 0, 255) if alert else (0, 255, 0) if status == "Moving" else (0, 165, 255)
                        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(annotated_frame, f"ID:{track_id} {cls_name} | {speed}km/h | L{lane_id} | {direction}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                        if alert:
                            cv2.putText(annotated_frame, f"!! {alert} !!", (x1, y1 - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                            
                    # Cleanup old trackers
                    for old_id in list(self.tracker_state.keys()):
                        if old_id not in current_ids and (start_time - self.tracker_state[old_id]["time"]) > 2.0:
                            del self.tracker_state[old_id]
                            
                    if batch_records:
                        threading.Thread(target=self._batch_insert, args=(batch_records,), daemon=True).start()
                    
                    with self.frame_condition:
                        self.current_frame = annotated_frame
                        self.frame_condition.notify_all()
                        
                    end_time = time.time()
                    self.inference_time_ms = (end_time - start_time) * 1000
                    
                    frame_times.append(end_time)
                    if len(frame_times) > 30: frame_times.pop(0)
                    if len(frame_times) > 1:
                        self.inference_fps = len(frame_times) / (frame_times[-1] - frame_times[0])
                    
            except Exception as e:
                logger.error(f"Camera stream error: {e}")
                self.backend_status, self.stream_status = "Error", f"Disconnected: {e}"
                if self.stream:
                    try: self.stream.release()
                    except: pass
                    self.stream = None
                if self.running:
                    time.sleep(2)

    def _batch_insert(self, records):
        for record in records:
            db_service.insert_record("vehicles", record)

camera_service = CameraService()
