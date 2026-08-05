import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts';
import { Car, TrendingUp, Activity, Truck, AlertTriangle, Clock, Zap } from 'lucide-react';
import { WS_URL, API_URL } from '../lib/api';

const PIE_COLORS = ['#3b82f6','#10b981','#f59e0b','#ef4444','#8b5cf6','#06b6d4','#ec4899','#f97316'];

export default function TrafficAnalytics() {
  const [data, setData]   = useState<any>(null);
  const [history, setHistory] = useState<any>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    let ws: WebSocket;
    const connect = () => {
      ws = new WebSocket(`${WS_URL}/ws/live`);
      ws.onopen    = () => setError(false);
      ws.onmessage = (e) => {
        try {
          const p = JSON.parse(e.data);
          if (p.type === 'LIVE_UPDATE') setData(p);
        } catch {}
      };
      ws.onclose = () => { setError(true); setTimeout(connect, 3000); };
      ws.onerror = () => setError(true);
    };

    const fetchHistory = async () => {
      try {
        const res = await fetch(`${API_URL}/traffic/history`);
        if (res.ok) setHistory(await res.json());
      } catch {}
    };

    connect();
    fetchHistory();
    const iv = setInterval(fetchHistory, 10000);
    return () => {
      if (ws && ws.readyState === 1) ws.close();
      clearInterval(iv);
    };
  }, []);

  if (error) return (
    <div className="flex h-64 items-center justify-center text-red-500">
      <AlertTriangle className="w-8 h-8 mr-3" />
      <span className="text-xl font-bold">Failed to connect to Analytics Engine</span>
    </div>
  );

  if (!data?.traffic) return (
    <div className="flex h-64 items-center justify-center text-zinc-500">
      <Activity className="w-8 h-8 mr-3 animate-spin" />
      <span className="text-xl font-bold">Loading Live Traffic Analytics...</span>
    </div>
  );

  const { traffic, latest_detections = [] } = data;
  const hourlyTrend   = history?.hourly_trend || [];
  const breakdown     = traffic.breakdown || {};
  const distChart     = traffic.distribution_chart || [];

  const statCards = [
    { label: 'Total Today',    value: traffic.total_vehicles, icon: Car,      color: 'text-blue-400' },
    { label: 'Vehicles / Min', value: traffic.vpm,            icon: Zap,      color: 'text-purple-400' },
    { label: 'Vehicles / Hr',  value: traffic.vph,            icon: Activity, color: 'text-cyan-400' },
    { label: 'Avg Speed',      value: `${traffic.average_speed} km/h`, icon: Clock, color: 'text-amber-400' },
    { label: 'Peak Lane',      value: traffic.peak_lane,      icon: Zap,      color: 'text-emerald-400' },
  ];

  return (
    <div className="space-y-6 pb-20">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Traffic Analytics</h2>
        <p className="text-zinc-400">Live vehicular flow and patterns — all values from real detections.</p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {statCards.map(({ label, value, icon: Icon, color }, i) => (
          <motion.div
            key={label}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="bg-card p-5 border border-border rounded-xl shadow-sm"
          >
            <div className="flex justify-between items-start">
              <div>
                <p className="text-xs font-medium text-muted-foreground mb-1">{label}</p>
                <p className={`text-2xl font-bold text-foreground`}>{value}</p>
              </div>
              <Icon className={`w-5 h-5 ${color} opacity-60`} />
            </div>
          </motion.div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Hourly trend */}
        <div className="bg-card p-6 border border-border rounded-xl shadow-sm">
          <h3 className="text-sm font-semibold text-foreground mb-4">Hourly Vehicle Trend (Today)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={hourlyTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#222" vertical={false} />
                <XAxis dataKey="time" stroke="#555" fontSize={11} tickLine={false} axisLine={false} />
                <YAxis stroke="#555" fontSize={11} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#111', borderColor: '#333', color: '#fff' }} />
                <Bar dataKey="vehicles" fill="#3b82f6" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          {hourlyTrend.length === 0 && (
            <p className="text-zinc-600 text-xs text-center mt-4">No hourly data yet. Start detection to populate.</p>
          )}
        </div>

        {/* Vehicle type breakdown */}
        <div className="bg-card p-6 border border-border rounded-xl shadow-sm">
          <h3 className="text-sm font-semibold text-foreground mb-4">Vehicle Type Distribution</h3>
          {distChart.length > 0 ? (
            <div className="flex items-center gap-6">
              <div className="h-48 w-48 flex-shrink-0">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={distChart} cx="50%" cy="50%" innerRadius={50} outerRadius={70} paddingAngle={4} dataKey="value">
                      {distChart.map((_: any, idx: number) => (
                        <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: '#111', borderColor: '#333', color: '#fff' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="flex-1 space-y-2">
                {distChart.map((d: any, idx: number) => (
                  <div key={d.name} className="flex items-center justify-between text-sm">
                    <span className="flex items-center gap-2">
                      <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: PIE_COLORS[idx % PIE_COLORS.length] }} />
                      <span className="text-zinc-400">{d.name}</span>
                    </span>
                    <span className="text-white font-bold">{d.value}</span>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="h-48 flex items-center justify-center text-zinc-600 text-sm">
              No vehicles detected yet.
            </div>
          )}
        </div>
      </div>

      {/* Vehicle History Table */}
      <div className="bg-card border border-border rounded-xl overflow-hidden shadow-sm">
        <div className="px-6 py-4 border-b border-border bg-muted/20">
          <h3 className="text-sm font-semibold text-foreground">Recent Vehicle History</h3>
          <p className="text-xs text-muted-foreground mt-0.5">Last 10 toll-crossing events from database</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-xs text-muted-foreground uppercase border-b border-border bg-muted/10">
                {['#', 'Time', 'Type', 'Lane', 'Speed', 'Plate', 'HSRP', 'Toll', 'Conf'].map(h => (
                  <th key={h} className="px-4 py-3 text-left font-medium tracking-wide">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {latest_detections.length > 0 ? latest_detections.map((d: any, i: number) => (
                <tr key={d.id || i} className="border-b border-border hover:bg-muted/20 transition-colors">
                  <td className="px-4 py-3 text-muted-foreground">{d.track_id ?? d.id}</td>
                  <td className="px-4 py-3 text-muted-foreground">{d.timestamp ? new Date(d.timestamp).toLocaleTimeString() : '–'}</td>
                  <td className="px-4 py-3 text-foreground font-medium capitalize">{d.vehicle_type || '–'}</td>
                  <td className="px-4 py-3 text-muted-foreground">L{d.lane_id ?? '–'}</td>
                  <td className="px-4 py-3 text-foreground font-mono">{d.speed ? `${d.speed} km/h` : '–'}</td>
                  <td className="px-4 py-3 text-purple-400 font-mono text-xs">{d.plate_number || '–'}</td>
                  <td className="px-4 py-3">
                    <span className={`text-xs px-2 py-0.5 rounded font-medium ${d.hsrp_status ? 'text-green-400 bg-green-900/20' : 'text-red-400 bg-red-900/20'}`}>
                      {d.hsrp_status ? 'HSRP' : 'Std'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-emerald-400 font-bold">₹{d.toll_amount ?? 0}</td>
                  <td className="px-4 py-3 text-zinc-500">{d.confidence ? `${(d.confidence * 100).toFixed(0)}%` : '–'}</td>
                </tr>
              )) : (
                <tr>
                  <td colSpan={9} className="px-6 py-8 text-center text-zinc-600">
                    No detection records yet. Start camera or upload a dataset.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
