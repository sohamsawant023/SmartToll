import React, { useState, useEffect } from 'react';
import { Bell, Search, User, Play, Square, Loader2, Camera } from 'lucide-react';
import { motion } from 'framer-motion';
import { api } from '../../lib/api';

export default function Header() {
  const [cameraStatus, setCameraStatus] = useState<'running' | 'stopped' | 'loading'>('loading');

  useEffect(() => {
    fetchCameraStatus();
    const interval = setInterval(fetchCameraStatus, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchCameraStatus = async () => {
    try {
      const res = await api.get('/camera/status');
      setCameraStatus(res.data.status);
    } catch (e) {
      console.error(e);
    }
  };

  const toggleCamera = async () => {
    const prev = cameraStatus;
    setCameraStatus('loading');
    try {
      if (prev === 'running') {
        await api.post('/camera/stop');
        setCameraStatus('stopped');
      } else {
        await api.post('/camera/start');
        setCameraStatus('running');
      }
    } catch (e) {
      console.error(e);
      setCameraStatus(prev); // Revert on failure
    }
  };

  return (
    <header className="h-16 glass-panel border-b-0 border-white/5 flex items-center justify-between px-6 z-10 sticky top-0 shadow-sm backdrop-blur-xl">
      <div className="flex items-center gap-4">
        {/* Camera Toggle Button */}
        <button 
          onClick={toggleCamera}
          disabled={cameraStatus === 'loading'}
          className={`flex items-center gap-2 px-3 py-1.5 rounded-md text-sm font-medium transition-colors border shadow-sm ${
            cameraStatus === 'running' 
              ? 'bg-destructive/10 text-destructive border-destructive/20 hover:bg-destructive/20' 
              : cameraStatus === 'loading'
                ? 'bg-slate-800 text-slate-400 border-slate-700 cursor-not-allowed'
                : 'bg-primary/10 text-primary border-primary/20 hover:bg-primary/20'
          }`}
        >
          {cameraStatus === 'loading' ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : cameraStatus === 'running' ? (
            <Square className="w-4 h-4 fill-current" />
          ) : (
            <Play className="w-4 h-4 fill-current" />
          )}
          {cameraStatus === 'loading' ? 'Processing...' : cameraStatus === 'running' ? 'Stop Camera' : 'Start Camera'}
        </button>
      </div>

      <div className="flex items-center gap-4">
        <button className="relative p-2 rounded-full hover:bg-white/10 transition-colors text-slate-400 hover:text-white">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1.5 right-1.5 w-2.5 h-2.5 bg-destructive rounded-full border-2 border-[#0a0a0b] shadow-[0_0_8px_rgba(239,68,68,0.8)]"></span>
        </button>
        <div className="h-8 w-[1px] bg-white/10"></div>
        <div className="flex items-center gap-3 cursor-pointer group">
          <div className="text-right hidden md:block">
            <p className="text-sm font-semibold text-white group-hover:text-primary transition-colors">Admin User</p>
            <p className="text-xs text-slate-400">NHAI Operator</p>
          </div>
          <div className="w-9 h-9 rounded-full bg-gradient-to-tr from-primary to-purple-600 flex items-center justify-center border border-white/10 shadow-[0_0_15px_rgba(37,99,235,0.4)]">
            <User className="w-4 h-4 text-white" />
          </div>
        </div>
      </div>
    </header>
  );
}
