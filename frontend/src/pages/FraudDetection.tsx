import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion, AnimatePresence } from 'framer-motion';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ShieldAlert, AlertOctagon, CheckCircle2, Search, ShieldCheck } from 'lucide-react';

export default function FraudDetection() {
  const { data: liveData, isLoading } = useQuery({
    queryKey: ['fraud-live'],
    queryFn: async () => {
      const res = await api.get('/fraud/live');
      return res.data;
    },
    refetchInterval: 3000,
  });

  const alerts = liveData?.alerts || [];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6 pb-10"
    >
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
        <div>
          <h2 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-400 mb-2 tracking-tight">Fraud Detection Engine</h2>
          <p className="text-slate-400">Identify toll evasion, mismatched vehicle classes, and spoofed plates.</p>
        </div>
        <div className="flex items-center gap-2 bg-card/80 backdrop-blur-md px-4 py-2 rounded-xl border border-border shadow-sm">
          <ShieldAlert className="w-4 h-4 text-red-500" />
          <span className="text-sm font-semibold text-slate-200">Security Active</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="col-span-1 lg:col-span-2 bg-card border-border shadow-xl rounded-2xl overflow-hidden relative">
          <div className="absolute top-0 right-0 w-64 h-64 bg-red-500/5 blur-[80px] rounded-full pointer-events-none" />
          <CardHeader className="border-b border-border/50 bg-background/50 backdrop-blur-sm pb-4">
            <CardTitle className="text-white font-semibold flex items-center gap-2">
              <AlertOctagon className="w-5 h-5 text-red-500" />
              Live Anomaly Feed
            </CardTitle>
          </CardHeader>
          <CardContent className="pt-6 h-[600px] overflow-hidden flex flex-col">
            <div className="space-y-4 overflow-y-auto pr-4 scrollbar-hide flex-1">
              <AnimatePresence mode="popLayout">
                {alerts.length > 0 ? alerts.map((anomaly: any, idx: number) => (
                  <motion.div 
                    layout
                    initial={{ opacity: 0, scale: 0.95, y: -20 }}
                    animate={{ opacity: 1, scale: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                    transition={{ duration: 0.3, delay: idx * 0.05 }}
                    key={anomaly.id} 
                    className={`p-5 rounded-2xl border relative overflow-hidden group shadow-md transition-all hover:shadow-lg ${anomaly.severity === 'Critical' ? 'bg-red-500/10 border-red-500/30' : 'bg-amber-500/10 border-amber-500/30'}`}
                  >
                    <div className="flex items-start gap-5 relative z-10">
                      <div className={`w-12 h-12 rounded-full flex items-center justify-center shrink-0 ${anomaly.severity === 'Critical' ? 'bg-red-500/20 text-red-400' : 'bg-amber-500/20 text-amber-400'}`}>
                        <AlertOctagon className="w-6 h-6" />
                      </div>
                      <div className="flex-1">
                        <div className="flex justify-between items-start mb-2">
                          <h4 className="text-white font-bold tracking-wide flex items-center gap-3">
                            Alert #{String(anomaly.id).slice(0, 8)}
                            <span className={`text-[10px] uppercase font-bold tracking-wider px-2.5 py-0.5 rounded-full ${anomaly.severity === 'Critical' ? 'bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.5)] text-white' : 'bg-amber-500 shadow-[0_0_8px_rgba(245,158,11,0.5)] text-white'}`}>
                              {anomaly.severity}
                            </span>
                          </h4>
                          <span className="text-slate-400 text-xs font-mono">{new Date(anomaly.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <p className="text-slate-300 text-sm leading-relaxed mb-3">{anomaly.description}</p>
                        <div className="flex items-center gap-3">
                          <button className="text-xs px-3 py-1.5 bg-background/50 hover:bg-background border border-border rounded-md text-white transition-colors">
                            Investigate
                          </button>
                          <button className="text-xs px-3 py-1.5 bg-background/50 hover:bg-background border border-border rounded-md text-slate-400 hover:text-white transition-colors">
                            Dismiss
                          </button>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )) : (
                  <div className="flex flex-col items-center justify-center h-full text-slate-500">
                    <ShieldCheck className="w-16 h-16 text-success/20 mb-4" />
                    <p className="text-lg font-medium text-slate-300">No active anomalies</p>
                    <p className="text-sm">The system is secure and monitoring.</p>
                  </div>
                )}
              </AnimatePresence>
            </div>
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card className="bg-card border-border shadow-xl rounded-2xl overflow-hidden relative">
            <div className="absolute top-0 right-0 w-32 h-32 bg-primary/10 blur-[50px] rounded-full pointer-events-none" />
            <CardHeader className="border-b border-border/50 bg-background/50 backdrop-blur-sm pb-4">
              <CardTitle className="text-white font-semibold">Engine Status</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6 pt-6">
              <div className="text-center p-8 bg-gradient-to-b from-success/20 to-card border border-success/20 rounded-2xl relative overflow-hidden shadow-inner">
                 <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(34,197,94,0.1)_0%,transparent_70%)] pointer-events-none" />
                 <motion.div 
                   animate={{ scale: [1, 1.05, 1] }}
                   transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                   className="w-20 h-20 rounded-full bg-success/20 flex items-center justify-center mx-auto mb-4 border border-success/30 shadow-[0_0_20px_rgba(34,197,94,0.3)]"
                 >
                   <CheckCircle2 className="w-10 h-10 text-success drop-shadow-[0_0_5px_rgba(34,197,94,0.8)]" />
                 </motion.div>
                 <h3 className="text-white font-bold text-xl mb-1">Active Monitoring</h3>
                 <p className="text-slate-400 text-sm">Deep learning vision analysis running on all lanes.</p>
              </div>
              
              <div className="p-5 bg-background/80 backdrop-blur-md border border-border rounded-xl space-y-3 shadow-sm">
                 <div className="flex justify-between items-center text-sm">
                   <span className="text-slate-400 font-medium">Engine State</span>
                   {isLoading ? (
                     <div className="w-20 h-4 bg-slate-800 rounded animate-pulse"></div>
                   ) : (
                     <span className="text-success font-bold flex items-center gap-1.5"><span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse" /> Online</span>
                   )}
                 </div>
                 <div className="flex justify-between items-center text-sm">
                   <span className="text-slate-400 font-medium">Rules Set</span>
                   <span className="text-white font-bold">Strict (Enterprise)</span>
                 </div>
                 <div className="flex justify-between items-center text-sm">
                   <span className="text-slate-400 font-medium">Detection Types</span>
                   <span className="text-white font-bold">Class Mismatch, No Tag</span>
                 </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </motion.div>
  );
}
