import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Server, Cpu, HardDrive, Shield, Activity, Video } from 'lucide-react';

export default function SystemHealth() {
  const { data: health, isLoading } = useQuery({
    queryKey: ['system-health'],
    queryFn: async () => {
      const res = await api.get('/system/health');
      return res.data;
    },
    refetchInterval: 2000,
  });

  const renderProgressBar = (label: string, value: number, color: string) => (
    <div className="space-y-2">
      <div className="flex justify-between text-sm">
        <span className="text-white/80">{label}</span>
        <span className="text-white font-mono">{value?.toFixed(1) || 0}%</span>
      </div>
      <div className="h-2 w-full bg-white/10 rounded-full overflow-hidden">
        <div className={`h-full ${color}`} style={{ width: `${value || 0}%` }} />
      </div>
    </div>
  );

  const renderStatus = (label: string, status: string, Icon: any) => (
    <div className="flex items-center justify-between p-4 bg-white/5 rounded-lg border border-white/10">
      <div className="flex items-center gap-3">
        <div className="p-2 bg-primary/20 text-primary rounded-lg">
          <Icon className="w-5 h-5" />
        </div>
        <span className="text-white/90 font-medium">{label}</span>
      </div>
      <span className={`text-sm font-semibold ${status?.includes('Active') || status?.includes('Connected') ? 'text-green-400' : 'text-amber-400'}`}>
        {status || "Unknown"}
      </span>
    </div>
  );

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      <div className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2 tracking-tight">System Health</h2>
          <p className="text-white/60">Module functionality and hardware overview.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90">Hardware Resources</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {renderProgressBar('CPU Usage', health?.cpu_usage, 'bg-blue-500')}
            {renderProgressBar('RAM Usage', health?.ram_usage, 'bg-indigo-500')}
            {renderProgressBar('Disk Usage', health?.disk_usage, 'bg-purple-500')}
            <div className="pt-4 mt-4 border-t border-white/10 flex justify-between text-sm">
              <span className="text-white/60">Inference Latency</span>
              <span className="text-white font-mono">{health?.prediction_latency_ms} ms</span>
            </div>
          </CardContent>
        </Card>

        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90">Service Status</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {renderStatus('Database', health?.database_status, HardDrive)}
            {renderStatus('Live Camera Stream', health?.camera_status?.status === 'running' ? 'Connected' : 'Disconnected', Video)}
            {renderStatus('YOLO Vision Pipeline', health?.yolo_status, Activity)}
            {renderStatus('ANN Predictor', health?.ann_status, Server)}
            {renderStatus('XGBoost Regressor', health?.xgboost_status, Shield)}
          </CardContent>
        </Card>
      </div>
    </motion.div>
  );
}
