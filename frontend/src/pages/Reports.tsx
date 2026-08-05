import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { FileText, Download, Calendar } from 'lucide-react';

export default function Reports() {
  const [reportType, setReportType] = useState('daily');

  const { data: report, isLoading } = useQuery({
    queryKey: ['report', reportType],
    queryFn: async () => {
      const res = await api.get(`/reports/${reportType}`);
      return res.data;
    },
    refetchInterval: 60000,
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
          <h2 className="text-3xl font-bold text-white mb-2 tracking-tight">Reports & Export</h2>
          <p className="text-white/60">Generate and download compliance and analytics reports.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="enterprise-card">
          <CardHeader>
            <CardTitle className="text-white/90">Report Parameters</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
             {['daily', 'weekly', 'monthly'].map(type => (
               <button 
                 key={type}
                 onClick={() => setReportType(type)}
                 className={`w-full flex items-center justify-between p-4 rounded-xl border transition-all ${
                   reportType === type 
                     ? 'bg-primary/20 border-primary shadow-[0_0_15px_rgba(var(--primary),0.3)]' 
                     : 'bg-white/5 border-white/10 hover:border-primary/50'
                 }`}
               >
                 <span className="text-white font-medium capitalize">{type} Report</span>
                 <Calendar className={`w-5 h-5 ${reportType === type ? 'text-primary' : 'text-white/40'}`} />
               </button>
             ))}
          </CardContent>
        </Card>

        <Card className="enterprise-card lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-white/90 capitalize">{reportType} Report Status</CardTitle>
          </CardHeader>
          <CardContent className="h-[300px] flex flex-col justify-center items-center text-center space-y-6">
             {isLoading ? (
               <div className="animate-pulse space-y-4 w-full max-w-md mx-auto">
                 <div className="h-4 bg-white/10 rounded w-3/4 mx-auto"></div>
                 <div className="h-12 bg-white/5 rounded w-full"></div>
               </div>
             ) : (
               <>
                 <div className="w-20 h-20 bg-primary/20 rounded-full flex items-center justify-center mb-4">
                   <FileText className="w-10 h-10 text-primary" />
                 </div>
                 <div>
                   <h3 className="text-xl font-bold text-white mb-2">{report?.status || 'Report Ready'}</h3>
                   <p className="text-white/60">The requested report has been compiled and is ready for download.</p>
                   {report?.report_path && (
                     <p className="text-xs text-white/40 mt-2 font-mono">{report.report_path}</p>
                   )}
                 </div>
                 
                 <button className="flex items-center gap-2 px-6 py-3 bg-primary text-primary-foreground rounded-xl font-semibold hover:bg-primary/90 transition-colors shadow-lg hover:shadow-primary/25">
                   <Download className="w-5 h-5" /> Download PDF
                 </button>
               </>
             )}
          </CardContent>
        </Card>
      </div>
    </motion.div>
  );
}
