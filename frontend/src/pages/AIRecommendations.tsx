import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  Brain, TrendingUp, TrendingDown, Minus, AlertTriangle, CheckCircle,
  Zap, Clock, ArrowRight, Car, Truck, Activity, IndianRupee
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { WS_URL } from '../lib/api';

const LEVEL_COLOR: Record<string, string> = {
  CRITICAL: 'text-red-400 bg-red-900/20 border-red-800/40',
  HIGH:     'text-orange-400 bg-orange-900/20 border-orange-800/40',
  MEDIUM:   'text-yellow-400 bg-yellow-900/20 border-yellow-800/40',
  LOW:      'text-green-400 bg-green-900/20 border-green-800/40',
};

const CATEGORY_COLOR: Record<string, string> = {
  Critical:   'border-red-800/50 bg-red-900/10',
  Operations: 'border-blue-800/50 bg-blue-900/10',
  Traffic:    'border-amber-800/50 bg-amber-900/10',
  System:     'border-zinc-700 bg-zinc-900/20',
};

export default function AIRecommendations() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    let ws: WebSocket;
    const connect = () => {
      ws = new WebSocket(`${WS_URL}/ws/live`);
      ws.onopen  = () => setError(false);
      ws.onmessage = (e) => {
        try {
          const p = JSON.parse(e.data);
          if (p.type === 'LIVE_UPDATE') setData(p);
        } catch {}
      };
      ws.onclose = () => { setError(true); setTimeout(connect, 3000); };
      ws.onerror = () => setError(true);
    };
    connect();
    return () => { if (ws && ws.readyState === 1) ws.close(); };
  }, []);

  if (error) return (
    <div className="flex h-64 items-center justify-center text-red-500">
      <AlertTriangle className="w-8 h-8 mr-3" />
      <span className="text-xl font-bold">Failed to connect to Analytics Engine</span>
    </div>
  );

  if (!data) return (
    <div className="flex h-64 items-center justify-center text-zinc-500">
      <Activity className="w-8 h-8 mr-3 animate-spin" />
      <span className="text-xl font-bold">Loading AI Intelligence...</span>
    </div>
  );

  const { recommendations = [], predictions = {}, traffic = {}, congestion = {} } = data;
  const trafficPred    = predictions.traffic    || {};
  const revenuePred    = predictions.revenue    || {};
  const congestionPred = predictions.congestion || {};

  const trendIcon = (trend: string) => {
    if (trend === 'Upward')   return <TrendingUp   className="w-4 h-4 text-green-400" />;
    if (trend === 'Downward') return <TrendingDown className="w-4 h-4 text-red-400" />;
    return <Minus className="w-4 h-4 text-zinc-400" />;
  };

  const forecastData = [
    { label: 'Next 15m', vehicles: trafficPred.next_15m ?? 0 },
    { label: 'Next 1hr', vehicles: trafficPred.next_1h  ?? 0 },
    { label: 'Tomorrow', vehicles: trafficPred.next_1d  ?? 0 },
  ];

  return (
    <div className="space-y-6 pb-20">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">
          AI Predictions &amp; Recommendations
        </h2>
        <p className="text-zinc-400">
          Proactive intelligence for toll operations — generated from real detection data.
        </p>
      </div>

      {/* ── Live Recommendations ── */}
      <div className="space-y-3">
        <h3 className="text-lg font-bold text-white flex items-center gap-2">
          <Brain className="w-5 h-5 text-purple-400" /> Live AI Recommendations
          <span className="ml-2 text-xs text-zinc-500 font-normal">Updates every 2s from real detections</span>
        </h3>
        {recommendations.length === 0 && (
          <div className="text-zinc-500 text-sm">No recommendations yet. Start camera or upload a dataset.</div>
        )}
        {recommendations.map((rec: any, idx: number) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.05 }}
            className={`p-4 rounded-xl border flex items-start gap-3 ${CATEGORY_COLOR[rec.category] || 'border-zinc-700 bg-zinc-900/20'}`}
          >
            {rec.category === 'Critical'
              ? <AlertTriangle className="w-5 h-5 text-red-400 mt-0.5 flex-shrink-0" />
              : <CheckCircle className="w-5 h-5 text-blue-400 mt-0.5 flex-shrink-0" />
            }
            <div className="flex-1">
              <p className={`text-sm font-medium ${rec.category === 'Critical' ? 'text-red-300' : 'text-zinc-200'}`}>
                {rec.recommendation_text}
              </p>
              <div className="flex items-center gap-3 mt-1">
                <span className="text-xs text-zinc-500">{new Date(rec.timestamp).toLocaleTimeString()}</span>
                <span className={`text-xs px-2 py-0.5 rounded-full border ${CATEGORY_COLOR[rec.category] || ''}`}>
                  {rec.category}
                </span>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* ── Forecast Grid ── */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

        {/* Traffic Forecast */}
        <div className="bg-[#111] border border-[#222] p-5 rounded-xl">
          <h4 className="text-sm font-bold text-zinc-400 mb-4 flex items-center gap-2">
            <Car className="w-4 h-4 text-blue-400" /> Traffic Forecast
            <span className="ml-auto text-xs text-zinc-600">{trafficPred.model}</span>
          </h4>
          <div className="space-y-3">
            <div className="flex justify-between text-sm">
              <span className="text-zinc-500">Next 15 min</span>
              <span className="text-white font-bold">{trafficPred.next_15m ?? '–'} veh</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-zinc-500">Next 1 hour</span>
              <span className="text-white font-bold">{trafficPred.next_1h ?? '–'} veh</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-zinc-500">Tomorrow total</span>
              <span className="text-white font-bold">{trafficPred.next_1d ?? '–'} veh</span>
            </div>
            <div className="flex justify-between text-sm border-t border-[#222] pt-2 mt-2">
              <span className="text-zinc-500">Confidence</span>
              <span className="text-blue-400 font-medium">{trafficPred.confidence ?? 'N/A'}</span>
            </div>
          </div>
        </div>

        {/* Revenue Forecast */}
        <div className="bg-[#111] border border-[#222] p-5 rounded-xl">
          <h4 className="text-sm font-bold text-zinc-400 mb-4 flex items-center gap-2">
            <IndianRupee className="w-4 h-4 text-emerald-400" /> Revenue Projection
          </h4>
          <div className="space-y-3">
            <div className="flex justify-between text-sm">
              <span className="text-zinc-500">Next 1 hour</span>
              <span className="text-emerald-400 font-bold">₹{(revenuePred.next_1h ?? 0).toLocaleString()}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-zinc-500">Today remaining</span>
              <span className="text-emerald-400 font-bold">₹{(revenuePred.today ?? 0).toLocaleString()}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-zinc-500">Tomorrow</span>
              <span className="text-emerald-400 font-bold">₹{(revenuePred.tomorrow ?? 0).toLocaleString()}</span>
            </div>
            <div className="flex justify-between text-sm border-t border-[#222] pt-2 mt-2">
              <span className="text-zinc-500">Trend</span>
              <span className="flex items-center gap-1 font-medium text-white">
                {trendIcon(revenuePred.trend)} {revenuePred.trend ?? 'Stable'}
              </span>
            </div>
          </div>
        </div>

        {/* Congestion Risk */}
        <div className="bg-[#111] border border-[#222] p-5 rounded-xl">
          <h4 className="text-sm font-bold text-zinc-400 mb-4 flex items-center gap-2">
            <Zap className="w-4 h-4 text-orange-400" /> Congestion Risk
          </h4>
          <div className="space-y-3">
            {[
              { label: 'Next 15 min', val: congestionPred.next_15m },
              { label: 'Next 1 hour', val: congestionPred.next_1h  },
              { label: 'Tomorrow',    val: congestionPred.tomorrow  },
            ].map(({ label, val }) => (
              <div key={label} className="flex justify-between text-sm">
                <span className="text-zinc-500">{label}</span>
                <span className={`font-bold px-2 py-0.5 rounded text-xs border ${LEVEL_COLOR[val] || 'text-zinc-400'}`}>
                  {val ?? 'LOW'}
                </span>
              </div>
            ))}
            <div className="flex justify-between text-sm border-t border-[#222] pt-2 mt-2">
              <span className="text-zinc-500">Current Level</span>
              <span className={`font-bold px-2 py-0.5 rounded text-xs border ${LEVEL_COLOR[congestion.level] || 'text-zinc-400'}`}>
                {congestion.level ?? 'LOW'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* ── Traffic Volume Chart ── */}
      <div className="bg-[#111] border border-[#222] p-6 rounded-xl">
        <h3 className="text-sm font-bold text-zinc-400 mb-4">Predicted Vehicle Volume</h3>
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={forecastData}>
              <XAxis dataKey="label" stroke="#52525b" fontSize={12} />
              <YAxis stroke="#52525b" fontSize={12} />
              <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', color: '#fff' }} />
              <Bar dataKey="vehicles" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* ── Live Traffic Summary ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Today',   value: traffic.total_vehicles ?? 0,       color: 'text-blue-400' },
          { label: 'VPM (Live)',    value: traffic.vpm ?? 0,                  color: 'text-purple-400' },
          { label: 'Avg Speed',     value: `${traffic.average_speed ?? 0} km/h`, color: 'text-cyan-400' },
          { label: 'Peak Lane',     value: traffic.peak_lane ?? 'Lane 1',     color: 'text-amber-400' },
        ].map(({ label, value, color }) => (
          <div key={label} className="bg-[#111] border border-[#222] p-4 rounded-xl">
            <p className="text-xs text-zinc-500 mb-1">{label}</p>
            <p className={`text-xl font-bold ${color}`}>{value}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
