import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import TopNav from './components/layout/TopNav';

import Landing from './pages/Landing';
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
    <div className="flex flex-col min-h-screen text-foreground font-sans relative">
      <div className="mesh-gradient-container">
        <div className="mesh-shape bg-primary/20 w-[600px] h-[600px] -top-[200px] -right-[200px]" />
        <div className="mesh-shape bg-accent/20 w-[500px] h-[500px] top-[40%] -left-[200px]" />
      </div>
      <div className="grain-overlay" />
      <TopNav />
      <main className="flex-1 w-full pt-20 pb-12 px-6 relative z-10">
        <div className="mx-auto max-w-7xl">
          {children}
        </div>
      </main>
    </div>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/*" element={
            <Layout>
              <Routes>
                <Route path="/dashboard" element={<Dashboard />} />
                <Route path="/traffic-control" element={<TrafficControl />} />
                <Route path="/camera" element={<LiveCamera />} />
                <Route path="/dataset" element={<DatasetDemo />} />
                <Route path="/traffic" element={<TrafficAnalytics />} />
                <Route path="/revenue" element={<RevenueAnalytics />} />
                <Route path="/congestion" element={<CongestionMonitoring />} />
                <Route path="/heatmap" element={<CongestionMonitoring />} />
                <Route path="/vehicles" element={<AdminPanel />} />
                <Route path="/fraud" element={<FraudDetection />} />
                <Route path="/recommendations" element={<AIRecommendations />} />
                <Route path="/reports" element={<Reports />} />
                <Route path="/health" element={<SystemHealth />} />
                <Route path="/diagnostics" element={<CameraDiagnostics />} />
                <Route path="/demo" element={<Navigate to="/dataset" replace />} />
                <Route path="/admin" element={<AdminPanel />} />
                <Route path="/settings" element={<Settings />} />
              </Routes>
            </Layout>
          } />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
