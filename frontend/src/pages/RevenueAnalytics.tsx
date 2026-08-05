import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts';
import { Activity, AlertTriangle, IndianRupee, TrendingUp, Car, Clock } from 'lucide-react';
import { WS_URL, API_URL } from '../lib/api';

const PIE_COLORS = ['#10b981','#3b82f6','#f59e0b','#ef4444','#8b5cf6','#06b6d4','#ec4899'];

export default function RevenueAnalytics() {
  const [data, setData] = useState<any>(null);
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
    connect();
    return () => { if (ws && ws.readyState === 1) ws.close(); };
  }, []);

  if (error) return (
    <div className="flex h-64 items-center justify-center text-red-500">
      <AlertTriangle className="w-8 h-8 mr-3" />
      <span className="text-xl font-bold">Failed to connect to Analytics Engine</span>
    </div>
  );
  if (!data?.revenue) return (
    <div className="flex h-64 items-center justify-center text-zinc-500">
      <Activity className="w-8 h-8 mr-3 animate-spin" />
      <span className="text-xl font-bold">Loading Revenue Data...</span>
    </div>
  );

  const { revenue, predictions = {} } = data;
  const hourlyData   = revenue.hourly_revenue   || [];
  const typeData     = revenue.by_vehicle_type  || [];
  const recentTxns   = revenue.recent_transactions || [];
  const revPred      = predictions.revenue      || {};

  const RATES: Record<string, number> = {
    Motorcycle: 0, 'Auto Rickshaw': 0,
    Car: 80, Suv: 120, Van: 150, Pickup: 180, Bus: 250, Truck: 350
  };

  return (
    <div className="space-y-6 pb-20">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Revenue Analytics</h2>
        <p className="text-zinc-400">Financial insights — revenue increases only when a vehicle crosses the toll line.</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Today's Revenue",   value: `₹${revenue.total_revenue?.toLocaleString() ?? 0}`, icon: IndianRupee, color: 'text-emerald-400' },
          { label: 'Transactions',      value: recentTxns.length,  icon: Activity,    color: 'text-blue-400'    },
          { label: 'Next 1hr Forecast', value: `₹${revPred.next_1h?.toLocaleString() ?? 0}`, icon: TrendingUp,  color: 'text-purple-400'  },
          { label: 'Trend',             value: revPred.trend ?? 'Stable', icon: Car, color: 'text-amber-400' },
        ].map(({ label, value, icon: Icon, color }, i) => (
          <motion.div
            key={label}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.06 }}
            className="bg-card p-5 border border-border rounded-xl shadow-sm flex items-center justify-between"
          >
            <div>
              <p className="text-xs text-muted-foreground mb-1 font-medium">{label}</p>
              <p className={`text-2xl font-bold text-foreground`}>{value}</p>
            </div>
            <div className={`p-2 rounded-md bg-muted`}>
              <Icon className={`w-5 h-5 ${color}`} />
            </div>
          </motion.div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Hourly Line Chart */}
        <div className="lg:col-span-2 bg-card p-6 border border-border rounded-xl shadow-sm">
          <h3 className="text-sm font-semibold text-foreground mb-4">Hourly Revenue (Today)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={hourlyData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#222" vertical={false} />
                <XAxis dataKey="time" stroke="#555" fontSize={11} tickLine={false} axisLine={false} />
                <YAxis stroke="#555" fontSize={11} tickLine={false} axisLine={false} tickFormatter={v => `₹${v}`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#111', borderColor: '#333', color: '#fff' }}
                  formatter={(v: any) => [`₹${v}`, 'Revenue']}
                />
                <Line type="monotone" dataKey="revenue" stroke="#10b981" strokeWidth={3} dot={{ fill: '#10b981', strokeWidth: 2, r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          {hourlyData.length === 0 && (
            <p className="text-zinc-600 text-xs text-center mt-4">Revenue chart populates after first vehicle crosses toll line.</p>
          )}
        </div>

        {/* Revenue by Type */}
        <div className="bg-card p-6 border border-border rounded-xl shadow-sm">
          <h3 className="text-sm font-semibold text-foreground mb-4">Revenue by Vehicle Type</h3>
          {typeData.length > 0 ? (
            <div className="space-y-2">
              {typeData.slice(0, 7).map((d: any, i: number) => (
                <div key={d.name} className="flex items-center gap-2 text-sm">
                  <span className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }} />
                  <span className="text-zinc-400 flex-1 truncate">{d.name}</span>
                  <span className="text-emerald-400 font-bold">₹{d.value.toLocaleString()}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="h-40 flex items-center justify-center text-zinc-600 text-xs text-center">
              No toll revenue yet.<br />Revenue increases when vehicles cross the toll line.
            </div>
          )}
        </div>
      </div>

      {/* Toll Rate Card */}
      <div className="bg-card border border-border rounded-xl shadow-sm p-6">
        <h3 className="text-sm font-semibold text-foreground mb-4 flex items-center gap-2">
          <IndianRupee className="w-4 h-4 text-muted-foreground" /> Toll Rate Schedule
        </h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {Object.entries(RATES).map(([type, rate]) => (
            <div key={type} className="bg-background border border-border rounded-lg p-3 text-center">
              <p className="text-muted-foreground font-medium text-xs mb-1">{type}</p>
              <p className={`text-lg font-bold text-foreground`}>
                {rate === 0 ? 'Exempt' : `₹${rate}`}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Transactions */}
      <div className="bg-card border border-border rounded-xl shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-border bg-muted/20">
          <h3 className="text-sm font-semibold text-foreground">Recent Toll Transactions</h3>
          <p className="text-xs text-muted-foreground mt-0.5">Only logged when vehicle crosses virtual toll line</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-xs text-muted-foreground bg-muted/10 border-b border-border">
                {['Time', 'Vehicle Type', 'Amount', 'Status'].map(h => (
                  <th key={h} className="px-5 py-3 text-left font-medium uppercase tracking-wide">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {recentTxns.length > 0 ? recentTxns.map((t: any, i: number) => (
                <tr key={i} className="border-b border-border hover:bg-muted/20 transition-colors">
                  <td className="px-5 py-3 text-muted-foreground">{t.timestamp ? new Date(t.timestamp).toLocaleTimeString() : '–'}</td>
                  <td className="px-5 py-3 text-foreground font-medium">{t.vehicle_type || '–'}</td>
                  <td className="px-5 py-3 text-foreground font-bold">₹{t.toll_amount ?? 0}</td>
                  <td className="px-5 py-3">
                    <span className={`text-xs px-2 py-0.5 rounded font-medium ${t.status === 'Success' ? 'text-green-400 bg-green-900/20' : 'text-red-400 bg-red-900/20'}`}>
                      {t.status ?? 'Success'}
                    </span>
                  </td>
                </tr>
              )) : (
                <tr>
                  <td colSpan={4} className="px-5 py-8 text-center text-zinc-600">
                    No transactions yet. Revenue is recorded when a vehicle crosses the toll line.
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
