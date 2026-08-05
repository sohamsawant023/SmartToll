import React from 'react';
import { Bell, Search, User, Zap } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Header() {
  return (
    <header className="h-14 bg-background border-b border-border flex items-center justify-between px-6 z-10 sticky top-0">
      <div className="flex items-center gap-3 bg-slate-800/50 hover:bg-slate-800 transition-colors rounded-md px-3 py-1.5 border border-border w-80 focus-within:ring-1 focus-within:ring-primary focus-within:border-primary">
        <Search className="w-4 h-4 text-slate-400 shrink-0" />
        <input 
          type="text" 
          placeholder="Search resources..." 
          className="bg-transparent border-none outline-none text-white placeholder-slate-500 w-full text-sm font-medium"
        />
        <div className="hidden md:flex items-center gap-1 shrink-0">
          <kbd className="bg-slate-800 text-slate-400 px-1.5 rounded text-[10px] font-mono font-bold border border-slate-700">⌘K</kbd>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <button className="relative p-2 rounded-md hover:bg-slate-800 transition-colors text-slate-400 hover:text-slate-200">
          <Bell className="w-4 h-4" />
          <span className="absolute top-2 right-2 w-2 h-2 bg-destructive rounded-full border border-background"></span>
        </button>
        <div className="h-6 w-[1px] bg-border"></div>
        <div className="flex items-center gap-3 cursor-pointer group">
          <div className="text-right hidden md:block">
            <p className="text-sm font-medium text-white group-hover:text-slate-200 transition-colors">Admin User</p>
            <p className="text-xs text-slate-400">NHAI Operator</p>
          </div>
          <div className="w-8 h-8 rounded-full bg-slate-800 flex items-center justify-center border border-slate-700">
            <User className="w-4 h-4 text-slate-300" />
          </div>
        </div>
      </div>
    </header>
  );
}
