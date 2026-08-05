import os

# Define the base directory for frontend src
src_dir = r"c:\Users\soham_aabvptv\Desktop\MegaProject\frontend\src"

# File contents to write
files = {
    "index.css": """@import "tailwindcss";
@config "../tailwind.config.js";

@layer base {
  :root {
    --background: 222.2 84% 4.9%;
    --foreground: 210 40% 98%;

    --card: 222.2 84% 4.9%;
    --card-foreground: 210 40% 98%;

    --popover: 222.2 84% 4.9%;
    --popover-foreground: 210 40% 98%;

    --primary: 217.2 91.2% 59.8%;
    --primary-foreground: 222.2 47.4% 11.2%;

    --secondary: 217.2 32.6% 17.5%;
    --secondary-foreground: 210 40% 98%;

    --muted: 217.2 32.6% 17.5%;
    --muted-foreground: 215 20.2% 65.1%;

    --accent: 217.2 32.6% 17.5%;
    --accent-foreground: 210 40% 98%;

    --destructive: 0 62.8% 30.6%;
    --destructive-foreground: 210 40% 98%;

    --success: 142.1 70.6% 45.3%;
    --success-foreground: 210 40% 98%;

    --warning: 37.7 92.1% 50.2%;
    --warning-foreground: 210 40% 98%;

    --border: 217.2 32.6% 17.5%;
    --input: 217.2 32.6% 17.5%;
    --ring: 224.3 76.3% 48%;

    --radius: 0.5rem;
  }
}

@layer base {
  * {
    border-color: hsl(var(--border));
  }
  body {
    background-color: hsl(var(--background));
    color: hsl(var(--foreground));
    font-family: 'Inter', sans-serif;
    min-height: 100vh;
  }
}

@layer utilities {
  .enterprise-card {
    background-color: hsl(var(--card));
    border-color: hsl(var(--border));
    border-width: 1px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    border-radius: var(--radius);
    transition-property: color, background-color, border-color, text-decoration-color, fill, stroke;
    transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
    transition-duration: 150ms;
  }
}
""",
    "App.tsx": """import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Sidebar from './components/layout/Sidebar';
import Header from './components/layout/Header';

import Dashboard from './pages/Dashboard';
import LiveCamera from './pages/LiveCamera';
import TrafficAnalytics from './pages/TrafficAnalytics';
import RevenueAnalytics from './pages/RevenueAnalytics';
import CongestionMonitoring from './pages/CongestionMonitoring';
import FraudDetection from './pages/FraudDetection';
import AIRecommendations from './pages/AIRecommendations';
import TrafficControl from './pages/TrafficControl';
import Reports from './pages/Reports';
import SystemHealth from './pages/SystemHealth';
import Settings from './pages/Settings';
import CameraDiagnostics from './pages/CameraDiagnostics';
import DatasetDemo from './pages/DatasetDemo';
import AdminPanel from './pages/AdminPanel';

const queryClient = new QueryClient();

function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex h-screen overflow-hidden bg-background">
      <Sidebar />
      <div className="flex flex-col flex-1 w-full overflow-hidden">
        <Header />
        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-[#0a0a0a] p-6 text-foreground">
          <div className="mx-auto max-w-7xl">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/traffic-control" element={<TrafficControl />} />
            <Route path="/camera" element={<LiveCamera />} />
            <Route path="/traffic" element={<TrafficAnalytics />} />
            <Route path="/revenue" element={<RevenueAnalytics />} />
            <Route path="/congestion" element={<CongestionMonitoring />} />
            <Route path="/fraud" element={<FraudDetection />} />
            <Route path="/recommendations" element={<AIRecommendations />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/health" element={<SystemHealth />} />
            <Route path="/diagnostics" element={<CameraDiagnostics />} />
            <Route path="/demo" element={<DatasetDemo />} />
            <Route path="/admin" element={<AdminPanel />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
""",
    "components/layout/Sidebar.tsx": """import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Camera, Database, BarChart3, IndianRupee, Brain, ShieldAlert, Activity, Settings, CheckCircle2 } from 'lucide-react';

const navItems = [
  { icon: LayoutDashboard, label: 'Dashboard', path: '/dashboard' },
  { icon: Camera, label: 'Live Camera', path: '/camera' },
  { icon: Database, label: 'Dataset', path: '/demo' },
  { icon: BarChart3, label: 'Analytics', path: '/traffic' },
  { icon: IndianRupee, label: 'Revenue', path: '/revenue' },
  { icon: Brain, label: 'Prediction & AI', path: '/recommendations' },
];

export default function Sidebar() {
  return (
    <aside className="w-64 bg-[#111111] border-r border-[#222] flex flex-col h-full text-zinc-300">
      <div className="p-6">
        <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
          <Activity className="h-6 w-6 text-primary" />
          SmartToll AI
        </h1>
      </div>

      <nav className="flex-1 px-4 space-y-2 overflow-y-auto">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive 
                  ? 'bg-zinc-800 text-white' 
                  : 'text-zinc-400 hover:text-white hover:bg-zinc-800/50'
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 mt-auto">
        <div className="bg-zinc-900 rounded-lg p-4 border border-zinc-800 shadow-inner">
          <div className="flex items-start gap-3">
            <CheckCircle2 className="w-5 h-5 text-green-500 mt-0.5 shrink-0" />
            <div>
              <h4 className="text-sm font-semibold text-white mb-1">FASTag Difference</h4>
              <p className="text-xs text-zinc-400 leading-relaxed">
                SmartToll AI provides advanced Vehicle Detection, Traffic Analytics, and Congestion Monitoring to supercharge toll operations.
              </p>
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
}
""",
    "pages/Dashboard.tsx": """import React from 'react';
import { motion } from 'framer-motion';
import { IndianRupee, Car, Activity, Timer, AlertTriangle, BrainCircuit, Zap } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';

// Dummy API hook
const useDashboardData = () => {
  return useQuery({
    queryKey: ['dashboard'],
    queryFn: async () => {
      // Simulate API call
      return {
        revenue: "₹1,24,500",
        vehicles: "4,231",
        vpm: "45",
        peakLane: "Lane 2",
        avgSpeed: "62 km/h",
        queueLength: "12m",
        congestion: "Low",
        prediction: "Surge expected at 5PM",
        fraudAlerts: "2 Active"
      };
    },
    initialData: {
      revenue: "...", vehicles: "...", vpm: "...", peakLane: "...", 
      avgSpeed: "...", queueLength: "...", congestion: "...", prediction: "...", fraudAlerts: "..."
    }
  });
};

export default function Dashboard() {
  const { data } = useDashboardData();

  const metrics = [
    { label: "Today's Revenue", value: data.revenue, icon: IndianRupee, color: "text-green-500" },
    { label: "Vehicles Today", value: data.vehicles, icon: Car, color: "text-blue-500" },
    { label: "VPM", value: data.vpm, icon: Activity, color: "text-purple-500" },
    { label: "Peak Lane", value: data.peakLane, icon: Zap, color: "text-yellow-500" },
    { label: "Avg Speed", value: data.avgSpeed, icon: Timer, color: "text-cyan-500" },
    { label: "Queue Length", value: data.queueLength, icon: Activity, color: "text-orange-500" },
    { label: "Congestion", value: data.congestion, icon: AlertTriangle, color: "text-red-500" },
    { label: "AI Prediction", value: data.prediction, icon: BrainCircuit, color: "text-pink-500" },
    { label: "Fraud Alerts", value: data.fraudAlerts, icon: ShieldAlert, color: "text-red-600" }
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Dashboard</h2>
        <p className="text-zinc-400">Live operational metrics from the SmartToll API.</p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {metrics.map((metric, i) => (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            key={metric.label}
            className="bg-[#111111] p-6 rounded-xl border border-[#222] flex items-center justify-between"
          >
            <div>
              <p className="text-sm font-medium text-zinc-400 mb-1">{metric.label}</p>
              <h3 className="text-2xl font-semibold text-white">{metric.value}</h3>
            </div>
            <div className={`p-3 bg-[#1A1A1A] rounded-lg ${metric.color}`}>
              <metric.icon className="w-6 h-6" />
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
""",
    "pages/LiveCamera.tsx": """import React from 'react';
import { Camera, Maximize2, Download } from 'lucide-react';

export default function LiveCamera() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Live Camera Feed</h2>
          <p className="text-zinc-400">Real-time object detection and license plate recognition.</p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 bg-[#222] hover:bg-[#333] text-white rounded-lg transition-colors border border-zinc-700">
          <Download className="w-4 h-4" /> Screenshot
        </button>
      </div>

      <div className="bg-[#111111] border border-[#222] rounded-xl overflow-hidden relative aspect-video flex items-center justify-center">
        <div className="absolute top-4 left-4 flex gap-2">
          <span className="px-2 py-1 bg-black/60 backdrop-blur text-xs rounded text-green-400 font-mono border border-zinc-800">FPS: 60</span>
          <span className="px-2 py-1 bg-black/60 backdrop-blur text-xs rounded text-blue-400 font-mono border border-zinc-800">Confidence: 98%</span>
        </div>
        
        <div className="text-center">
          <Camera className="w-16 h-16 text-zinc-600 mx-auto mb-4" />
          <p className="text-zinc-500 font-medium">Connecting to RTSP stream...</p>
        </div>

        <button className="absolute bottom-4 right-4 p-2 bg-black/60 backdrop-blur text-white rounded-lg hover:bg-black/80 transition-colors border border-zinc-800">
          <Maximize2 className="w-5 h-5" />
        </button>
      </div>
    </div>
  );
}
""",
    "pages/DatasetDemo.tsx": """import React from 'react';
import { UploadCloud, CheckCircle2 } from 'lucide-react';

export default function DatasetDemo() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Dataset Manager</h2>
        <p className="text-zinc-400">Upload and process historical traffic data.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-[#111111] p-8 border border-[#222] rounded-xl flex flex-col items-center justify-center text-center border-dashed">
          <UploadCloud className="w-12 h-12 text-zinc-500 mb-4" />
          <h3 className="text-lg font-medium text-white mb-2">Upload Media</h3>
          <p className="text-sm text-zinc-400 mb-6">Drag and drop images or videos here, or click to browse.</p>
          <button className="px-4 py-2 bg-white text-black font-medium rounded-lg hover:bg-zinc-200 transition-colors">
            Select Files
          </button>
        </div>

        <div className="bg-[#111111] p-6 border border-[#222] rounded-xl flex flex-col">
          <h3 className="text-lg font-medium text-white mb-4">Recent Uploads</h3>
          <div className="space-y-4 flex-1">
            <div className="flex items-center gap-4 bg-[#1A1A1A] p-3 rounded-lg border border-[#333]">
              <div className="w-10 h-10 bg-zinc-800 rounded flex items-center justify-center">
                <CheckCircle2 className="w-5 h-5 text-green-500" />
              </div>
              <div className="flex-1">
                <p className="text-sm font-medium text-white">lane1_morning.mp4</p>
                <div className="w-full bg-zinc-800 h-1.5 rounded-full mt-2">
                  <div className="bg-green-500 h-1.5 rounded-full w-full"></div>
                </div>
              </div>
              <span className="text-xs text-zinc-400">100%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
""",
    "pages/TrafficAnalytics.tsx": """import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { time: '00:00', vehicles: 400 },
  { time: '04:00', vehicles: 300 },
  { time: '08:00', vehicles: 1200 },
  { time: '12:00', vehicles: 1800 },
  { time: '16:00', vehicles: 2400 },
  { time: '20:00', vehicles: 1600 },
];

export default function TrafficAnalytics() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Traffic Analytics</h2>
        <p className="text-zinc-400">Deep dive into vehicular flow and patterns.</p>
      </div>

      <div className="bg-[#111111] p-6 border border-[#222] rounded-xl">
        <h3 className="text-lg font-medium text-white mb-6">Vehicle Trend (24h)</h3>
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" vertical={false} />
              <XAxis dataKey="time" stroke="#888" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis stroke="#888" fontSize={12} tickLine={false} axisLine={false} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#111', borderColor: '#333', color: '#fff' }}
                itemStyle={{ color: '#fff' }}
              />
              <Bar dataKey="vehicles" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
""",
    "pages/RevenueAnalytics.tsx": """import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { date: 'Mon', revenue: 40000 },
  { date: 'Tue', revenue: 45000 },
  { date: 'Wed', revenue: 42000 },
  { date: 'Thu', revenue: 50000 },
  { date: 'Fri', revenue: 65000 },
  { date: 'Sat', revenue: 75000 },
  { date: 'Sun', revenue: 70000 },
];

export default function RevenueAnalytics() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">Revenue Analytics</h2>
        <p className="text-zinc-400">Financial insights and FASTag collections.</p>
      </div>

      <div className="bg-[#111111] p-6 border border-[#222] rounded-xl">
        <h3 className="text-lg font-medium text-white mb-6">Weekly Revenue</h3>
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" vertical={false} />
              <XAxis dataKey="date" stroke="#888" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis stroke="#888" fontSize={12} tickLine={false} axisLine={false} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#111', borderColor: '#333', color: '#fff' }}
                itemStyle={{ color: '#fff' }}
              />
              <Line type="monotone" dataKey="revenue" stroke="#22c55e" strokeWidth={3} dot={{ fill: '#22c55e', strokeWidth: 2 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
""",
    "pages/AIRecommendations.tsx": """import React from 'react';
import { Brain, ArrowRight } from 'lucide-react';

export default function AIRecommendations() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight text-white mb-2">AI Predictions & Recommendations</h2>
        <p className="text-zinc-400">Proactive intelligence for toll operations.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-[#111111] p-6 border border-[#222] rounded-xl">
          <div className="flex items-center gap-3 mb-4">
            <Brain className="w-6 h-6 text-purple-500" />
            <h3 className="text-lg font-medium text-white">AI Recommendation</h3>
          </div>
          <p className="text-xl text-white font-medium mb-4">"Open Lane 3 immediately to reduce forming queue."</p>
          <button className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-colors text-sm font-medium">
            Execute Action <ArrowRight className="w-4 h-4" />
          </button>
        </div>
        
        <div className="bg-[#111111] p-6 border border-[#222] rounded-xl">
           <h3 className="text-lg font-medium text-white mb-4">Expected Traffic</h3>
           <div className="space-y-4">
             <div className="flex justify-between items-center pb-4 border-b border-[#222]">
               <span className="text-zinc-400">Next Hour (14:00 - 15:00)</span>
               <span className="text-white font-medium">+15% Surge</span>
             </div>
             <div className="flex justify-between items-center pb-4 border-b border-[#222]">
               <span className="text-zinc-400">Peak Time Prediction</span>
               <span className="text-white font-medium">17:30 - 19:00</span>
             </div>
             <div className="flex justify-between items-center">
               <span className="text-zinc-400">Revenue Forecast (Today)</span>
               <span className="text-green-500 font-medium">₹2,10,000</span>
             </div>
           </div>
        </div>
      </div>
    </div>
  );
}
"""
}

for rel_path, content in files.items():
    full_path = os.path.join(src_dir, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

print("Build complete!")
