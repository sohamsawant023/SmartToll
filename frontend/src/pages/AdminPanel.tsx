import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { motion } from 'framer-motion';
import { Shield, Settings, Database, Activity } from 'lucide-react';

export default function AdminPanel() {
  const { data: fastags, isLoading: fastagsLoading } = useQuery({
    queryKey: ['admin-fastags'],
    queryFn: async () => {
      const res = await api.get('/admin/fastag');
      return res.data;
    },
    refetchInterval: 10000,
  });

  const { data: plates } = useQuery({
    queryKey: ['admin-plates'],
    queryFn: async () => {
      const res = await api.get('/admin/plates');
      return res.data;
    },
    refetchInterval: 10000,
  });

  return (
    <div className="space-y-6 max-w-full pb-12">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-semibold tracking-tight text-foreground">Admin Portal</h2>
          <p className="text-sm text-muted-foreground mt-1">System management and database oversight.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="h-96 overflow-hidden flex flex-col bg-card border-border shadow-sm">
          <CardHeader className="pb-4">
            <CardTitle className="text-base font-semibold text-foreground flex items-center gap-2">
              <Database className="w-4 h-4 text-muted-foreground" /> Fastag Database
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-y-auto p-0">
            {fastagsLoading ? <div className="p-6 text-sm text-muted-foreground">Loading records...</div> : (
              <table className="w-full text-left border-collapse">
                <thead className="text-xs font-medium text-muted-foreground bg-muted/30 border-y border-border">
                  <tr>
                    <th className="px-5 py-3 whitespace-nowrap">ID</th>
                    <th className="px-5 py-3 whitespace-nowrap">Plate</th>
                    <th className="px-5 py-3 whitespace-nowrap">Owner</th>
                    <th className="px-5 py-3 whitespace-nowrap">Balance</th>
                    <th className="px-5 py-3 whitespace-nowrap">Status</th>
                  </tr>
                </thead>
                <tbody className="text-sm">
                  {fastags?.map((f: any) => (
                    <tr key={f.id} className="border-b border-border hover:bg-muted/20 transition-colors">
                      <td className="px-5 py-3 font-mono text-xs text-muted-foreground">{f.fastag_id}</td>
                      <td className="px-5 py-3 font-mono font-medium text-foreground text-sm uppercase">{f.plate_number}</td>
                      <td className="px-5 py-3 text-foreground">{f.owner_name}</td>
                      <td className="px-5 py-3 text-foreground font-medium">₹{f.balance}</td>
                      <td className="px-5 py-3">
                        <span className={`inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium ${f.status === 'Active' ? 'bg-success/10 text-success border border-success/20' : 'bg-destructive/10 text-destructive border border-destructive/20'}`}>
                          {f.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>

        <Card className="h-96 overflow-hidden flex flex-col bg-card border-border shadow-sm">
          <CardHeader className="pb-4">
            <CardTitle className="text-base font-semibold text-foreground flex items-center gap-2">
              <Activity className="w-4 h-4 text-muted-foreground" /> ANPR Detections (Plates)
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-y-auto p-0">
            <table className="w-full text-left border-collapse">
              <thead className="text-xs font-medium text-muted-foreground bg-muted/30 border-y border-border">
                <tr>
                  <th className="px-5 py-3 whitespace-nowrap">Time</th>
                  <th className="px-5 py-3 whitespace-nowrap">Plate Number</th>
                  <th className="px-5 py-3 whitespace-nowrap">Conf</th>
                  <th className="px-5 py-3 whitespace-nowrap">Type</th>
                </tr>
              </thead>
              <tbody className="text-sm">
                {plates?.map((p: any) => (
                  <tr key={p.id} className="border-b border-border hover:bg-muted/20 transition-colors">
                    <td className="px-5 py-3 text-muted-foreground text-xs">{p.timestamp}</td>
                    <td className="px-5 py-3 font-mono font-medium text-foreground text-sm uppercase">{p.plate_number}</td>
                    <td className="px-5 py-3">
                      <div className="flex items-center gap-2">
                        <span className="text-muted-foreground font-mono text-xs w-8">{(p.confidence * 100).toFixed(0)}%</span>
                      </div>
                    </td>
                    <td className="px-5 py-3 text-foreground capitalize">{p.vehicle_type}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
