import torch
import psutil
from fastapi import APIRouter, Depends, Request
from camera.camera_service import camera_service
from camera.dataset_demo_service import dataset_demo_service
from analytics.analytics_service import analytics_service
from prediction.prediction_service import prediction_service
from recommendation.recommendation_service import recommendation_service
from reports.report_service import report_service
from traffic_control.engine import traffic_control_engine
from backend.auth import get_current_user
from ml.model_manager import model_manager

router = APIRouter()
# We will not add Depends(get_current_user) to the router globally because we want login to be open, 
# but for production each endpoint should have it. For now, we apply it where necessary.

# Camera Endpoints
@router.post("/camera/start", dependencies=[Depends(get_current_user)])
@router.post("/start-camera", dependencies=[Depends(get_current_user)])
async def start_camera(request: Request):
    return camera_service.start()

@router.post("/camera/stop", dependencies=[Depends(get_current_user)])
@router.post("/stop-camera", dependencies=[Depends(get_current_user)])
async def stop_camera(request: Request):
    return camera_service.stop()

@router.get("/camera/status")
async def get_camera_status(request: Request):
    return camera_service.status()

@router.get("/camera/sources")
async def get_camera_sources(request: Request):
    return {"sources": camera_service.get_available_sources()}

from pydantic import BaseModel
class SwitchSourceRequest(BaseModel):
    source_id: str | int

@router.post("/camera/switch")
async def switch_camera(req: SwitchSourceRequest, request: Request):
    return camera_service.switch_source(req.source_id)

from fastapi.responses import StreamingResponse

