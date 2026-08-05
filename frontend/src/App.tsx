import React from 'react';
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
    <div className="flex h-screen overflow-hidden bg-background text-foreground font-sans">
      <Sidebar />
      <div className="flex flex-col flex-1 w-full overflow-hidden">
        <Header />
        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-background p-6">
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
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
