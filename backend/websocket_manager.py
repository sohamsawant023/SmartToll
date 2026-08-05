import asyncio
import json
import psutil
from typing import List
from fastapi import WebSocket, WebSocketDisconnect
from utils.logger import setup_logger
from camera.camera_service import camera_service
from analytics.analytics_service import analytics_service

logger = setup_logger("websocket_manager")

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self._task = None

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Active clients: {len(self.active_connections)}")
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._broadcast_loop())

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Client disconnected. Active clients: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        dead = []
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"WebSocket send error: {e}")
                dead.append(connection)
        for conn in dead:
            self.disconnect(conn)

    async def _broadcast_loop(self):
        """Polls analytics every 2s and broadcasts enriched payload to all clients."""
        while self.active_connections:
            try:
                from database.database_service import db_service
                from prediction.prediction_service import prediction_service
                from recommendation.recommendation_service import recommendation_service
                from analytics.heatmap_service import heatmap_service

                # ── Core Analytics ─────────────────────────────────────────
                live_traffic    = analytics_service.get_live_traffic()
                live_revenue    = analytics_service.get_live_revenue()
                congestion_data = analytics_service.get_live_congestion()
                camera_status   = camera_service.status()

                # ── Recent Transactions ────────────────────────────────────
                recent_txn = db_service.fetch_all(
                    "SELECT plate_number, vehicle_type, toll_amount, status, timestamp "
                    "FROM transactions ORDER BY id DESC LIMIT 5"
                )

                # ── Alerts ─────────────────────────────────────────────────
                alerts = db_service.fetch_all(
                    "SELECT * FROM anomalies ORDER BY timestamp DESC LIMIT 5"
                )

                VALID_VEHICLE_SQL = "('Car','Bus','Truck','Motorcycle','SUV','Van','Pickup','Auto Rickshaw','Auto','Tempo','Tractor')"

                # ── Latest Detections (valid vehicles only) ──────────────
                latest_detections = db_service.fetch_all(f"""
                    SELECT id, timestamp, track_id, vehicle_type, plate_number,
                           hsrp_status, speed, lane_id, toll_amount, confidence
                    FROM transactions
                    WHERE vehicle_type IN {VALID_VEHICLE_SQL}
                    AND (plate_number IS NULL OR plate_number != 'Person')
                    ORDER BY id DESC LIMIT 10
                """)
                if not latest_detections:
                    latest_detections = db_service.fetch_all(f"""
                        SELECT id, timestamp, id as track_id, vehicle_type, '' as plate_number,
                               0 as hsrp_status, speed, lane_id, 0 as toll_amount,
                               confidence_score as confidence
                        FROM vehicle_detection
                        WHERE vehicle_type IN {VALID_VEHICLE_SQL}
                        ORDER BY id DESC LIMIT 10
                    """)

                # ── Predictions & Recommendations ──────────────────────────
                predictions = {
                    "traffic":    prediction_service.predict_traffic(),
                    "revenue":    prediction_service.predict_revenue(),
                    "congestion": prediction_service.predict_congestion()
                }
                recommendations = recommendation_service.get_recommendations()

                # ── System Health ──────────────────────────────────────────
                health = {
                    "cpu_usage":          psutil.cpu_percent(interval=None),
                    "ram_usage":          psutil.virtual_memory().percent,
                    "inference_fps":      round(camera_service.inference_fps, 1),
                    "inference_latency_ms": round(camera_service.inference_time_ms, 1),
                    "camera_status":      camera_status
                }

                payload = {
                    "type":               "LIVE_UPDATE",
                    "traffic":            live_traffic,
                    "revenue":            live_revenue,
                    "congestion":         congestion_data,
                    "camera":             camera_status,
                    "transactions":       [dict(r) for r in recent_txn],
                    "latest_detections":  [dict(r) for r in latest_detections],
                    "predictions":        predictions,
                    "recommendations":    recommendations,
                    "alerts":             [dict(r) for r in alerts],
                    "health":             health
                }

                await self.broadcast(json.dumps(payload, default=str))

            except Exception as e:
                logger.error(f"Broadcast loop error: {e}")

            await asyncio.sleep(2)  # 2-second interval

websocket_manager = ConnectionManager()
