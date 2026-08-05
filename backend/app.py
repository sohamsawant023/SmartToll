import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from backend.routes import router
from backend.auth import router as auth_router
from backend.websocket_manager import websocket_manager
from analytics.analytics_service import analytics_service
from prediction.prediction_service import prediction_service
from recommendation.recommendation_service import recommendation_service
from reports.report_service import report_service
from camera.camera_service import camera_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fastapi_app")

limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing SmartToll AI Backend Service...")
    
    # Reset session database tables on startup to start fresh with 0 values
    from database.database_service import db_service
    session_tables = [
        "vehicle_detection", "transactions", "plates", 
        "anomalies", "congestion", "recommendations", 
        "incidents", "traffic_statistics", "revenue_statistics"
    ]
    for table in session_tables:
        try:
            db_service.execute_query(f"DELETE FROM {table}")
            logger.info(f"Cleared session table: {table}")
        except Exception as e:
            logger.error(f"Failed to clear session table {table}: {e}")
            
    camera_service.start()
    yield
    logger.info("Shutting down SmartToll AI Backend Service...")
    camera_service.stop()

app = FastAPI(
    title="SmartToll AI API",
    description="Intelligent Toll Analytics & Prediction Platform Backend",
    version="1.0.0",
    lifespan=lifespan
)

@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            # We don't expect client messages, just keep connection open
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        websocket_manager.disconnect(websocket)

# Error Handling Middleware
@app.middleware("http")
async def catch_exceptions_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception as e:
        logger.error(f"Unhandled error: {e}")
        raise e

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://0.0.0.0:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app.include_router(auth_router)
app.include_router(router)

frontend_dist = os.path.join(os.path.dirname(__file__), "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)

