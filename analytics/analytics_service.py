from typing import Dict, Any
from datetime import datetime, timedelta
from database.database_service import db_service
from utils.logger import setup_logger
from utils.vehicle_filter import VALID_TOLL_CLASSES

logger = setup_logger("analytics_service")

TOLL_RATES = {
    "motorcycle": 0, "auto rickshaw": 0, "auto": 0,
    "car": 80, "suv": 120, "jeep": 120,
    "van": 150, "pickup": 180,
    "bus": 250, "truck": 350
}

# SQL filter: exclude non-vehicle objects from all analytics queries
# Covers canonical names used after vehicle_filter.canonical_name()
_VALID_SQL = "('Car','Bus','Truck','Motorcycle','SUV','Van','Pickup','Auto Rickshaw','Auto','Tempo','Tractor')"

class AnalyticsService:
    def __init__(self):
        pass

    def _get_today_start(self):
        return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    def get_live_traffic(self) -> Dict[str, Any]:
        """API Endpoint: /traffic/live"""
        now = datetime.now()
        min_ago  = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)
        today_start = self._get_today_start()
        ts_today = today_start.strftime('%Y-%m-%d %H:%M:%S')
        ts_min   = min_ago.strftime('%Y-%m-%d %H:%M:%S')
        ts_hour  = hour_ago.strftime('%Y-%m-%d %H:%M:%S')

        # Total today — valid toll vehicles only that crossed the toll line (transactions)
        res = db_service.fetch_all(f"""
            SELECT vehicle_type FROM transactions
            WHERE timestamp >= '{ts_today}' AND vehicle_type IN {_VALID_SQL}
        """)
        total_vehicles = len(res)

        breakdown = {"Car": 0, "Bus": 0, "Truck": 0, "Motorcycle": 0}
        heavy = 0
        for row in res:
            cls = (row['vehicle_type'] or "Car").title()
            if "Bus" in cls:
                breakdown["Bus"] += 1; heavy += 1
            elif "Truck" in cls or "Trailer" in cls or "Tractor" in cls or "Tempo" in cls:
                breakdown["Truck"] += 1; heavy += 1
            elif "Motorcycle" in cls or "Bike" in cls: 
                breakdown["Motorcycle"] += 1
            else: 
                # SUV, Van, Pickup, Auto Rickshaw, Car map to Car
                breakdown["Car"] += 1

        # VPM — valid toll vehicles only that crossed the line
        vpm_res = db_service.fetch_all(f"""
            SELECT count(*) as count FROM transactions 
            WHERE timestamp >= '{ts_min}' AND vehicle_type IN {_VALID_SQL}
        """)
        vpm = vpm_res[0]['count'] if vpm_res else 0

        # VPH — valid toll vehicles only that crossed the line
        vph_res = db_service.fetch_all(f"""
            SELECT count(*) as count FROM transactions 
            WHERE timestamp >= '{ts_hour}' AND vehicle_type IN {_VALID_SQL}
        """)
        vph = vph_res[0]['count'] if vph_res else 0

        # Average speed
        spd_res = db_service.fetch_all(
            f"SELECT avg(speed) as avg_spd FROM vehicle_positions WHERE timestamp >= '{ts_hour}' AND speed > 0"
        )
        avg_speed = round(float(spd_res[0]['avg_spd'] or 0), 1) if spd_res and spd_res[0]['avg_spd'] else 0.0

        # Peak lane (most vehicles in last hour)
        lane_res = db_service.fetch_all(
            f"SELECT lane, count(*) as c FROM vehicle_positions WHERE timestamp >= '{ts_hour}' GROUP BY lane ORDER BY c DESC LIMIT 1"
        )
        peak_lane = f"Lane {lane_res[0]['lane']}" if lane_res else "Lane 1"

        dist_chart = [{"name": k, "value": v} for k, v in breakdown.items() if v > 0]

        return {
            "vpm": vpm,
            "vph": vph,
            "total_vehicles": total_vehicles,
            "breakdown": breakdown,
            "heavy_vehicles": heavy,
            "distribution_chart": dist_chart,
            "peak_lane": peak_lane,
            "average_speed": avg_speed
        }

    def get_live_revenue(self) -> Dict[str, Any]:
        """API Endpoint: /revenue/live"""
        today_start = self._get_today_start()
        ts_today = today_start.strftime('%Y-%m-%d %H:%M:%S')
        res = db_service.fetch_all(
            f"SELECT toll_amount, vehicle_type, timestamp FROM transactions WHERE timestamp >= '{ts_today}' ORDER BY timestamp DESC"
        )

        total = sum(float(r['toll_amount'] or 0) for r in res)
        recent = [dict(r) for r in res[:5]] if res else []

        # Hourly breakdown
        hourly: Dict[str, float] = {}
        for r in res:
            try:
                ts_str = r['timestamp']
                if '.' in ts_str:
                    ts_str = ts_str.split('.')[0]
                ts = datetime.strptime(ts_str, '%Y-%m-%d %H:%M:%S')
                hr = ts.strftime('%H:00')
                hourly[hr] = hourly.get(hr, 0) + float(r['toll_amount'] or 0)
            except Exception:
                continue

        chart_data = [{"time": k, "revenue": round(v, 2)} for k, v in sorted(hourly.items())][-12:]

        # Vehicle type revenue breakdown
        type_rev: Dict[str, float] = {}
        for r in res:
            vt = (r['vehicle_type'] or "Unknown").title()
            type_rev[vt] = type_rev.get(vt, 0) + float(r['toll_amount'] or 0)
        type_chart = [{"name": k, "value": round(v, 2)} for k, v in sorted(type_rev.items(), key=lambda x: -x[1])]

        return {
            "total_revenue": round(total, 2),
            "hourly_revenue": chart_data,
            "by_vehicle_type": type_chart,
            "recent_transactions": recent
        }

    def get_live_congestion(self) -> Dict[str, Any]:
        """API Endpoint: /congestion/live - returns rich per-lane data"""
        now = datetime.now()
        two_min_ago = now - timedelta(minutes=2)
        ts_2m = two_min_ago.strftime('%Y-%m-%d %H:%M:%S')

        # VPM from both tables
        vpm_res = db_service.fetch_all(f"""
            SELECT (
                (SELECT count(*) FROM vehicles          WHERE timestamp >= '{ts_2m}') +
                (SELECT count(*) FROM vehicle_detection WHERE timestamp >= '{ts_2m}')
            ) / 2.0 as vpm
        """)
        vpm = float(vpm_res[0]['vpm'] or 0) if vpm_res else 0.0

        # Average speed from vehicle_positions
        spd_res = db_service.fetch_all(
            f"SELECT avg(speed) as avg_spd FROM vehicle_positions WHERE timestamp >= '{ts_2m}' AND speed > 0"
        )
        avg_speed = float(spd_res[0]['avg_spd'] or 40.0) if (spd_res and spd_res[0]['avg_spd']) else 40.0

        # Per-lane counts and speeds
        lane_data_res = db_service.fetch_all(
            f"SELECT lane, count(*) as c, avg(speed) as avg_spd FROM vehicle_positions WHERE timestamp >= '{ts_2m}' GROUP BY lane"
        )
        lane_counts: Dict[int, Dict] = {i: {"count": 0, "avg_spd": 40.0} for i in range(1, 5)}
        for r in lane_data_res:
            ln = int(r['lane'] or 1)
            if 1 <= ln <= 4:
                lane_counts[ln]["count"] = int(r['c'])
                lane_counts[ln]["avg_spd"] = float(r['avg_spd'] or 40.0)

        def _lane_status(density: float) -> str:
            if density > 85: return "Critical"
            if density > 60: return "High"
            if density > 30: return "Medium"
            return "Low"

        def _lane_recommendation(lane_id: int, status: str, count: int) -> str:
            if status == "Critical":
                return f"Open additional booth in Lane {lane_id} immediately."
            if status == "High":
                return f"Lane {lane_id} is congested. Consider redirecting vehicles."
            if status == "Medium":
                return f"Lane {lane_id} has moderate load. Monitor closely."
            return f"Lane {lane_id} flowing normally."

        lanes = []
        max_count = max((lane_counts[i]["count"] for i in range(1, 5)), default=1) or 1
        for i in range(1, 5):
            count = lane_counts[i]["count"]
            lane_avg_speed = lane_counts[i]["avg_spd"]

            # Congestion percentage: blend of vehicle density and speed deficit
            density_score = (count / max(max_count, 10)) * 60
            speed_deficit  = max(0.0, (60.0 - min(lane_avg_speed, 60.0)) / 60.0) * 40
            congestion_pct = min(100, int(density_score + speed_deficit))

            status = _lane_status(congestion_pct)
            color_map = {"Low": "Green", "Medium": "Yellow", "High": "Orange", "Critical": "Red"}

            # Queue length = vehicles moving slower than 5 km/h
            queue_res = db_service.fetch_all(
                f"SELECT count(*) as c FROM vehicle_positions WHERE lane = {i} AND speed < 5 AND timestamp >= '{ts_2m}'"
            )
            queue_length = int(queue_res[0]['c']) if queue_res else 0

            lanes.append({
                "id": f"Lane {i}",
                "count": count,
                "queue_length": queue_length,
                "congestion_pct": congestion_pct,
                "density": congestion_pct,  # alias for dashboard bar
                "color": color_map[status],
                "status": status,
                "avg_speed": round(lane_avg_speed, 1),
                "recommendation": _lane_recommendation(i, status, count)
            })

        # Overall congestion score
        score = min(100, int((vpm / 20.0) * 50 + ((60.0 - min(avg_speed, 60.0)) / 60.0) * 50))
        if score > 85:   level = "CRITICAL"
        elif score > 60: level = "HIGH"
        elif score > 30: level = "MEDIUM"
        else:            level = "LOW"

        # Heatmap image
        try:
            from analytics.heatmap_service import heatmap_service
            heatmap_image = heatmap_service.generate_heatmap()
        except Exception:
            heatmap_image = ""

        return {
            "level": level,
            "score": score,
            "queue_length": int(vpm),
            "avg_speed": round(avg_speed, 1),
            "heatmap": lanes,   # used by Dashboard lane density bars
            "lanes": lanes,     # used by CongestionMonitoring.tsx detailed cards
            "heatmap_image": heatmap_image
        }

    def get_live_fraud(self) -> Dict[str, Any]:
        """API Endpoint: /fraud/live"""
        anomalies = db_service.fetch_all(
            "SELECT * FROM anomalies ORDER BY timestamp DESC LIMIT 20"
        )
        total = len(anomalies)
        high = sum(1 for a in anomalies if (a.get('severity') or '').upper() in ['HIGH', 'CRITICAL'])
        return {
            "total_incidents": total,
            "high_severity": high,
            "incidents": [dict(a) for a in anomalies[:10]]
        }

    def get_traffic_history(self) -> Dict[str, Any]:
        """API Endpoint: /traffic/history"""
        today_start = self._get_today_start()
        ts_today = today_start.strftime('%Y-%m-%d %H:%M:%S')
        res = db_service.fetch_all(f"""
            SELECT timestamp, vehicle_type FROM transactions
            WHERE timestamp >= '{ts_today}' AND vehicle_type IN {_VALID_SQL}
        """)

        hourly: Dict[str, int] = {}
        for r in res:
            try:
                ts_str = r['timestamp']
                if '.' in ts_str:
                    ts_str = ts_str.split('.')[0]
                ts = datetime.strptime(ts_str, '%Y-%m-%d %H:%M:%S')
                hr = ts.strftime('%H:00')
                hourly[hr] = hourly.get(hr, 0) + 1
            except Exception:
                pass

        chart_data = [{"time": k, "vehicles": v} for k, v in sorted(hourly.items())]
        if not chart_data:
            chart_data = [{"time": f"{i:02d}:00", "vehicles": 0} for i in range(0, 24, 4)]

        return {
            "hourly_trend": chart_data,
            "total_today": len(res)
        }

    def _calculate_live_metrics(self):
        """Called after each detection to trigger immediate analytics refresh (no-op, DB-driven)."""
        pass

analytics_service = AnalyticsService()
