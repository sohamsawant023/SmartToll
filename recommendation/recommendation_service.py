from typing import List, Dict, Any
from datetime import datetime
from database.database_service import db_service
from analytics.analytics_service import analytics_service
from prediction.prediction_service import prediction_service
from utils.logger import setup_logger

logger = setup_logger("recommendation_service")

class RecommendationService:
    def get_recommendations(self) -> List[Dict[str, Any]]:
        """Generate real-time recommendations from live analytics."""
        recs = []
        now_str = datetime.now().isoformat()

        try:
            traffic    = analytics_service.get_live_traffic()
            congestion = analytics_service.get_live_congestion()
            pred       = prediction_service.predict_traffic()
        except Exception as e:
            logger.error(f"Recommendation data fetch failed: {e}")
            return [{"recommendation_text": "System initializing. No data yet.", "category": "System", "timestamp": now_str}]

        level      = congestion.get("level", "LOW")
        queue_len  = congestion.get("queue_length", 0)
        avg_speed  = congestion.get("avg_speed", 40)
        vph        = traffic.get("vph", 0)
        total      = traffic.get("total_vehicles", 0)
        heavy      = traffic.get("heavy_vehicles", 0)
        lanes_data = congestion.get("lanes", [])

        # 1. Severe congestion: open lane
        if level in ("CRITICAL", "HIGH"):
            recs.append({
                "recommendation_text": f"🚨 Severe congestion detected (Level: {level}, Queue: {queue_len} veh). Open Lane 4 immediately.",
                "category": "Critical",
                "priority": 1,
                "timestamp": now_str
            })

        # 2. Identify most congested lane
        if lanes_data:
            worst = max(lanes_data, key=lambda l: l.get("congestion_pct", 0))
            if worst.get("congestion_pct", 0) > 60:
                recs.append({
                    "recommendation_text": f"⚡ {worst['id']} is at {worst['congestion_pct']}% capacity. {worst['recommendation']}",
                    "category": "Operations",
                    "priority": 2,
                    "timestamp": now_str
                })

        # 3. Heavy vehicles
        if total > 0 and heavy > 0 and (heavy / total) > 0.3:
            recs.append({
                "recommendation_text": f"🚛 {heavy} heavy vehicles detected ({int(heavy/total*100)}% of flow). Dedicate Lane 1 for Trucks/Buses.",
                "category": "Traffic",
                "priority": 3,
                "timestamp": now_str
            })

        # 4. Speed warning
        if 0 < avg_speed < 15:
            recs.append({
                "recommendation_text": f"⚠️ Average speed dropped to {avg_speed} km/h. Traffic nearly stopped. Consider emergency diversion.",
                "category": "Critical",
                "priority": 1,
                "timestamp": now_str
            })

        # 5. Surge prediction
        next_1h = pred.get("next_1h", 0)
        if pred.get("status") == "Active" and next_1h > vph * 1.4 and vph > 0:
            recs.append({
                "recommendation_text": f"📈 Traffic surge predicted next hour (~{next_1h} vehicles vs current {vph}/hr). Increase toll booth staffing.",
                "category": "Operations",
                "priority": 3,
                "timestamp": now_str
            })

        # 6. Emergency vehicle
        emergency_res = db_service.fetch_all(
            "SELECT count(*) as c FROM anomalies WHERE description LIKE '%Emergency%' OR description LIKE '%Ambulance%' ORDER BY timestamp DESC LIMIT 1"
        )
        if emergency_res and int(emergency_res[0]['c'] or 0) > 0:
            recs.append({
                "recommendation_text": "🚑 Emergency vehicle detected! Clear Lane 1 immediately and alert personnel.",
                "category": "Critical",
                "priority": 0,
                "timestamp": now_str
            })

        # 7. Idle lanes — close if no traffic
        idle_lanes = [l for l in lanes_data if l.get("count", 0) == 0]
        if len(idle_lanes) > 1 and level == "LOW":
            idle_names = ", ".join(l["id"] for l in idle_lanes[:2])
            recs.append({
                "recommendation_text": f"💡 {idle_names} are idle. Consider closing one booth to reduce operational cost.",
                "category": "Operations",
                "priority": 4,
                "timestamp": now_str
            })

        # Default: all clear
        if not recs:
            recs.append({
                "recommendation_text": "✅ Traffic flowing optimally. All lanes operational. No immediate action required.",
                "category": "System",
                "priority": 5,
                "timestamp": now_str
            })

        # Sort by priority
        recs.sort(key=lambda r: r.get("priority", 99))
        return recs

recommendation_service = RecommendationService()
