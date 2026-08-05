"""
Dataset Demo Service
Runs YOLO detection on uploaded images (single/batch/folder).
Stores results in SQLite exactly as live camera does.
Feeds into all existing analytics (traffic, revenue, fraud, congestion).
"""
import cv2
import time
import base64
import numpy as np
import threading
from pathlib import Path
from typing import List, Dict, Any, Optional

from vision.vision_manager import vision_manager
from analytics.fraud_detector import fraud_detector
from analytics.toll_calculator import toll_calculator
from database.database_service import db_service
from ocr.anpr_engine import anpr_engine
from utils.logger import setup_logger
from utils.vehicle_filter import is_valid_toll_vehicle, canonical_name, get_toll_amount

logger = setup_logger("dataset_demo_service")

SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".mp4", ".avi", ".mov", ".mkv"}


def _encode_image_b64(frame: np.ndarray, quality: int = 85) -> str:
    """Encode a BGR numpy frame to base64 JPEG string."""
    ret, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ret:
        return ""
    return base64.b64encode(buf.tobytes()).decode("utf-8")


class DatasetDemoService:
    def __init__(self):
        self.detector = vision_manager.detector
        self.incident_detector = vision_manager.incident_detector

        # Session state
        self._lock = threading.Lock()
        self.images: List[Dict[str, Any]] = []   # [{name, data_bytes, type, etc}]
        self.current_index: int = 0
        self.is_playing: bool = False
        self._play_thread: Optional[threading.Thread] = None
        self.playback_speed: float = 1.0          # 1x / 2x / 4x
        self._stop_event = threading.Event()
        
        # Cache for fast video playback
        self.active_video_cap = None
        self.active_video_path = None

        # Per-session statistics
        self.stats = self._empty_stats()

    # ─── Statistics ───────────────────────────────────────────────────────────
    def _empty_stats(self) -> Dict[str, Any]:
        return {
            "images_uploaded":   0,
            "images_processed":  0,
            "objects_detected":  0,
            "class_counts": {
                "Car": 0, "Bus": 0, "Truck": 0, "Motorcycle": 0,
                "Van": 0, "LCV": 0, "Auto Rickshaw": 0, "Pickup": 0,
                "Ambulance": 0, "Police Vehicle": 0, "Fire Truck": 0,
                "Person": 0, "Pedestrian": 0, "Bicycle": 0,
            },
            "total_inference_ms":  0.0,
            "total_confidence":    0.0,
            "conf_count":          0,
        }

    @property
    def avg_inference_ms(self) -> float:
        n = self.stats["images_processed"]
        return round(self.stats["total_inference_ms"] / n, 2) if n else 0.0

    @property
    def avg_confidence(self) -> float:
        n = self.stats["conf_count"]
        return round(self.stats["total_confidence"] / n, 4) if n else 0.0

    # ─── Image Loading ────────────────────────────────────────────────────────
    def load_images(self, image_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Accepts a list of {"name": str, "data": bytes} or video paths.
        Validates, deduplicates by name, resets session.
        """
        with self._lock:
            self._stop_playback()
            self.images = []
            self.stats = self._empty_stats()
            self.current_index = 0
            self.tolled_track_ids = set()

            loaded, skipped = 0, 0
            for item in image_list:
                name = item.get("name", "unknown")
                ext = Path(name).suffix.lower()
                if ext not in SUPPORTED_FORMATS:
                    skipped += 1
                    continue
                    
                if item.get("type") == "video":
                    vpath = item["video_path"]
                    cap = cv2.VideoCapture(vpath)
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    if frame_count > 0:
                        for i in range(frame_count):
                            self.images.append({
                                "name": f"{name} [Frame {i}]",
                                "video_path": vpath,
                                "frame_index": i,
                                "type": "video_frame"
                            })
                        loaded += 1
                    else:
                        skipped += 1
                    cap.release()
                else:
                    data = item.get("data", b"")
                    if not data:
                        skipped += 1
                        continue
                    self.images.append({"name": name, "data": data, "type": "image"})
                    loaded += 1

            self.stats["images_uploaded"] = loaded
            logger.info(f"Loaded {loaded} files resulting in {len(self.images)} total frames ({skipped} skipped)")
            return {"loaded": loaded, "skipped": skipped, "total": len(self.images)}

    def _get_frame_from_item(self, item: Dict[str, Any]) -> Optional[np.ndarray]:
        if item.get("type") == "video_frame":
            vpath = item["video_path"]
            idx = item["frame_index"]
            # Fast consecutive read
            if self.active_video_path == vpath and self.active_video_cap is not None:
                current_pos = int(self.active_video_cap.get(cv2.CAP_PROP_POS_FRAMES))
                if current_pos != idx:
                    self.active_video_cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            else:
                if self.active_video_cap:
                    self.active_video_cap.release()
                self.active_video_cap = cv2.VideoCapture(vpath)
                self.active_video_cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                self.active_video_path = vpath
                
            ret, frame = self.active_video_cap.read()
            return frame if ret else None
        else:
            nparr = np.frombuffer(item["data"], np.uint8)
            return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # ─── Core Detection ───────────────────────────────────────────────────────
    def process_image(self, index: int) -> Dict[str, Any]:
        """
        Run YOLO on image[index].
        Returns: {original_b64, detected_b64, detections, inference_ms, summary}
        Stores results in DB.
        """
        with self._lock:
            if not self.images or index >= len(self.images):
                return {"error": "Index out of range"}
            item = self.images[index]

        frame = self._get_frame_from_item(item)
        if frame is None:
            return {"error": f"Could not decode image/frame: {item['name']}"}

        original_b64 = _encode_image_b64(frame)

        # Run YOLO
        t0 = time.time()
        try:
            detections = self.detector.detect(frame)
        except Exception as e:
            logger.error(f"YOLO detection failed: {e}")
            detections = []
        inference_ms = round((time.time() - t0) * 1000, 2)

        # Draw bounding boxes
        annotated = frame.copy()
        frame_width = annotated.shape[1]
        lane_width = frame_width / 4

        summary = {}
        batch_records = []
        fraud_objs = []
        tracked_objects = []
        current_time = time.time()

        for idx, (bbox, cls_name, conf, track_id, direction) in enumerate(detections):
            x1, y1, x2, y2 = bbox
            cX = int((x1 + x2) / 2)
            cY = int((y1 + y2) / 2)
            lane_id = min(max(int(cX / lane_width) + 1, 1), 4)

            # Color coding
            color = (0, 255, 0)
            if cls_name in ["Ambulance", "Fire Truck"]:
                color = (0, 0, 255)
            elif cls_name in ["Person", "Pedestrian"]:
                color = (0, 165, 255)
            elif cls_name == "Police Vehicle":
                color = (255, 165, 0)

            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

            import datetime
            timestamp_str = datetime.datetime.now().strftime('%H:%M:%S')
            label = f"ID:{track_id} {cls_name} ({conf:.2f}) Lane:{lane_id} {timestamp_str}"
            # Background for label
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(annotated, (x1, max(y1 - th - 8, 0)), (x1 + tw + 4, max(y1 - 2, 0)), color, -1)
            cv2.putText(annotated, label, (x1 + 2, max(y1 - 4, 0)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)

            # ── Determine if this is a valid toll vehicle ───────────────
            _is_toll = is_valid_toll_vehicle(cls_name)
            if _is_toll:
                cls_name = canonical_name(cls_name)

            # Update session stats (counts ALL detected objects for debug view)
            with self._lock:
                self.stats["objects_detected"] += 1
                self.stats["total_confidence"] += conf
                self.stats["conf_count"] += 1
                sc = self.stats["class_counts"]
                if cls_name in sc:
                    sc[cls_name] += 1

            summary[cls_name] = summary.get(cls_name, 0) + 1

            # DB record — ONLY valid toll vehicles
            if _is_toll:
                is_emergency = cls_name in ["Ambulance", "Fire Truck", "Police Vehicle"]
                batch_records.append({
                    "vehicle_type": cls_name,
                    "confidence_score": float(conf),
                    "lane_id": lane_id,
                    "speed": 0.0,
                    "is_entry": True,
                    "emergency_flag": is_emergency,
                    "person_detection": False  # never True — persons are filtered out
                })
                
                # Store position for Heatmap engine — ONLY valid vehicles
                threading.Thread(target=self._insert_record, args=("vehicle_positions", {
                    "track_id": int(track_id),
                    "x": cX,
                    "y": cY,
                    "lane": lane_id,
                    "speed": 0
                }), daemon=True).start()

            tracked_objects.append((track_id, (cX, cY), cls_name, 0.0))
            fraud_objs.append({
                "track_id": track_id,
                "centroid": (cX, cY),
                "cls_name": cls_name,
                "speed": 0.0,
                "conf": float(conf),
                "lane": lane_id
            })

            # Store Phase 1 vehicles record — ONLY valid toll vehicles
            if _is_toll:
                import uuid
                v_record = {
                    "vehicle_id": f"VEH-{track_id}-{uuid.uuid4().hex[:4].upper()}",
                    "track_id": int(track_id),
                    "vehicle_type": cls_name,
                    "confidence": float(conf),
                    "direction": "Forward",
                    "bounding_box": f"[{x1},{y1},{x2},{y2}]",
                    "source": item.get("name", "Dataset")
                }
                threading.Thread(target=self._insert_record, args=("vehicles", v_record), daemon=True).start()

            # ANPR & Toll transactions — ONLY valid toll vehicles that cross the line
            toll_line_y = int(annotated.shape[0] * 0.70)
            cv2.line(annotated, (0, toll_line_y), (annotated.shape[1], toll_line_y), (0, 255, 255), 2)
            
            if _is_toll and y2 > toll_line_y and track_id not in self.tolled_track_ids:
                self.tolled_track_ids.add(track_id)
                plate_text, plate_conf = anpr_engine.read_plate(frame, bbox)
                if not plate_text:
                    plate_text = "Plate Not Visible"
                hsrp_status = plate_text != "Plate Not Visible"
                
                if hsrp_status:
                    threading.Thread(target=self._insert_record, args=("plates", {
                        "plate_number": plate_text,
                        "confidence": plate_conf,
                        "lane_id": lane_id,
                        "vehicle_type": cls_name,
                        "image_path": item.get("name", "")
                    }), daemon=True).start()
                    
                    # Update label with plate
                    new_label = f"ID:{track_id} {cls_name} [{plate_text}] ({conf:.2f}) Lane:{lane_id} {timestamp_str}"
                    (tw2, th2), _ = cv2.getTextSize(new_label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    cv2.rectangle(annotated, (x1, max(y1 - th2 - 8, 0)), (x1 + tw2 + 4, max(y1 - 2, 0)), color, -1)
                    cv2.putText(annotated, new_label, (x1 + 2, max(y1 - 4, 0)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
                                
                amount = get_toll_amount(cls_name)
                import uuid
                txn = {
                    "transaction_id": f"TXN-{uuid.uuid4().hex[:10].upper()}",
                    "lane_id": lane_id,
                    "vehicle_type": cls_name,
                    "toll_amount": amount,
                    "status": "Success",
                    "plate_number": plate_text,
                    "hsrp_status": hsrp_status,
                    "track_id": int(track_id),
                    "confidence": float(conf),
                    "speed": 0.0,
                    "bounding_box": f"[{x1},{y1},{x2},{y2}]",
                    "image_path": item.get("name", "Dataset")
                }
                threading.Thread(target=self._insert_record, args=("transactions", txn), daemon=True).start()
                cv2.line(annotated, (0, toll_line_y), (annotated.shape[1], toll_line_y), (255, 255, 255), 4)

        detected_b64 = _encode_image_b64(annotated)

        # Fraud detection
        if fraud_objs:
            alerts = fraud_detector.scan_for_fraud(fraud_objs, current_time)
            for alert in alerts:
                threading.Thread(target=self._insert_record, args=("anomalies", {
                    "anomaly_type": alert.get("type", "Fraud Detection"),
                    "description": alert.get("message", ""),
                    "severity": alert.get("severity", "High")
                }), daemon=True).start()

        # Incident detection
        incidents = self.incident_detector.detect_incidents(tracked_objects, current_time)
        for inc in incidents:
            threading.Thread(target=self._insert_record, args=("anomalies", {
                "anomaly_type": inc.get("type", "Incident"),
                "description": inc.get("message", ""),
                "severity": inc.get("severity", "High")
            }), daemon=True).start()

        # Batch vehicle detection insert
        if batch_records:
            threading.Thread(target=self._batch_insert, args=(batch_records,), daemon=True).start()

        # Update processed count
        with self._lock:
            self.stats["images_processed"] = max(self.stats["images_processed"], index + 1)
            self.stats["total_inference_ms"] += inference_ms

        return {
            "index":         index,
            "name":          item["name"],
            "original_b64":  original_b64,
            "detected_b64":  detected_b64,
            "detections":    [
                {
                    "bbox":       list(bbox),
                    "class_name": cls_name,
                    "confidence": round(float(conf), 4),
                    "track_id":   track_id
                }
                for bbox, cls_name, conf, track_id, direction in detections
            ],
            "summary":       summary,
            "inference_ms":  inference_ms,
            "total_objects": len(detections),
        }

    # ─── Playback Controls ────────────────────────────────────────────────────
    def play(self, speed: float = 1.0) -> Dict[str, Any]:
        with self._lock:
            if not self.images:
                return {"error": "No images loaded"}
            self.playback_speed = max(0.25, min(speed, 8.0))
            if self.is_playing:
                return {"status": "already playing"}
            self.is_playing = True
            self._stop_event.clear()

        self._play_thread = threading.Thread(target=self._play_loop, daemon=True)
        self._play_thread.start()
        return {"status": "playing", "speed": self.playback_speed}

    def pause(self) -> Dict[str, Any]:
        with self._lock:
            self.is_playing = False
        return {"status": "paused", "index": self.current_index}

    def stop(self) -> Dict[str, Any]:
        with self._lock:
            self._stop_playback()
            self.current_index = 0
        return {"status": "stopped"}

    def next_image(self) -> Dict[str, Any]:
        with self._lock:
            if not self.images:
                return {"error": "No images loaded"}
            self.current_index = min(self.current_index + 1, len(self.images) - 1)
            idx = self.current_index
        return self.process_image(idx)

    def prev_image(self) -> Dict[str, Any]:
        with self._lock:
            if not self.images:
                return {"error": "No images loaded"}
            self.current_index = max(self.current_index - 1, 0)
            idx = self.current_index
        return self.process_image(idx)

    def goto(self, index: int) -> Dict[str, Any]:
        with self._lock:
            if not self.images:
                return {"error": "No images loaded"}
            self.current_index = max(0, min(index, len(self.images) - 1))
            idx = self.current_index
        return self.process_image(idx)

    def set_speed(self, speed: float) -> Dict[str, Any]:
        with self._lock:
            self.playback_speed = max(0.25, min(speed, 8.0))
        return {"status": "ok", "speed": self.playback_speed}

    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_images":   len(self.images),
                "current_index":  self.current_index,
                "is_playing":     self.is_playing,
                "playback_speed": self.playback_speed,
                "stats": {
                    **self.stats,
                    "avg_inference_ms": self.avg_inference_ms,
                    "avg_confidence":   self.avg_confidence,
                }
            }

    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                **self.stats,
                "avg_inference_ms": self.avg_inference_ms,
                "avg_confidence":   self.avg_confidence,
            }

    def clear(self) -> Dict[str, Any]:
        with self._lock:
            self._stop_playback()
            self.images = []
            self.current_index = 0
            self.stats = self._empty_stats()
        return {"status": "cleared"}

    # ─── Internal ─────────────────────────────────────────────────────────────
    def _play_loop(self):
        while True:
            with self._lock:
                if not self.is_playing or self._stop_event.is_set():
                    break
                idx = self.current_index
                total = len(self.images)
                speed = self.playback_speed

            if idx >= total:
                with self._lock:
                    self.is_playing = False
                break

            # Process current image (blocking, but fast)
            self.process_image(idx)

            with self._lock:
                self.current_index += 1
                if self.current_index >= total:
                    self.is_playing = False
                    break

            # Delay based on playback speed (base = 1 image/sec at 1x)
            delay = 1.0 / speed
            self._stop_event.wait(timeout=delay)

    def _stop_playback(self):
        """Must be called with self._lock held."""
        self.is_playing = False
        self._stop_event.set()

    def _batch_insert(self, records: List[Dict]):
        try:
            for rec in records:
                db_service.insert_record("vehicle_detection", rec)
        except Exception as e:
            logger.error(f"Demo batch insert failed: {e}")

    def _insert_record(self, table: str, record: Dict):
        try:
            db_service.insert_record(table, record)
        except Exception as e:
            logger.error(f"Demo insert ({table}) failed: {e}")


dataset_demo_service = DatasetDemoService()