@router.get("/camera/stream")
async def video_feed():
    return StreamingResponse(camera_service.generate_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

@router.get("/camera/diagnostics")
async def camera_diagnostics(request: Request):
    return {
        "camera_open": camera_service.running,
        "frames_received": camera_service.frames_received,
        "frames_sent": camera_service.frames_sent,
        "fps": camera_service.stream.get_fps() if camera_service.stream else 0,
        "resolution": camera_service.stream.get_resolution() if camera_service.stream else "Unknown",
        "backend_status": camera_service.backend_status,
        "frontend_status": "Connected" if camera_service.frames_sent > 0 else "Waiting",
        "stream_endpoint_status": camera_service.stream_status,
        "inference_time_ms": round(camera_service.inference_time_ms, 2),
        "inference_fps": round(camera_service.inference_fps, 2),
        "dropped_frames": camera_service.dropped_frames,
        "hardware_mode": camera_service.hardware_mode
    }

# Traffic Control Engine Endpoint
@router.get("/traffic_control/live")
def get_live_traffic_control(request: Request):
    return traffic_control_engine.get_live_control_data()

# ─── API Detections Endpoint (Frontend TFJS) ──────────────────────────────────
class DetectionPayload(BaseModel):
    vehicle_type: str
    confidence: float
    speed: float
    lane: str
    direction: str

@router.post("/api/detections")
async def register_detection(payload: DetectionPayload, request: Request):
    from database.database_service import db_service
    import time
    
    # Calculate Toll Amount based on user rates
    rates = {
        'motorcycle': 0,
        'auto rickshaw': 0,
        'car': 80,
        'suv': 120,
        'jeep': 120,
        'van': 150,
        'pickup': 180,
        'bus': 250,
        'truck': 350
    }
    
    # TFJS models might return 'car', 'truck', etc. Map them properly.
    v_type = payload.vehicle_type.lower()
    toll_amount = rates.get(v_type, 150) # Default to 150 if unknown

    # Map lane string to ID
    lane_id = 1
    if "2" in payload.lane: lane_id = 2
    elif "3" in payload.lane: lane_id = 3
    elif "4" in payload.lane: lane_id = 4
    
    # Store Detection in DB
    db_service.insert_record("vehicle_detection", {
        "vehicle_type": v_type,
        "confidence_score": payload.confidence,
        "lane_id": lane_id,
        "speed": payload.speed,
        "is_entry": True
    })

    # Store Revenue in Transactions DB
    transaction_id = f"TRX-{int(time.time()*1000)}"
    db_service.insert_record("transactions", {
        "transaction_id": transaction_id,
        "lane_id": lane_id,
        "vehicle_type": v_type,
        "toll_amount": toll_amount,
        "is_exempt": False,
        "status": "Success"
    })
    
    # Notify Analytics engine to refresh stats immediately
    analytics_service._calculate_live_metrics()

    return {"status": "success", "transaction_id": transaction_id, "amount": toll_amount}


# Traffic Endpoints
@router.get("/traffic/live")
def get_live_traffic(request: Request):
    return analytics_service.get_live_traffic()

@router.get("/traffic/history")
def get_traffic_history(request: Request):
    return analytics_service.get_traffic_history()

@router.get("/revenue/live")
def get_live_revenue(request: Request):
    return analytics_service.get_live_revenue()
    
@router.get("/fraud/live")
def get_live_fraud(request: Request):
    return analytics_service.get_live_fraud()
    
@router.get("/congestion/live")
def get_live_congestion(request: Request):
    return analytics_service.get_live_congestion()

@router.get("/heatmap/live")
def get_live_heatmap(request: Request):
    from analytics.heatmap_service import heatmap_service
    return {"heatmap_image": heatmap_service.generate_heatmap()}

@router.get("/vehicles/live")
def get_live_vehicles(request: Request):
    return {"tracker_state": [v for v in camera_service.tracker_state.values()]}

@router.get("/dashboard/live")
def get_dashboard_live(request: Request):
    alerts = db_service.fetch_all("SELECT * FROM anomalies ORDER BY timestamp DESC LIMIT 5")
    return {
        "traffic": analytics_service.get_live_traffic(),
        "revenue": analytics_service.get_live_revenue(),
        "congestion": analytics_service.get_live_congestion(),
        "predictions": {
            "traffic": prediction_service.predict_traffic(),
            "revenue": prediction_service.predict_revenue(),
            "congestion": prediction_service.predict_congestion()
        },
        "recommendations": recommendation_service.get_recommendations(),
        "alerts": alerts
    }

# Prediction Endpoints
@router.get("/predict/traffic")
def predict_traffic(request: Request):
    return prediction_service.predict_traffic()

@router.get("/predict/revenue")
def predict_revenue(request: Request):
    return prediction_service.predict_revenue()

@router.get("/predict/congestion")
def predict_congestion(request: Request):
    return prediction_service.predict_congestion()

@router.get("/predict/fraud")
def predict_fraud(request: Request):
    return prediction_service.predict_fraud()

# Recommendation Endpoint
@router.get("/recommendations")
def get_recommendations(request: Request):
    return recommendation_service.get_recommendations()

# Report Endpoints
import io
import csv
from fastapi.responses import StreamingResponse

@router.get("/reports/export/{report_type}")
def export_report(report_type: str, request: Request):
    """Dynamically generate CSV reports from SQLite"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    VALID_TYPES = "('Car','Bus','Truck','Motorcycle','SUV','Van','Pickup','Auto Rickshaw','Auto','Tempo','Tractor')"
    
    if report_type == "traffic" or report_type == "vehicle_history":
        data = db_service.fetch_all(f"SELECT id, vehicle_type, confidence, timestamp, direction, source FROM vehicles WHERE vehicle_type IN {VALID_TYPES} ORDER BY timestamp DESC LIMIT 500")
        if data:
            writer.writerow(data[0].keys())
            for row in data: writer.writerow(row.values())
            
    elif report_type == "revenue":
        data = db_service.fetch_all(f"SELECT transaction_id, timestamp, lane_id, vehicle_type, toll_amount, plate_number, hsrp_status, status FROM transactions WHERE vehicle_type IN {VALID_TYPES} ORDER BY timestamp DESC LIMIT 500")
        if data:
            writer.writerow(data[0].keys())
            for row in data: writer.writerow(row.values())
            
    elif report_type == "prediction":
        traffic_pred = prediction_service.predict_traffic()
        rev_pred = prediction_service.predict_revenue()
        writer.writerow(["Type", "Next 15m", "Next 1h", "Tomorrow"])
        writer.writerow(["Traffic Count", traffic_pred.get("next_15m"), traffic_pred.get("next_1h"), traffic_pred.get("next_1d")])
        writer.writerow(["Revenue", "N/A", rev_pred.get("next_1h"), rev_pred.get("tomorrow")])
        
    elif report_type == "congestion":
        cong_pred = prediction_service.predict_congestion()
        writer.writerow(["Timeframe", "Expected Congestion Level"])
        writer.writerow(["Next 15 mins", cong_pred.get("next_15m")])
        writer.writerow(["Next 1 hour", cong_pred.get("next_1h")])
        writer.writerow(["Tomorrow", cong_pred.get("tomorrow")])

    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={report_type}_report.csv"})

@router.get("/reports/daily", dependencies=[Depends(get_current_user)])
async def get_daily_reports(request: Request):
    return report_service.get_report_status("daily")

@router.get("/reports/weekly", dependencies=[Depends(get_current_user)])
async def get_weekly_reports(request: Request):
    return report_service.get_report_status("weekly")

@router.get("/reports/monthly", dependencies=[Depends(get_current_user)])
async def get_monthly_reports(request: Request):
    return report_service.get_report_status("monthly")

# System Endpoint
@router.get("/system/status")
async def system_status(request: Request):
    return {
        "status": "Healthy",
        "camera": camera_service.status(),
        "database": "Connected"
    }

@router.get("/system/health")
async def system_health(request: Request):
    gpu_available = torch.cuda.is_available()
    gpu_name = torch.cuda.get_device_name(0) if gpu_available else "N/A"
    gpu_usage = f"{gpu_name} (Active)" if gpu_available else "CPU Mode"

    # Check ML models loaded in model_manager
    xgb_ok  = "xgb_predictor" in model_manager.models
    rf_ok   = "rf_classifier"  in model_manager.models
    iso_ok  = "iso_forest"     in model_manager.models

    return {
        "cpu_usage":           psutil.cpu_percent(interval=0.1),
        "ram_usage":           psutil.virtual_memory().percent,
        "disk_usage":          psutil.disk_usage('/').percent,
        "camera_status":       camera_service.status(),
        "database_status":     "Connected (SQLite WAL)",
        "yolo_status":         "Active" if camera_service.running else "Inactive",
        "xgboost_status":      "Active" if xgb_ok  else "Not Loaded",
        "random_forest_status":"Active" if rf_ok   else "Not Loaded",
        "isolation_forest_status": "Active" if iso_ok else "Not Loaded",
        "ann_status":          "Not Used (TensorFlow removed)",
        "gpu_status":          gpu_usage,
        "inference_fps":       round(camera_service.inference_fps, 2),
        "inference_latency_ms": round(camera_service.inference_time_ms, 2),
    }

# ─── Dataset Demo Endpoints ──────────────────────────────────────────────────
from fastapi import UploadFile, File
from typing import List as TList

@router.post("/demo/upload")
@router.post("/upload/image")
@router.post("/upload/video")
@router.post("/upload/folder")
async def demo_upload(files: TList[UploadFile] = File(...)):
    """Upload one or more images/videos and load them into the demo session."""
    import tempfile
    import os
    image_list = []
    for f in files:
        ext = f.filename.split('.')[-1].lower()
        if ext in ['mp4', 'avi', 'mov', 'mkv']:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
            content = await f.read()
            tmp.write(content)
            tmp.close()
            image_list.append({"name": f.filename, "video_path": tmp.name, "type": "video"})
        else:
            data = await f.read()
            image_list.append({"name": f.filename, "data": data, "type": "image"})
    return dataset_demo_service.load_images(image_list)

@router.get("/demo/status")
def demo_status():
    return dataset_demo_service.get_status()

@router.get("/demo/stats")
def demo_stats():
    return dataset_demo_service.get_stats()

@router.get("/demo/process/{index}")
def demo_process(index: int):
    """Process (run YOLO on) a specific image by index and return b64 results."""
    return dataset_demo_service.process_image(index)

@router.post("/demo/play")
def demo_play(speed: float = 1.0):
    return dataset_demo_service.play(speed)

@router.post("/demo/pause")
def demo_pause():
    return dataset_demo_service.pause()

@router.post("/demo/stop")
def demo_stop():
    return dataset_demo_service.stop()

@router.post("/demo/next")
def demo_next():
    return dataset_demo_service.next_image()

@router.post("/demo/prev")
def demo_prev():
    return dataset_demo_service.prev_image()

@router.post("/demo/goto/{index}")
def demo_goto(index: int):
    return dataset_demo_service.goto(index)

@router.post("/demo/speed")
def demo_set_speed(speed: float = 1.0):
    return dataset_demo_service.set_speed(speed)

@router.post("/demo/clear")
def demo_clear():
    return dataset_demo_service.clear()

# ─── Admin Endpoints ──────────────────────────────────────────────────────────

from database.database_service import db_service

@router.get("/admin/fastag", dependencies=[Depends(get_current_user)])
def admin_get_fastags():
    return db_service.fetch_all("SELECT * FROM fastag ORDER BY id DESC LIMIT 100")

@router.get("/admin/plates", dependencies=[Depends(get_current_user)])
def admin_get_plates():
    return db_service.fetch_all("SELECT * FROM plates ORDER BY id DESC LIMIT 100")
    
@router.get("/admin/transactions", dependencies=[Depends(get_current_user)])
def admin_get_transactions():
    return db_service.fetch_all("SELECT * FROM transactions ORDER BY id DESC LIMIT 100")
