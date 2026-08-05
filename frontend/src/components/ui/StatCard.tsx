import React from 'react';
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import type { LucideIcon } from 'lucide-react';
import { motion } from 'framer-motion';

interface StatCardProps {
  title: string;
  value: string | number;
  icon: LucideIcon;
  trend?: string;
  isPositive?: boolean;
  className?: string;
}

export function StatCard({ title, value, icon: Icon, trend, isPositive, className }: StatCardProps) {
  return (
    <motion.div
      whileHover={{ y: -2 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
    >
      <Card className={cn("enterprise-card overflow-hidden relative group", className)}>
        <CardContent className="p-5 relative z-10 flex flex-col justify-between h-full">
          <div className="flex justify-between items-start mb-4">
            <h3 className="text-slate-400 font-medium text-sm uppercase tracking-wider">{title}</h3>
            <div className="p-2 bg-primary/10 rounded-md">
              <Icon className="w-5 h-5 text-primary" />
            </div>
          </div>
          <div>
            <p className="text-3xl font-bold text-white mb-2">{value}</p>
            {trend && (
              <p className={cn(
                "text-xs font-semibold px-2 py-1 inline-flex rounded-full",
                isPositive ? "bg-green-500/20 text-green-400 border border-green-500/20" : "bg-destructive/20 text-red-400 border border-destructive/20"
              )}>
                {isPositive ? '+' : ''}{trend} from last hour
              </p>
            )}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
