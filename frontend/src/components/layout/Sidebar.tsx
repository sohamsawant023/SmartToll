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
    <aside className="w-64 bg-[#0f172a] border-r border-[#1e293b] flex flex-col h-full text-slate-300 shadow-sm">
      <div className="p-6">
        <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
          <Activity className="h-5 w-5 text-primary" />
          SmartToll AI
        </h1>
      </div>

      <nav className="flex-1 px-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                isActive 
                  ? 'bg-primary text-white shadow-sm' 
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`
            }
          >
            <item.icon className="w-4 h-4" />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 mt-auto">
        <div className="bg-slate-800/50 rounded-md p-4 border border-slate-700/50">
          <div className="flex items-start gap-3">
            <CheckCircle2 className="w-4 h-4 text-success mt-0.5 shrink-0" />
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
