import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Activity, Camera, Cpu, Wifi, AlertTriangle, Cpu as CpuIcon, Zap } from 'lucide-react';

export default function CameraDiagnostics() {
  const { data: diag, isLoading } = useQuery({
    queryKey: ['camera-diagnostics'],
    queryFn: async () => {
      const res = await api.get('/camera/diagnostics');
      return res.data;
    },
    refetchInterval: 2000,
  });

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      <div className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2 tracking-tight">Camera Diagnostics</h2>
          <p className="text-white/60">Real-time pipeline metrics and debugging.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90 flex items-center gap-2">
              <Camera className="w-5 h-5 text-primary" /> Camera Engine
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Status</span>
              <span className={`font-medium ${diag?.camera_open ? 'text-green-400' : 'text-red-400'}`}>
                {diag?.camera_open ? 'Running' : 'Stopped'}
              </span>
            </div>
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Resolution</span>
              <span className="text-white/90 font-mono text-sm">{diag?.resolution || '---'}</span>
            </div>
            <div className="flex justify-between items-center pb-2">
              <span className="text-white/60 text-sm">Hardware FPS</span>
              <span className="text-white/90 font-mono text-sm">{diag?.fps ? diag.fps.toFixed(2) : '0'}</span>
            </div>
          </CardContent>
        </Card>

        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90 flex items-center gap-2">
              <Activity className="w-5 h-5 text-purple-400" /> Pipeline Throughput
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Frames Received</span>
              <span className="text-white/90 font-mono text-sm">{diag?.frames_received?.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Frames Sent (HTTP)</span>
              <span className="text-white/90 font-mono text-sm">{diag?.frames_sent?.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center pb-2">
              <span className="text-white/60 text-sm">Loss Rate</span>
              <span className="text-amber-400 font-mono text-sm">
                {diag && diag.frames_received > 0 
                  ? `${(100 - (diag.frames_sent / diag.frames_received) * 100).toFixed(1)}%` 
                  : '0%'}
              </span>
            </div>
          </CardContent>
        </Card>

        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90 flex items-center gap-2">
              <CpuIcon className="w-5 h-5 text-indigo-400" /> Inference Engine
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Hardware Mode</span>
              <span className="text-indigo-400 font-bold text-sm bg-indigo-500/20 px-2 py-1 rounded">
                {diag?.hardware_mode || 'Unknown'}
              </span>
            </div>
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Inference FPS</span>
              <span className="text-white/90 font-mono text-sm">{diag?.inference_fps ? diag.inference_fps.toFixed(2) : '0'}</span>
            </div>
            <div className="flex justify-between items-center pb-2">
              <span className="text-white/60 text-sm">YOLO Latency</span>
              <span className="text-white/90 font-mono text-sm">{diag?.inference_time_ms ? `${diag.inference_time_ms.toFixed(1)} ms` : '0 ms'}</span>
            </div>
          </CardContent>
        </Card>

        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90 flex items-center gap-2">
              <Wifi className="w-5 h-5 text-blue-400" /> Connection States
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Backend Engine</span>
              <span className={`text-xs px-2 py-1 rounded ${
                diag?.backend_status === 'Connected' ? 'bg-green-500/20 text-green-400' : 'bg-amber-500/20 text-amber-400'
              }`}>
                {diag?.backend_status || 'Unknown'}
              </span>
            </div>
            <div className="flex justify-between items-center border-b border-white/10 pb-2">
              <span className="text-white/60 text-sm">Frontend Feed</span>
              <span className={`text-xs px-2 py-1 rounded ${
                diag?.frontend_status === 'Connected' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
              }`}>
                {diag?.frontend_status || 'Unknown'}
              </span>
            </div>
            <div className="flex flex-col gap-1 pb-2">
              <span className="text-white/60 text-sm">Stream Endpoint Status</span>
              <span className="text-white/80 font-mono text-xs break-all bg-black/30 p-2 rounded">
                {diag?.stream_endpoint_status || 'N/A'}
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
      
      {diag?.backend_status !== 'Connected' && !isLoading && (
        <Card className="bg-red-500/10 border-red-500/30">
          <CardContent className="flex items-start gap-4 p-6">
            <AlertTriangle className="w-8 h-8 text-red-400 shrink-0" />
            <div>
              <h3 className="text-red-400 font-bold text-lg mb-1">Critical Camera Failure</h3>
              <p className="text-red-200 text-sm">
                The video stream pipeline has failed. The stream handler is yielding diagnostic placeholder frames to prevent frontend timeouts.
                Verify physical camera connection, or ensure the fallback video file `test_traffic.mp4` exists in the backend datasets folder.
              </p>
            </div>
          </CardContent>
        </Card>
      )}
    </motion.div>
  );
}
