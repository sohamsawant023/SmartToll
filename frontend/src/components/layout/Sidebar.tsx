import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Camera, Database, BarChart3, IndianRupee, Brain, ShieldAlert, Activity, Settings, CheckCircle2, Map, Car, FileText } from 'lucide-react';

const navItems = [
  { icon: LayoutDashboard, label: 'Dashboard', path: '/dashboard' },
  { icon: Camera, label: 'Live Camera', path: '/camera' },
  { icon: BarChart3, label: 'Traffic Analytics', path: '/traffic' },
  { icon: IndianRupee, label: 'Revenue', path: '/revenue' },
  { icon: Activity, label: 'Congestion', path: '/congestion' },
  { icon: Map, label: 'Heatmap', path: '/heatmap' },
  { icon: Car, label: 'Vehicles', path: '/vehicles' },
  { icon: Brain, label: 'Predictions', path: '/recommendations' },
  { icon: FileText, label: 'Reports', path: '/reports' },
  { icon: Database, label: 'Dataset Upload', path: '/dataset' },
  { icon: Settings, label: 'Settings', path: '/settings' },
];

export default function Sidebar() {
  return (
    <aside className="w-64 glass-panel border-r-0 border-white/5 flex flex-col h-full text-slate-300 shadow-xl z-20">
      <div className="p-6">
        <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-3">
          <div className="p-1.5 rounded-lg bg-primary/20 border border-primary/30 shadow-[0_0_15px_rgba(37,99,235,0.3)]">
            <Activity className="h-5 w-5 text-primary" />
          </div>
          SmartToll AI
        </h1>
      </div>

      <nav className="flex-1 px-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-300 relative group ${
                isActive 
                  ? 'text-white' 
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`
            }
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <div className="absolute inset-0 bg-gradient-to-r from-primary/20 to-transparent rounded-lg border-l-2 border-primary" />
                )}
                <item.icon className={`w-4 h-4 relative z-10 ${isActive ? 'text-primary' : 'group-hover:text-primary transition-colors'}`} />
                <span className="relative z-10">{item.label}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 mt-auto">
        <div className="glass-card rounded-lg p-4 glow-border">
          <div className="flex items-start gap-3">
            <div className="mt-0.5 shrink-0 relative">
              <CheckCircle2 className="w-4 h-4 text-success relative z-10" />
              <div className="absolute inset-0 bg-success/50 blur-sm rounded-full" />
            </div>
            <div>
              <h4 className="text-sm font-semibold text-white mb-1">System Active</h4>
              <p className="text-xs text-slate-400 leading-relaxed">
                All monitoring nodes and ANPR cameras are operational.
              </p>
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
}
