import React from 'react';
import { Eye, Code, Volume2, Sun, Lock, Globe } from 'lucide-react';

interface QuickActionsProps {
  onAction: (action: string) => void;
}

export const QuickActions: React.FC<QuickActionsProps> = ({ onAction }) => {
  const actions = [
    { id: 'screenshot', label: 'Screen Vision', icon: Eye, color: 'hover:text-cyan-400' },
    { id: 'crawl', label: 'Crawl Web', icon: Globe, color: 'hover:text-blue-400' },
    { id: 'volume_up', label: 'Volume +', icon: Volume2, color: 'hover:text-emerald-400' },
    { id: 'brightness_up', label: 'Bright +', icon: Sun, color: 'hover:text-amber-400' },
    { id: 'lock', label: 'Lock PC', icon: Lock, color: 'hover:text-rose-400' },
  ];

  return (
    <div className="flex items-center gap-2 p-2 rounded-2xl glass-panel border border-slate-800/80 mt-4">
      {actions.map((act) => {
        const Icon = act.icon;
        return (
          <button
            key={act.id}
            onClick={() => onAction(act.id)}
            title={act.label}
            className={`p-2 rounded-xl bg-slate-900/60 border border-slate-800 text-slate-400 ${act.color} hover:bg-slate-800/80 transition-all hover:scale-105`}
          >
            <Icon className="w-4 h-4" />
          </button>
        );
      })}
    </div>
  );
};
