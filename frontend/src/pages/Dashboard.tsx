import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import type { Variants } from 'framer-motion';
import { IndianRupee, Car, Activity, Timer, AlertTriangle, Zap, BrainCircuit, Download, Server, Cpu, Database, Camera } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { WS_URL, API_URL } from '../lib/api';

export default function Dashboard() {
  const [data, setData] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    let ws: WebSocket;
    
    const connectWebSocket = () => {
      ws = new WebSocket(`${WS_URL}/ws/live`);
      
      ws.onopen = () => {
        setError(false);
      };
      
      let lastUpdate = 0;
      
      ws.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          if (payload.type === 'LIVE_UPDATE') {
            const now = Date.now();
            if (now - lastUpdate > 1000) { // Throttle updates to once per second
              setData({
                traffic: payload.traffic,
                revenue: payload.revenue,
                congestion: payload.congestion,
                predictions: payload.predictions,
                recommendations: payload.recommendations,
                alerts: payload.alerts
              });
              setHealth(payload.health);
              lastUpdate = now;
            }
          }
        } catch (e) {
          console.error('Error parsing websocket message', e);
        }
      };
      
      ws.onclose = () => {
        setError(true);
        // Attempt to reconnect after 3 seconds
        setTimeout(connectWebSocket, 3000);
      };
      
      ws.onerror = () => {
        setError(true);
      };
    };
    
    connectWebSocket();
    
    return () => {
      if (ws) {
        if (ws.readyState === 1) {
          ws.close();
        } else {
          ws.onopen = () => ws.close();
        }
      }
    };
  }, []);

  if (error) {
    return (
      <div className="flex h-64 items-center justify-center text-destructive">
        <AlertTriangle className="w-6 h-6 mr-3" />
        <span className="text-lg font-medium">Connection to Analytics Core lost. Retrying...</span>
      </div>
    );
  }

  if (!data || !health) {
    return (
      <div className="flex h-64 items-center justify-center text-muted-foreground">
        <Activity className="w-6 h-6 mr-3 animate-spin" />
        <span className="text-lg font-medium">Initializing Dashboard...</span>
      </div>
    );
  }

  const { traffic, revenue, congestion, predictions, recommendations, alerts } = data;

  const metrics = [
    { label: "Today's Revenue", value: `₹${revenue.total_revenue.toLocaleString()}`, icon: IndianRupee, color: "text-success", bg: "bg-success/10" },
    { label: "Total Vehicles", value: traffic.total_vehicles.toLocaleString(), icon: Car, color: "text-primary", bg: "bg-primary/10" },
    { label: "Vehicles / Min", value: traffic.vpm, icon: Activity, color: "text-blue-400", bg: "bg-blue-400/10" },
    { label: "Overall Status", value: "Active", icon: Zap, color: "text-success", bg: "bg-success/10" },
    { label: "Avg Speed", value: `${traffic.average_speed} km/h`, icon: Timer, color: "text-slate-400", bg: "bg-slate-400/10" },
    { label: "Queue Length", value: `${congestion.queue_length} veh`, icon: Activity, color: "text-orange-400", bg: "bg-orange-400/10" },
    { label: "Congestion", value: congestion.level, icon: AlertTriangle, color: congestion.level === 'CRITICAL' || congestion.level === 'HIGH' ? "text-destructive" : congestion.level === 'MEDIUM' ? "text-warning" : "text-success", bg: congestion.level === 'CRITICAL' || congestion.level === 'HIGH' ? "bg-destructive/10" : congestion.level === 'MEDIUM' ? "bg-warning/10" : "bg-success/10" },
  ];

  const PIE_COLORS = ['hsl(var(--primary))', 'hsl(var(--success))', 'hsl(var(--warning))', 'hsl(var(--destructive))', '#8b5cf6', '#06b6d4', '#ec4899'];

  const containerVariants: Variants = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.1
      }
    }
  };

  const itemVariants: Variants = {
    hidden: { opacity: 0, y: 20 },
    show: { 
      opacity: 1, 
      y: 0, 
      transition: { type: 'spring', stiffness: 300, damping: 24 } 
    }
  };

  return (
    <motion.div 
      className="space-y-6 pb-12 max-w-full"
      variants={containerVariants}
      initial="hidden"
      animate="show"
    >
      <motion.div variants={itemVariants} className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-foreground">Dashboard</h2>
          <p className="text-sm text-muted-foreground mt-1">Overview of toll operations and AI analytics.</p>
        </div>
        <div className="flex gap-2">
          <a href={`${API_URL}/reports/export/traffic`} className="inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50 border border-border bg-card shadow-sm hover:bg-slate-800 hover:text-foreground h-9 px-4 py-2 text-foreground">
            <Download className="mr-2 h-4 w-4" /> Traffic CSV
          </a>
          <a href={`${API_URL}/reports/export/revenue`} className="inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50 border border-border bg-card shadow-sm hover:bg-slate-800 hover:text-foreground h-9 px-4 py-2 text-foreground">
            <Download className="mr-2 h-4 w-4" /> Revenue CSV
          </a>
        </div>
      </motion.div>
      
      {/* Metrics Cards */}
      <motion.div variants={itemVariants} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((metric, i) => (
          <motion.div 
            key={metric.label} 
            className="glass-card rounded-xl border border-border p-5 shadow-sm group hover:-translate-y-1 transition-all duration-300 relative overflow-hidden"
            whileHover={{ scale: 1.02 }}
          >
            <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
            <div className="flex items-center justify-between relative z-10">
              <p className="text-sm font-medium text-muted-foreground">{metric.label}</p>
              <div className={`p-2 rounded-md ${metric.bg}`}>
                <metric.icon className={`w-4 h-4 ${metric.color}`} />
              </div>
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <h3 className="text-2xl font-semibold text-foreground tracking-tight">{metric.value}</h3>
            </div>
          </motion.div>
        ))}
      </motion.div>

      {/* AI Predictions & Recommendations */}
      <motion.div variants={itemVariants} className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Predictions Panel */}
        <div className="lg:col-span-2 glass-card rounded-xl shadow-lg p-6">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-base font-semibold text-foreground flex items-center">
              <BrainCircuit className="w-4 h-4 mr-2 text-muted-foreground" /> 
              Forecasting
            </h3>
            <span className="px-2.5 py-0.5 bg-slate-800 text-slate-300 text-xs rounded-md border border-border font-medium">Model: {predictions.traffic.model}</span>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Traffic Forecast */}
            <div className="p-4 rounded-lg glass-panel relative overflow-hidden glow-border">
              <h4 className="text-sm font-medium text-muted-foreground mb-4">Traffic Outlook</h4>
              <div className="space-y-3">
                <div className="flex justify-between items-center text-sm border-b border-border pb-2"><span className="text-muted-foreground">Next 15m</span><span className="text-foreground font-medium">{predictions.traffic.next_15m}</span></div>
                <div className="flex justify-between items-center text-sm border-b border-border pb-2"><span className="text-muted-foreground">Next 1hr</span><span className="text-foreground font-medium">{predictions.traffic.next_1h}</span></div>
                <div className="flex justify-between items-center text-sm"><span className="text-muted-foreground">Tomorrow</span><span className="text-foreground font-medium">{predictions.traffic.next_1d}</span></div>
              </div>
            </div>

            {/* Revenue Forecast */}
            <div className="p-4 rounded-lg glass-panel relative overflow-hidden glow-border">
              <h4 className="text-sm font-medium text-muted-foreground mb-4">Revenue Projection</h4>
              <div className="space-y-3">
                <div className="flex justify-between items-center text-sm border-b border-border pb-2"><span className="text-muted-foreground">Next 1hr</span><span className="text-foreground font-medium">₹{predictions.revenue.next_1h.toLocaleString()}</span></div>
                <div className="flex justify-between items-center text-sm border-b border-border pb-2"><span className="text-muted-foreground">Today Total</span><span className="text-foreground font-medium">₹{predictions.revenue.today.toLocaleString()}</span></div>
                <div className="flex justify-between items-center text-sm"><span className="text-muted-foreground">Trend</span><span className="text-primary font-medium">{predictions.revenue.trend}</span></div>
              </div>
            </div>

            {/* Congestion Forecast */}
            <div className="p-4 rounded-lg glass-panel relative overflow-hidden glow-border">
              <h4 className="text-sm font-medium text-muted-foreground mb-4">Congestion Risk</h4>
              <div className="space-y-3">
                <div className="flex justify-between items-center text-sm border-b border-border pb-2"><span className="text-muted-foreground">Next 15m</span><span className={`font-medium ${predictions.congestion.next_15m === 'CRITICAL' ? 'text-destructive' : 'text-success'}`}>{predictions.congestion.next_15m}</span></div>
                <div className="flex justify-between items-center text-sm border-b border-border pb-2"><span className="text-muted-foreground">Next 1hr</span><span className={`font-medium ${predictions.congestion.next_1h === 'CRITICAL' ? 'text-destructive' : 'text-success'}`}>{predictions.congestion.next_1h}</span></div>
                <div className="flex justify-between items-center text-sm"><span className="text-muted-foreground">Tomorrow</span><span className="text-foreground font-medium">{predictions.congestion.tomorrow}</span></div>
              </div>
            </div>
          </div>
        </div>

        {/* Recommendations & Alerts Panel */}
        <div className="lg:col-span-1 glass-card rounded-xl shadow-lg p-6 flex flex-col h-full">
          <h3 className="text-base font-semibold text-foreground mb-4 flex items-center">
            <Zap className="w-4 h-4 mr-2 text-muted-foreground" />
            System Events
          </h3>
          <div className="space-y-3 overflow-y-auto flex-1 pr-1">
            {alerts && alerts.map((alert: any, idx: number) => (
              <div key={`alert-${idx}`} className="p-3 rounded-lg border bg-destructive/5 border-destructive/20">
                <div className="flex items-start">
                  <AlertTriangle className="w-4 h-4 mr-2 mt-0.5 text-destructive shrink-0" />
                  <div>
                    <p className="text-sm font-medium text-destructive">{alert.description}</p>
                    <span className="text-xs text-muted-foreground mt-1 block">{new Date(alert.timestamp).toLocaleTimeString()}</span>
                  </div>
                </div>
              </div>
            ))}
            {recommendations.map((rec: any, idx: number) => (
              <div key={`rec-${idx}`} className="p-3 rounded-lg glass-panel">
                <p className="text-sm text-foreground">{rec.recommendation_text}</p>
                <span className="text-xs text-muted-foreground mt-1 block">{new Date(rec.timestamp).toLocaleTimeString()}</span>
              </div>
            ))}
            {(!alerts?.length && !recommendations?.length) && (
              <div className="text-sm text-muted-foreground text-center py-8">No active events</div>
            )}
          </div>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Heatmap & System Health */}
        <motion.div variants={itemVariants} className="lg:col-span-1 space-y-6">
          <div className="glass-card p-6 rounded-xl shadow-lg">
            <h3 className="text-base font-semibold text-foreground mb-5">Live Traffic Heatmap</h3>
            <div className="flex justify-center items-center h-48 bg-slate-900 rounded-lg overflow-hidden border border-border">
              {congestion.heatmap_image ? (
                <img src={`data:image/png;base64,${congestion.heatmap_image}`} alt="Traffic Heatmap" className="w-full h-full object-cover opacity-80" />
              ) : (
                <span className="text-muted-foreground text-sm">Waiting for heatmap data...</span>
              )}
            </div>
          </div>
          
          <div className="glass-card p-6 rounded-xl shadow-lg">
            <h3 className="text-sm font-semibold text-foreground mb-4 flex items-center">
              <Server className="w-4 h-4 mr-2 text-muted-foreground" /> Infrastructure Status
            </h3>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between items-center"><span className="text-muted-foreground flex items-center"><Cpu className="w-3.5 h-3.5 mr-1.5"/> CPU</span><span className="text-foreground font-medium">{health.cpu_usage}%</span></div>
              <div className="flex justify-between items-center"><span className="text-muted-foreground flex items-center"><Database className="w-3.5 h-3.5 mr-1.5"/> RAM</span><span className="text-foreground font-medium">{health.ram_usage}%</span></div>
              <div className="flex justify-between items-center"><span className="text-muted-foreground flex items-center"><Activity className="w-3.5 h-3.5 mr-1.5"/> TPS</span><span className="text-foreground font-medium">{health.inference_fps} fps</span></div>
              <div className="flex justify-between items-center"><span className="text-muted-foreground flex items-center"><Camera className="w-3.5 h-3.5 mr-1.5"/> Nodes</span><span className="text-success font-medium">{health.camera_status?.status || "Active"}</span></div>
            </div>
          </div>
        </motion.div>

        {/* Charts & Fastag */}
        <motion.div variants={itemVariants} className="lg:col-span-3 space-y-6">
          <div className="glass-card p-6 rounded-xl grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="h-64">
              <h3 className="text-sm font-medium text-muted-foreground mb-4">Revenue Trend</h3>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={revenue.hourly_revenue} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                  <XAxis dataKey="time" stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={11} tickFormatter={(v) => `₹${v}`} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))', borderRadius: '8px' }} cursor={{ fill: 'hsl(var(--muted))' }} />
                  <Bar dataKey="revenue" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} maxBarSize={40} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="h-64">
              <h3 className="text-sm font-medium text-muted-foreground mb-4">Class Distribution</h3>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={traffic.distribution_chart} cx="50%" cy="50%" innerRadius={65} outerRadius={80} paddingAngle={2} dataKey="value" stroke="none">
                    {traffic.distribution_chart.map((entry: any, index: number) => (
                      <Cell key={`cell-${index}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))', borderRadius: '8px' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
          
          {/* Architecture overview */}
          <div className="glass-card p-6 rounded-xl">
            <h3 className="text-base font-semibold text-foreground mb-1">Architecture Overview</h3>
            <p className="text-muted-foreground text-sm mb-6">Comparison of existing infrastructure vs deployed AI integration.</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="p-5 rounded-lg glass-panel">
                <h4 className="text-sm font-medium text-foreground mb-3 flex items-center">
                  <span className="w-2 h-2 rounded-full bg-slate-500 mr-2"></span> Legacy Infrastructure (FASTag)
                </h4>
                <ul className="text-sm text-muted-foreground space-y-2">
                  <li className="flex items-start"><span className="text-slate-500 mr-2">•</span> RFID Payment processing</li>
                  <li className="flex items-start"><span className="text-slate-500 mr-2">•</span> Automated transaction logs</li>
                  <li className="flex items-start"><span className="text-slate-500 mr-2">•</span> Point-in-time toll collection</li>
                </ul>
              </div>
              <div className="p-5 rounded-lg bg-primary/5 border border-primary/20">
                <h4 className="text-sm font-medium text-primary mb-3 flex items-center">
                  <span className="w-2 h-2 rounded-full bg-primary mr-2"></span> Active Intelligence Layer
                </h4>
                <ul className="text-sm text-foreground space-y-2 grid grid-cols-2 gap-x-4">
                  <li className="flex items-start"><span className="text-primary mr-2">•</span> Instant vehicle classification</li>
                  <li className="flex items-start"><span className="text-primary mr-2">•</span> Optical ANPR matching</li>
                  <li className="flex items-start"><span className="text-primary mr-2">•</span> Continuous congestion forecasting</li>
                  <li className="flex items-start"><span className="text-primary mr-2">•</span> Dynamic toll billing</li>
                </ul>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}
