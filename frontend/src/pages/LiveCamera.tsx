import React, { useState, useEffect } from 'react';
import { Camera, RefreshCw, Server, ShieldCheck } from 'lucide-react';
import { WS_URL, API_URL } from '../lib/api';
import { motion } from 'framer-motion';

export default function LiveCamera() {
  const [streamError, setStreamError] = useState(false);
  const [cameraStatus, setCameraStatus] = useState<any>(null);
  const [latestDetections, setLatestDetections] = useState<any[]>([]);

  useEffect(() => {
    let ws: WebSocket;
    const connectWebSocket = () => {
      ws = new WebSocket(`${WS_URL}/ws/live`);
      let lastUpdate = 0;
      ws.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          if (payload.type === 'LIVE_UPDATE') {
            const now = Date.now();
            if (now - lastUpdate > 1000) {
              setCameraStatus(payload.camera);
              if (payload.latest_detections) {
                setLatestDetections(payload.latest_detections);
              }
              setStreamError(false);
              lastUpdate = now;
            }
          }
        } catch (e) {}
      };
      ws.onclose = () => setTimeout(connectWebSocket, 3000);
    };
    connectWebSocket();

    return () => {
      if (ws) {
        if (ws.readyState === 1) ws.close();
        else ws.onopen = () => ws.close();
      }
    };
  }, []);

  return (
    <div className="space-y-6 max-w-full pb-12">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-foreground">Live Monitoring</h2>
          <p className="text-sm text-muted-foreground mt-1">Real-time ML object detection and tracking pipeline.</p>
        </div>
        <div className="flex items-center">
          <div className="flex items-center gap-2 px-3 py-1.5 bg-success/10 text-success rounded-md text-sm font-medium border border-success/20">
            <div className="w-2 h-2 rounded-full bg-success animate-pulse" />
            Active Pipeline
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 relative bg-black rounded-xl border border-border overflow-hidden min-h-[480px] flex items-center justify-center shadow-sm">
          {streamError ? (
             <div className="flex flex-col items-center justify-center text-destructive">
               <RefreshCw className="w-8 h-8 mb-4 animate-spin" />
               <p className="font-semibold text-sm">Stream Disconnected</p>
               <p className="text-xs text-muted-foreground mt-1">Check the backend inference node.</p>
             </div>
          ) : (
            <img 
              src={`${API_URL}/camera/stream`} 
              alt="Live Detection Stream" 
              className="w-full h-full object-contain"
              onError={() => setStreamError(true)}
            />
          )}
        </div>

        <div className="space-y-6">
          <div className="bg-card border border-border rounded-xl p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-4">
              <Server className="w-4 h-4 text-muted-foreground" />
              <h3 className="text-sm font-semibold text-foreground">Engine Status</h3>
            </div>
            
            <div className="space-y-3">
              <div className="flex justify-between items-center pb-3 border-b border-border">
                <span className="text-sm text-muted-foreground">Stream Target</span>
                <span className="text-sm font-medium text-success">{cameraStatus?.stream_endpoint_status || "Initializing"}</span>
              </div>
              <div className="flex justify-between items-center pb-3 border-b border-border">
                <span className="text-sm text-muted-foreground">Resolution</span>
                <span className="text-sm font-mono text-foreground">{cameraStatus?.resolution || "---"}</span>
              </div>
              <div className="flex justify-between items-center pb-3 border-b border-border">
                <span className="text-sm text-muted-foreground">Target FPS</span>
                <span className="text-sm font-mono text-foreground">{cameraStatus?.fps || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-muted-foreground">Inference Latency</span>
                <span className="text-sm font-mono text-warning">{cameraStatus?.inference_time_ms || 0} ms</span>
              </div>
            </div>
          </div>
          
          <div className="bg-card border border-border rounded-xl p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <ShieldCheck className="w-4 h-4 text-muted-foreground" />
              <h3 className="text-sm font-semibold text-foreground">Database Sync</h3>
            </div>
            <p className="text-sm text-muted-foreground leading-relaxed mb-4">
              Detections and tracking data are inserted into the core <span className="font-mono text-foreground text-xs px-1.5 py-0.5 bg-slate-800 rounded">vehicles</span> table.
            </p>
            <div className="p-3 bg-slate-900 rounded-md border border-border overflow-hidden">
              <span className="text-xs font-mono text-primary whitespace-nowrap">INSERT INTO vehicles (track_id, type...)</span>
            </div>
          </div>
        </div>
      </div>
      
      {/* Detection Result Panel */}
      <div className="bg-card border border-border rounded-xl overflow-hidden shadow-sm">
        <div className="px-5 py-4 border-b border-border bg-slate-900/40 flex items-center justify-between">
          <h3 className="text-base font-semibold text-foreground flex items-center gap-2">
            Vehicle Logs
          </h3>
          <span className="text-xs font-medium text-muted-foreground flex items-center"><div className="w-1.5 h-1.5 rounded-full bg-success mr-2"></div>Live Feed</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-muted/30 text-muted-foreground text-xs font-medium border-b border-border">
                <th className="px-5 py-3 whitespace-nowrap">Time</th>
                <th className="px-5 py-3 whitespace-nowrap">Track ID</th>
                <th className="px-5 py-3 whitespace-nowrap">Vehicle</th>
                <th className="px-5 py-3 whitespace-nowrap">Plate</th>
                <th className="px-5 py-3 whitespace-nowrap">Lane</th>
                <th className="px-5 py-3 whitespace-nowrap">Speed (km/h)</th>
                <th className="px-5 py-3 whitespace-nowrap">Toll</th>
                <th className="px-5 py-3 whitespace-nowrap">Confidence</th>
              </tr>
            </thead>
            <tbody className="text-sm">
              {latestDetections.map((det, i) => (
                <tr 
                  key={i} 
                  className="border-b border-border hover:bg-muted/20 transition-colors"
                >
                  <td className="px-5 py-3 text-muted-foreground whitespace-nowrap text-xs">{new Date(det.timestamp).toLocaleTimeString()}</td>
                  <td className="px-5 py-3 text-foreground font-mono font-medium text-xs">#{det.track_id}</td>
                  <td className="px-5 py-3 text-foreground capitalize text-sm">{det.vehicle_type}</td>
                  <td className="px-5 py-3">
                    {det.plate_number ? (
                      <span className="px-2 py-0.5 bg-slate-800 text-slate-300 border border-slate-700 rounded-md font-mono text-xs uppercase">{det.plate_number}</span>
                    ) : (
                      <span className="text-muted-foreground text-xs italic">Unknown</span>
                    )}
                  </td>
                  <td className="px-5 py-3 text-muted-foreground text-sm">L{det.lane_id}</td>
                  <td className="px-5 py-3 text-foreground font-mono text-sm">{det.speed.toFixed(1)}</td>
                  <td className="px-5 py-3">
                    <span className="text-foreground font-medium text-sm">₹{det.toll_amount || 0}</span>
                  </td>
                  <td className="px-5 py-3">
                    <div className="flex items-center gap-2">
                      <span className="text-muted-foreground font-mono text-xs w-8">{(det.confidence * 100).toFixed(0)}%</span>
                      <div className="w-12 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div className="h-full bg-primary" style={{ width: `${det.confidence * 100}%` }} />
                      </div>
                    </div>
                  </td>
                </tr>
              ))}
              {latestDetections.length === 0 && (
                <tr>
                  <td colSpan={8} className="px-5 py-8 text-center text-muted-foreground text-sm">
                    Listening for inference stream...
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
