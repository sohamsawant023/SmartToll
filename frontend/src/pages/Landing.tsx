import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { 
  Camera, Zap, BarChart3, ShieldCheck, ChevronRight, Play, CheckCircle2, 
  Car, Activity, Cpu, Database, Eye, Map, Server, Code, LayoutDashboard 
} from 'lucide-react';

export default function Landing() {
  const navigate = useNavigate();
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 50);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <div className="min-h-screen bg-[#0B0F19] text-[#94A3B8] font-sans selection:bg-[#4ADE80]/30 overflow-x-hidden">
      
      {/* Top Navigation */}
      <nav className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${scrolled ? 'bg-[#0B0F19]/40 backdrop-blur-xl border-b border-white/10 py-4 shadow-[0_4px_30px_rgba(0,0,0,0.1)]' : 'bg-transparent py-6'}`}>
        <div className="max-w-7xl mx-auto px-6 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-[#4ADE80] rounded flex items-center justify-center">
              <Camera className="text-[#0B0F19] w-5 h-5" />
            </div>
            <span className="text-xl font-bold text-white tracking-tight font-['Plus_Jakarta_Sans']">SmartToll AI</span>
          </div>
          
          <div className="hidden md:flex items-center gap-8 text-sm font-medium">
            <a href="#" className="text-white">Home</a>
            <a href="#features" className="hover:text-white transition-colors">Features</a>
            <a href="#technology" className="hover:text-white transition-colors">Technology</a>
            <a href="#analytics" className="hover:text-white transition-colors">Analytics</a>
            <a href="#" className="hover:text-white transition-colors">Contact</a>
            <a href="#" className="hover:text-white transition-colors">GitHub</a>
          </div>

          <div className="flex items-center gap-4">
            <button onClick={() => navigate('/dashboard')} className="text-sm font-medium hover:text-white transition-colors">
              Login
            </button>
            <button onClick={() => navigate('/dashboard')} className="px-5 py-2.5 bg-[#4ADE80] hover:bg-[#22C55E] text-[#0B0F19] rounded-lg text-sm font-semibold transition-all">
              Get Started
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section (RetinaCare Style Layout) */}
      <section className="relative pt-32 pb-20 lg:pt-40 lg:pb-32 px-6 max-w-[1400px] mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center min-h-[90vh]">
        
        {/* Left Column */}
        <div className="flex flex-col items-start text-left z-10">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-emerald-950/40 border border-emerald-900/50 text-emerald-400 text-[11px] font-bold mb-8 tracking-[0.2em] uppercase font-['IBM_Plex_Mono']"
          >
            <Activity className="w-3.5 h-3.5" />
            INTELLIGENT TOLL SUPPORT SYSTEM • ITSS-V2.0
          </motion.div>

          <motion.h1 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            className="text-5xl md:text-6xl lg:text-7xl font-extrabold tracking-tight text-white mb-6 leading-[1.1] font-['Plus_Jakarta_Sans']"
          >
            AI-Powered Smart <br />
            Toll Management <br />
            <span className="text-emerald-400">
              for Smarter Highways
            </span>
          </motion.h1>

          <motion.p 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="text-lg text-[#94A3B8] max-w-xl mb-10 leading-relaxed font-['Inter']"
          >
            Real-time vehicle detection, automatic toll calculation, traffic congestion analysis, AI-powered analytics, ANPR, and intelligent traffic management using YOLO.
          </motion.p>

          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
            className="flex flex-col sm:flex-row items-center gap-4 mb-20"
          >
            <button onClick={() => navigate('/camera')} className="group flex items-center gap-2 px-8 py-4 bg-emerald-500 hover:bg-emerald-400 rounded-full font-bold text-[#0a1913] transition-all font-['Inter'] shadow-[0_0_20px_rgba(52,211,153,0.3)]">
              Start Screening
              <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </button>
            <button onClick={() => navigate('/dashboard')} className="px-8 py-4 bg-transparent hover:bg-white/5 rounded-full font-semibold text-white transition-all border border-white/10 font-['Inter']">
              Explore Platform
            </button>
          </motion.div>

          {/* Stats Row */}
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.4 }}
            className="grid grid-cols-4 gap-8 w-full border-t border-white/10 pt-8"
          >
            <div>
              <div className="text-3xl font-bold text-white mb-1 font-['Plus_Jakarta_Sans']">99.2%</div>
              <div className="text-xs text-slate-400 flex items-center gap-1.5 font-['Inter']"><Eye className="w-3.5 h-3.5 text-emerald-500" /> Model Accuracy</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white mb-1 font-['Plus_Jakarta_Sans']">1M+</div>
              <div className="text-xs text-slate-400 flex items-center gap-1.5 font-['Inter']"><BarChart3 className="w-3.5 h-3.5 text-emerald-500" /> Vehicles Scanned</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white mb-1 font-['Plus_Jakarta_Sans']">6</div>
              <div className="text-xs text-slate-400 flex items-center gap-1.5 font-['Inter']"><Activity className="w-3.5 h-3.5 text-emerald-500" /> Vehicle Classes</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-white mb-1 font-['Plus_Jakarta_Sans']">&lt; 10</div>
              <div className="text-xs text-slate-400 flex items-center gap-1.5 font-['Inter']"><Cpu className="w-3.5 h-3.5 text-emerald-500" /> ms Inference</div>
            </div>
          </motion.div>
        </div>

        {/* Right Column - Replaced 3D Model with Dashboard Graphic */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="relative h-full min-h-[500px] flex items-center justify-center w-full"
        >
          {/* Main Card Background */}
          <div className="relative w-full max-w-[550px] aspect-square rounded-[40px] bg-white/5 backdrop-blur-2xl border border-white/10 flex flex-col items-center justify-center shadow-[0_8px_32px_rgba(0,0,0,0.37)] overflow-hidden group">
            
            {/* Grid background inside viz */}
            <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:40px_40px] pointer-events-none" />

            {/* Glowing Rings (Replaces 3D eyeball) */}
            <div className="absolute inset-0 flex items-center justify-center opacity-40">
              <div className="w-[300px] h-[300px] rounded-full border border-dashed border-emerald-500/50 animate-[spin_30s_linear_infinite]" />
              <div className="absolute w-[350px] h-[350px] rounded-full border border-emerald-500/10" />
            </div>

            {/* Central Graphic */}
            <div className="relative z-10 w-32 h-32 rounded-3xl bg-gradient-to-br from-[#1A2230] to-[#0B0F19] border border-[#2A3648] shadow-[0_0_50px_rgba(52,211,153,0.15)] flex items-center justify-center overflow-hidden">
                <div className="absolute inset-0 bg-emerald-500/10 animate-pulse" />
                <Camera className="w-12 h-12 text-emerald-400" />
            </div>

            {/* Floating button */}
            <div className="absolute bottom-10 left-1/2 -translate-x-1/2">
              <button onClick={() => navigate('/camera')} className="flex items-center gap-2 px-6 py-2.5 bg-emerald-500/20 border border-emerald-500/50 rounded-full text-emerald-400 text-sm font-semibold shadow-[0_0_20px_rgba(52,211,153,0.2)] hover:bg-emerald-500/30 transition-colors font-['Inter']">
                <Activity className="w-4 h-4" />
                SCAN LIVE TRAFFIC
              </button>
            </div>
          </div>
        </motion.div>
      </section>

    </div>
  );
}
