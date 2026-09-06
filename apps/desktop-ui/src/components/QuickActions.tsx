import React from 'react';
import { Eye, Globe, CloudSun, Activity, FolderDown, Timer, Lock } from 'lucide-react';

interface QuickActionsProps {
  onAction: (action: string) => void;
}

export const QuickActions: React.FC<QuickActionsProps> = ({ onAction }) => {
  const actions = [
    { id: 'screenshot', label: 'Vision', title: 'Screen Vision', icon: Eye, color: 'hover:text-cyan-300 hover:border-cyan-500/40 hover:shadow-cyan-500/20' },
    { id: 'weather', label: 'Weather', title: 'Local Weather', icon: CloudSun, color: 'hover:text-amber-300 hover:border-amber-500/40 hover:shadow-amber-500/20' },
    { id: 'crawl', label: 'Tech Radar', title: 'HN Tech Radar', icon: Globe, color: 'hover:text-blue-300 hover:border-blue-500/40 hover:shadow-blue-500/20' },
    { id: 'health', label: 'Diagnostics', title: 'System Diagnostics', icon: Activity, color: 'hover:text-emerald-300 hover:border-emerald-500/40 hover:shadow-emerald-500/20' },
    { id: 'downloads', label: 'Downloads', title: 'Downloads Folder', icon: FolderDown, color: 'hover:text-purple-300 hover:border-purple-500/40 hover:shadow-purple-500/20' },
    { id: 'timer', label: 'Timer', title: '1-Min Timer', icon: Timer, color: 'hover:text-yellow-300 hover:border-yellow-500/40 hover:shadow-yellow-500/20' },
    { id: 'lock', label: 'Lock', title: 'Lock Workstation', icon: Lock, color: 'hover:text-rose-300 hover:border-rose-500/40 hover:shadow-rose-500/20' },
  ];

  return (
    <div className="flex items-center justify-center gap-1.5 p-1.5 rounded-2xl glass-panel border border-cyan-500/20 shadow-2xl backdrop-blur-xl max-w-full overflow-x-auto">
      {actions.map((act) => {
        const Icon = act.icon;
        return (
          <button
            key={act.id}
            onClick={() => onAction(act.id)}
            title={act.title}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-950/70 border border-slate-800/80 text-slate-300 text-[11px] font-mono whitespace-nowrap shrink-0 transition-all duration-200 hover:scale-105 hover:bg-slate-900/90 shadow-md ${act.color}`}
          >
            <Icon className="w-3.5 h-3.5 shrink-0" />
            <span className="whitespace-nowrap font-medium">{act.label}</span>
          </button>
        );
      })}
    </div>
  );
};
