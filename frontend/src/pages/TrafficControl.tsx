import React, { useEffect, useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, Activity, CheckCircle2, ShieldAlert } from 'lucide-react';
import axios from 'axios';

interface LaneData {
  id: number;
  queue_length: number;
  density: number;
  status: 'Green' | 'Yellow' | 'Red' | 'Priority Green';
  emergency: boolean;
}

interface TrafficControlData {
  lanes: LaneData[];
  alerts: string[];
  diversion: string;
  timestamp: string;
}

const TrafficControl: React.FC = () => {
  const [data, setData] = useState<TrafficControlData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<number | null>(null);

  const fetchData = async () => {
    try {
      const res = await axios.get('http://127.0.0.1:8000/traffic_control/live');
      setData(res.data);
      setError(null);
    } catch (err) {
      console.error(err);
      setError("Traffic Control Engine disconnected.");
    }
  };

  useEffect(() => {
    fetchData();
    intervalRef.current = window.setInterval(fetchData, 1000);
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, []);

  if (error) return <div className="text-red-500 font-bold p-6">{error}</div>;
  if (!data) return <div className="text-white p-6 font-bold">Initializing Engine...</div>;

  const hasEmergency = data.lanes.some((l) => l.emergency);

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-3xl font-bold text-white tracking-tight flex items-center gap-3">
            Traffic Control Engine 
            <span className="text-xs px-2 py-1 bg-blue-500/20 text-blue-400 rounded-full">ACTIVE</span>
          </h1>
          <p className="text-slate-400 mt-1">Live Queue Monitoring & Signal Orchestration</p>
        </div>
      </div>

      <AnimatePresence>
        {hasEmergency && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="p-4 bg-red-500/20 border border-red-500/50 rounded-xl flex items-center gap-4 shadow-[0_0_20px_rgba(239,68,68,0.3)] animate-pulse"
          >
            <AlertTriangle className="w-8 h-8 text-red-500" />
            <div>
              <h2 className="text-red-500 font-bold text-lg">EMERGENCY PRIORITY ACTIVE</h2>
              <p className="text-red-300">Ambulance/Emergency vehicle detected. Surrounding lanes signaled for immediate clearance.</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {data.lanes.map((lane) => (
          <motion.div
            key={lane.id}
            className={`p-6 rounded-2xl backdrop-blur-md border ${
              lane.emergency ? 'bg-red-900/40 border-red-500/50' : 'bg-slate-800/40 border-slate-700/50'
            }`}
          >
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-xl font-bold text-white">Lane {lane.id}</h3>
              <div
                className={`w-4 h-4 rounded-full shadow-[0_0_10px_currentColor] ${
                  lane.status === 'Green' ? 'bg-emerald-500 text-emerald-500' :
                  lane.status === 'Red' ? 'bg-red-500 text-red-500' :
                  lane.status === 'Yellow' ? 'bg-amber-500 text-amber-500' :
                  'bg-blue-500 text-blue-500 animate-pulse'
                }`}
              />
            </div>
            <div className="space-y-4">
              <div>
                <p className="text-sm text-slate-400 mb-1">Queue Length</p>
                <div className="flex items-end gap-2">
                  <span className="text-3xl font-bold text-white">{lane.queue_length}</span>
                  <span className="text-slate-400 pb-1">vehicles</span>
                </div>
              </div>
              <div>
                <p className="text-sm text-slate-400 mb-1">Density</p>
                <div className="h-2 w-full bg-slate-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${lane.density > 75 ? 'bg-red-500' : lane.density > 40 ? 'bg-amber-500' : 'bg-emerald-500'}`}
                    style={{ width: `${Math.min(lane.density, 100)}%` }}
                  />
                </div>
              </div>
              <div className="pt-2">
                <p className="text-xs text-slate-400">Signal Recommendation</p>
                <p className={`font-bold uppercase tracking-wider text-sm ${
                  lane.status === 'Green' ? 'text-emerald-400' :
                  lane.status === 'Red' ? 'text-red-400' :
                  lane.status === 'Yellow' ? 'text-amber-400' :
                  'text-blue-400'
                }`}>{lane.status}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
        <div className="p-6 bg-slate-800/40 backdrop-blur-md rounded-2xl border border-slate-700/50">
          <h3 className="text-lg font-bold text-white flex items-center gap-2 mb-4">
            <Activity className="w-5 h-5 text-blue-400" />
            Live Diversion Strategy
          </h3>
          <p className="text-xl text-white font-medium">{data.diversion}</p>
          <p className="text-sm text-slate-400 mt-4">Updated at: {data.timestamp}</p>
        </div>

        <div className="p-6 bg-slate-800/40 backdrop-blur-md rounded-2xl border border-slate-700/50">
          <h3 className="text-lg font-bold text-white flex items-center gap-2 mb-4">
            <ShieldAlert className="w-5 h-5 text-amber-400" />
            Active Alerts ({data.alerts.length})
          </h3>
          <div className="space-y-3">
            {data.alerts.length === 0 ? (
              <p className="text-emerald-400 flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4" /> All lanes operating nominally.
              </p>
            ) : (
              data.alerts.map((alert, i) => (
                <div key={i} className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
                  {alert}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default TrafficControl;
