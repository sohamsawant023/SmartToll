import React, { useRef, useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, CheckCircle2, Activity, Zap, ServerCog } from 'lucide-react';
import { WS_URL } from '../lib/api';

const STATUS_COLORS: Record<string, string> = {
  Critical: 'text-destructive border-destructive/50 bg-destructive/10',
  High:     'text-orange-500 border-orange-500/50 bg-orange-500/10',
  Medium:   'text-warning border-warning/50 bg-warning/10',
  Low:      'text-success border-success/50 bg-success/10',
};

const BAR_COLORS: Record<string, string> = {
  Critical: 'bg-destructive',
  High:     'bg-orange-500',
  Medium:   'bg-warning',
  Low:      'bg-success',
};

const DOT_COLORS: Record<string, string> = {
  CRITICAL: 'bg-destructive',
  HIGH:     'bg-orange-500',
  MEDIUM:   'bg-warning',
  LOW:      'bg-success',
};

export default function CongestionMonitoring() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [liveData, setLiveData] = useState<any>(null);

  useEffect(() => {
    let ws: WebSocket;
    const connect = () => {
      ws = new WebSocket(`${WS_URL}/ws/live`);
      ws.onmessage = (event) => {
        try {
          const p = JSON.parse(event.data);
          if (p.type === 'LIVE_UPDATE' && p.congestion) {
            setLiveData(p.congestion);
          }
        } catch {}
      };
      ws.onclose = () => setTimeout(connect, 3000);
    };
    connect();
    return () => { if (ws && ws.readyState === 1) ws.close(); };
  }, []);

  // Draw backend heatmap on canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const heatmapImage = liveData?.heatmap_image;
    if (heatmapImage) {
      const img = new Image();
      img.onload = () => {
        ctx.globalAlpha = 0.85;
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        ctx.globalAlpha = 1.0;
        // Lane separators
        ctx.strokeStyle = 'rgba(255,255,255,0.25)';
        ctx.lineWidth = 2;
        const lw = canvas.width / 4;
        for (let i = 1; i < 4; i++) {
          ctx.beginPath();
          ctx.moveTo(i * lw, 0);
          ctx.lineTo(i * lw, canvas.height);
          ctx.stroke();
          ctx.fillStyle = 'rgba(255,255,255,0.6)';
          ctx.font = 'bold 14px Inter, sans-serif';
          ctx.fillText(`LANE ${i}`, i * lw - lw + 12, 26);
        }
        ctx.fillStyle = 'rgba(255,255,255,0.6)';
        ctx.font = 'bold 14px Inter, sans-serif';
        ctx.fillText('LANE 4', canvas.width - lw + 12, 26);
      };
      img.src = `data:image/png;base64,${heatmapImage}`;
    } else {
      // Placeholder gradient when no data
      const grad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
      grad.addColorStop(0, 'rgba(15,23,42,1)');
      grad.addColorStop(1, 'rgba(30,41,59,1)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = 'rgba(148,163,184,0.3)';
      ctx.font = '16px Inter, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Heatmap generates when vehicles are detected', canvas.width / 2, canvas.height / 2);
    }
  }, [liveData?.heatmap_image]);

  // Use `lanes` array (rich data) from backend
  const lanes: any[] = liveData?.lanes || liveData?.heatmap || [];
  const overall      = liveData?.level    || 'LOW';
  const score        = liveData?.score    || 0;
  const queueLen     = liveData?.queue_length || 0;
  const avgSpeed     = liveData?.avg_speed ?? null;

  const totalActive  = lanes.reduce((s: number, l: any) => s + (l.count ?? 0), 0);
  const totalQueue   = lanes.reduce((s: number, l: any) => s + (l.queue_length ?? 0), 0);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="space-y-6 pb-10"
    >
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h2 className="text-2xl font-semibold text-foreground tracking-tight">Congestion Monitoring</h2>
          <p className="text-sm text-muted-foreground mt-1">Real-time toll plaza flow metrics and lane heatmap.</p>
        </div>
        <div className="flex items-center gap-3 bg-card px-4 py-2 rounded-md border border-border shadow-sm">
          <span className="text-muted-foreground text-sm font-medium">Overall:</span>
          <span className={`px-2 py-0.5 rounded-md text-xs font-bold border flex items-center gap-1.5 ${STATUS_COLORS[overall.charAt(0) + overall.slice(1).toLowerCase()] || STATUS_COLORS['Low']}`}>
            <span className={`w-1.5 h-1.5 rounded-full animate-pulse ${DOT_COLORS[overall] || DOT_COLORS['LOW']}`} />
            {overall}
          </span>
          <span className="text-muted-foreground text-sm">Score: <span className="text-foreground font-bold">{score}%</span></span>
        </div>
      </div>

      {/* Main grid: heatmap + summary */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">

        {/* Heatmap Canvas */}
        <div className="xl:col-span-2 bg-card border border-border rounded-xl overflow-hidden shadow-sm">
          <div className="border-b border-border bg-muted/20 px-5 py-4 flex items-center gap-2">
            <Activity className="w-4 h-4 text-primary animate-pulse" />
            <h3 className="text-foreground text-sm font-semibold">Live Toll Plaza Vehicle Heatmap</h3>
          </div>
          <div className="p-5 flex justify-center bg-background">
            <div className="w-full relative rounded-md border border-border bg-slate-900 overflow-hidden aspect-video max-h-[420px]">
              <canvas ref={canvasRef} width={800} height={450} className="w-full h-full object-cover" />
              <div className="absolute inset-0 pointer-events-none bg-[radial-gradient(ellipse_at_center,transparent_0%,rgba(0,0,0,0.4)_100%)]" />
              <div className="absolute bottom-3 right-3 bg-black/70 backdrop-blur-sm px-3 py-2 rounded-md border border-white/10 text-xs text-slate-300 flex gap-4">
                <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-destructive" />High Density</span>
                <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-success" />Low Density</span>
              </div>
            </div>
          </div>
        </div>

        {/* Summary panel */}
        <div className="bg-card border border-border rounded-xl overflow-hidden flex flex-col shadow-sm">
          <div className="border-b border-border bg-muted/20 px-5 py-4 flex items-center gap-2">
            <Zap className="w-4 h-4 text-primary" />
            <h3 className="text-foreground text-sm font-semibold">Congestion Engine</h3>
          </div>
          <div className="p-5 space-y-5 flex-1">
            <div className="bg-primary/5 border border-primary/20 rounded-lg p-4 relative overflow-hidden">
              <ServerCog className="absolute right-[-16px] bottom-[-16px] w-20 h-20 text-primary/10" />
              <h4 className="text-foreground text-sm font-semibold mb-1">Queue &amp; Speed Monitor</h4>
              <p className="text-muted-foreground text-xs leading-relaxed">
                Aggregating real vehicle coordinates and speeds from detections. Scores computed from VPM + speed deficit.
              </p>
            </div>

            <div className="bg-background border border-border rounded-lg p-4 space-y-3">
              <h4 className="text-muted-foreground text-xs font-semibold uppercase tracking-wider">Plaza Metrics</h4>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div className="bg-card p-3 rounded-lg border border-border text-center">
                  <p className="text-muted-foreground font-medium text-xs mb-1">Total Active</p>
                  <p className="text-2xl font-bold text-foreground">{totalActive}</p>
                </div>
                <div className="bg-warning/10 p-3 rounded-lg border border-warning/30 text-center">
                  <p className="text-warning text-xs font-medium mb-1">In Queue</p>
                  <p className="text-2xl font-bold text-warning">{totalQueue}</p>
                </div>
              </div>
              {avgSpeed !== null && (
                <div className="flex justify-between items-center text-sm pt-2 border-t border-border">
                  <span className="text-muted-foreground font-medium">Avg Speed</span>
                  <span className="text-foreground font-bold font-mono">{avgSpeed} km/h</span>
                </div>
              )}
              <div className="flex justify-between items-center text-sm">
                <span className="text-muted-foreground font-medium">Congestion Score</span>
                <span className="text-foreground font-bold font-mono">{score}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Lane cards */}
      <h3 className="text-foreground font-semibold text-lg mt-6 mb-3">Live Lane Status</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
        {lanes.length > 0 ? (
          lanes.map((lane: any, i: number) => {
            const status    = lane.status || 'Low';
            const density   = lane.congestion_pct ?? lane.density ?? 0;
            const count     = lane.count ?? 0;
            const qLen      = lane.queue_length ?? 0;
            const recText   = lane.recommendation || '';
            const barColor  = BAR_COLORS[status]   || BAR_COLORS['Low'];
            const textColor = STATUS_COLORS[status] || STATUS_COLORS['Low'];

            return (
              <motion.div
                key={lane.id || i}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: i * 0.07 }}
                className="bg-card border border-border rounded-xl overflow-hidden relative hover:border-primary/50 transition-colors shadow-sm"
              >
                {/* Top accent bar */}
                <div className={`h-1 w-full absolute top-0 left-0 ${
                  status === 'Critical' ? 'bg-destructive' :
                  status === 'High'     ? 'bg-orange-500' :
                  status === 'Medium'   ? 'bg-warning' :
                  'bg-success'
                }`} />
                <div className="pt-4 pb-3 px-5 border-b border-border flex justify-between items-center bg-muted/10">
                  <h4 className="text-foreground font-semibold">{lane.id}</h4>
                  <span className={`text-xs px-2 py-0.5 rounded-md border font-medium uppercase ${textColor}`}>
                    {status}
                  </span>
                </div>
                <div className="p-4 space-y-4">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="bg-background p-3 rounded-lg border border-border text-center">
                      <span className="text-muted-foreground text-xs block mb-1 font-medium">Active</span>
                      <span className="font-bold text-xl text-foreground">{count}</span>
                    </div>
                    <div className="bg-background p-3 rounded-lg border border-border text-center">
                      <span className="text-muted-foreground text-xs block mb-1 font-medium">Queue</span>
                      <span className="font-bold text-xl text-foreground">{qLen}</span>
                    </div>
                  </div>

                  {/* Congestion progress bar */}
                  <div>
                    <div className="flex justify-between text-xs mb-1.5 font-medium">
                      <span className="text-muted-foreground uppercase tracking-wide">Congestion</span>
                      <span className="text-foreground">{density.toFixed(0)}%</span>
                    </div>
                    <div className="h-1.5 bg-background rounded-full border border-border overflow-hidden">
                      <motion.div
                        className={`h-full rounded-full ${barColor}`}
                        initial={{ width: 0 }}
                        animate={{ width: `${density}%` }}
                        transition={{ duration: 0.5, type: 'spring' }}
                      />
                    </div>
                  </div>

                  {recText && (
                    <div className="pt-3 border-t border-border mt-3">
                      <span className="text-primary text-xs block font-semibold uppercase tracking-wider mb-1">Recommendation</span>
                      <p className="text-xs text-muted-foreground leading-relaxed bg-primary/5 p-2.5 rounded-md border border-primary/10">
                        "{recText}"
                      </p>
                    </div>
                  )}
                </div>
              </motion.div>
            );
          })
        ) : (
          <div className="col-span-4 flex flex-col items-center justify-center text-muted-foreground py-16 border border-border border-dashed rounded-xl bg-card">
            <AlertTriangle className="w-8 h-8 mb-3 text-muted-foreground/50" />
            <p className="text-sm font-medium text-foreground">Waiting for live detection data...</p>
            <p className="text-xs mt-1">Start camera or upload dataset to see lane analysis</p>
          </div>
        )}
      </div>
    </motion.div>
  );
}
