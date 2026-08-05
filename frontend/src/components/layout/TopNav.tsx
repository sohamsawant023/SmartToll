import React, { useEffect, useState } from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Camera, Database, BarChart3, IndianRupee, Brain, Activity, Settings, Map, Car, FileText, Moon, Sun, User } from 'lucide-react';

const navItems = [
  { icon: LayoutDashboard, label: 'Dashboard', path: '/dashboard' },
  { icon: Camera, label: 'Camera', path: '/camera' },
  { icon: BarChart3, label: 'Traffic', path: '/traffic' },
  { icon: IndianRupee, label: 'Revenue', path: '/revenue' },
  { icon: Activity, label: 'Congestion', path: '/congestion' },
  { icon: Brain, label: 'Predictions', path: '/recommendations' },
  { icon: Database, label: 'Dataset', path: '/dataset' },
];

export default function TopNav() {
  const [isScrolled, setIsScrolled] = useState(false);
  const [isDark, setIsDark] = useState(() => {
    // Default to light mode for RetinaCare aesthetic, but check local storage
    if (typeof window !== 'undefined') {
      return localStorage.getItem('theme') === 'dark' || false;
    }
    return false;
  });

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 10);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  useEffect(() => {
    const root = window.document.documentElement;
    if (isDark) {
      root.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      root.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDark]);

  return (
    <header className={`fixed top-0 left-0 right-0 h-16 flex items-center z-[1000] transition-all duration-300 ${
      isScrolled ? 'bg-background/75 backdrop-blur-md border-b border-border shadow-sm' : 'bg-transparent border-b border-transparent'
    }`}>
      <div className="container mx-auto px-6 h-full flex items-center justify-between w-full max-w-7xl">
        
        {/* Logo Area */}
        <div className="flex items-center gap-2 text-foreground font-semibold text-lg tracking-tight">
          <div className="w-7 h-7 rounded-md bg-primary text-primary-foreground flex items-center justify-center">
            <Activity className="h-4 w-4" />
          </div>
          <span className="font-heading">SmartToll<span className="text-primary">.AI</span></span>
        </div>

        {/* Main Navigation */}
        <nav className="hidden md:flex items-center gap-6">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `text-sm font-medium relative py-1.5 transition-colors duration-200 ${
                  isActive ? 'text-foreground' : 'text-muted-foreground hover:text-foreground'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <div className="flex items-center gap-1.5">
                    <item.icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </div>
                  {isActive && (
                    <div className="absolute -bottom-[21px] left-0 right-0 h-0.5 bg-primary rounded-t-full" />
                  )}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* Controls / Profile */}
        <div className="flex items-center gap-4">
          <button
            onClick={() => setIsDark(!isDark)}
            className="w-8 h-8 rounded-full flex items-center justify-center text-muted-foreground hover:bg-secondary hover:text-foreground transition-colors"
            aria-label="Toggle theme"
          >
            {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>
          
          <div className="flex items-center gap-2">
            <button className="w-8 h-8 rounded-full bg-accent text-primary flex items-center justify-center font-heading text-xs font-semibold border border-border hover:border-muted-foreground transition-colors">
              SA
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
