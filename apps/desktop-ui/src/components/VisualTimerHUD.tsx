import React, { useState } from 'react';
import { Timer, Clock, X, Plus, Bell, CheckCircle2, ChevronDown, ChevronUp, Pause, Play } from 'lucide-react';
import { ActiveTimer } from '../hooks/useActiveTimers';

interface VisualTimerHUDProps {
  timers: ActiveTimer[];
  onCancel: (id: string) => void;
  onDismiss: (id: string) => void;
  onAddOneMinute: (id: string) => void;
  onPause?: (id: string) => void;
  onResume?: (id: string) => void;
}

export const VisualTimerHUD: React.FC<VisualTimerHUDProps> = ({
  timers,
  onCancel,
  onDismiss,
  onAddOneMinute,
  onPause,
  onResume,
}) => {
  const [isCollapsed, setIsCollapsed] = useState(false);

  if (timers.length === 0) return null;

  const formatTime = (seconds: number) => {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hrs > 0) {
      return `${hrs.toString().padStart(2, '0')}:${mins
        .toString()
        .padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="w-full max-w-xl mx-auto mb-2 pointer-events-auto z-30 transition-all duration-300 animate-in fade-in slide-in-from-bottom-3 font-mono">
      {/* Header bar when multiple timers exist */}
      {timers.length > 1 && (
        <div className="flex items-center justify-between px-3 py-1 mb-1 rounded-xl bg-slate-900/80 border border-slate-800 text-[10px] text-slate-400 backdrop-blur-md">
          <div className="flex items-center gap-1.5 text-cyan-400">
            <Timer className="w-3 h-3" />
            <span className="font-bold tracking-wider uppercase">
              Active Timers ({timers.length})
            </span>
          </div>
          <button
            onClick={() => setIsCollapsed(!isCollapsed)}
            className="flex items-center gap-1 text-slate-400 hover:text-white transition-colors"
          >
            <span>{isCollapsed ? 'Expand' : 'Collapse'}</span>
            {isCollapsed ? <ChevronDown className="w-3 h-3" /> : <ChevronUp className="w-3 h-3" />}
          </button>
        </div>
      )}

      {/* Render Timer Cards */}
      <div className={`space-y-2 ${isCollapsed ? 'hidden' : 'block'}`}>
        {timers.map((timer) => {
          const isAlarm = timer.timer_type === 'alarm';
          const isExpired = timer.is_expired || timer.remaining_seconds === 0;
          const isPaused = !isExpired && !!timer.is_paused;

          // Compute circle circumference and stroke dashoffset
          const radius = 22;
          const circumference = 2 * Math.PI * radius;
          const totalSec = Math.max(1, timer.total_seconds || timer.remaining_seconds || 60);
          const elapsedSec = Math.max(0, totalSec - timer.remaining_seconds);
          const progressRatio = isExpired ? 1 : Math.min(1, Math.max(0, elapsedSec / totalSec));
          const strokeDashoffset = circumference * (1 - progressRatio);

          return (
            <div
              key={timer.id}
              className={`relative overflow-hidden rounded-2xl border backdrop-blur-xl p-3 sm:p-3.5 transition-all shadow-2xl ${
                isExpired
                  ? 'bg-rose-950/80 border-rose-500/80 shadow-rose-500/30 animate-pulse'
                  : isPaused
                  ? 'bg-slate-950/90 border-amber-500/60 shadow-amber-500/20'
                  : isAlarm
                  ? 'bg-amber-950/40 border-amber-500/40 shadow-amber-500/20'
                  : 'bg-slate-950/85 border-cyan-500/40 shadow-cyan-500/20'
              }`}
            >
              {/* Subtle background progress bar filling horizontally */}
              {!isExpired && (
                <div
                  className={`absolute bottom-0 left-0 h-1 transition-all duration-1000 ease-linear ${
                    isPaused
                      ? 'bg-amber-400 opacity-60'
                      : 'bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500 opacity-60'
                  }`}
                  style={{ width: `${Math.round(progressRatio * 100)}%` }}
                />
              )}

              <div className="flex items-center justify-between gap-3">
                {/* Left: Animated Radial Progress Ring */}
                <div className="relative w-12 h-12 flex-shrink-0 flex items-center justify-center">
                  <svg className="w-12 h-12 -rotate-90 transform" viewBox="0 0 52 52">
                    {/* Background Track */}
                    <circle
                      cx="26"
                      cy="26"
                      r={radius}
                      className="stroke-slate-800"
                      strokeWidth="3.5"
                      fill="transparent"
                    />
                    {/* Animated Progress Ring */}
                    <circle
                      cx="26"
                      cy="26"
                      r={radius}
                      className={`transition-all duration-1000 ease-linear ${
                        isExpired
                          ? 'stroke-rose-500'
                          : isPaused
                          ? 'stroke-amber-400'
                          : isAlarm
                          ? 'stroke-amber-400'
                          : 'stroke-cyan-400'
                      }`}
                      strokeWidth="3.5"
                      strokeDasharray={circumference}
                      strokeDashoffset={strokeDashoffset}
                      strokeLinecap="round"
                      fill="transparent"
                    />
                  </svg>

                  {/* Icon in Center */}
                  <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                    {isExpired ? (
                      <Bell className="w-4 h-4 text-rose-300 animate-bounce" />
                    ) : isPaused ? (
                      <Pause className="w-4 h-4 text-amber-300" />
                    ) : isAlarm ? (
                      <Clock className="w-4 h-4 text-amber-300" />
                    ) : (
                      <Timer className="w-4 h-4 text-cyan-300" />
                    )}
                  </div>
                </div>

                {/* Middle: Title & Countdown Digits */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-0.5">
                    <span
                      className={`text-[9px] px-1.5 py-0.2 rounded border font-bold uppercase tracking-wider ${
                        isExpired
                          ? 'bg-rose-900/80 border-rose-500/60 text-rose-200'
                          : isPaused
                          ? 'bg-amber-950/80 border-amber-500/60 text-amber-300'
                          : isAlarm
                          ? 'bg-amber-900/60 border-amber-500/40 text-amber-300'
                          : 'bg-cyan-950/80 border-cyan-500/40 text-cyan-300'
                      }`}
                    >
                      {isExpired ? "TIME'S UP" : isPaused ? 'PAUSED' : isAlarm ? 'ALARM' : 'TIMER'}
                    </span>

                    {!isExpired && (
                      isPaused ? (
                        <span className="flex items-center gap-1 text-[10px] text-amber-400 font-sans">
                          <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
                          <span>Frozen</span>
                        </span>
                      ) : (
                        <span className="flex items-center gap-1 text-[10px] text-slate-400 font-sans">
                          <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping" />
                          <span className="text-slate-300">Counting</span>
                        </span>
                      )
                    )}
                  </div>

                  {/* Countdown Numbers */}
                  <div className="flex items-baseline gap-2">
                    <span
                      className={`text-xl sm:text-2xl font-bold tracking-wider leading-none font-mono ${
                        isExpired
                          ? 'text-rose-300 font-extrabold animate-pulse'
                          : isPaused
                          ? 'text-amber-200'
                          : 'text-white'
                      }`}
                    >
                      {isExpired ? '00:00' : formatTime(timer.remaining_seconds)}
                    </span>

                    <span className="text-xs text-slate-300 truncate font-sans">
                      {timer.message}
                    </span>
                  </div>
                </div>

                {/* Right: Quick Action Controls */}
                <div className="flex items-center gap-1.5 flex-shrink-0">
                  {isExpired ? (
                    <button
                      onClick={() => onDismiss(timer.id)}
                      className="px-3 py-1.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold flex items-center gap-1.5 transition-all shadow-lg shadow-rose-950/50 hover:scale-105"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Dismiss</span>
                    </button>
                  ) : (
                    <>
                      {/* Pause / Resume Button */}
                      <button
                        type="button"
                        onClick={() => {
                          if (isPaused) {
                            onResume?.(timer.id);
                          } else {
                            onPause?.(timer.id);
                          }
                        }}
                        title={isPaused ? 'Resume timer' : 'Pause timer'}
                        className={`p-1.5 rounded-xl border transition-all hover:scale-105 active:scale-95 ${
                          isPaused
                            ? 'bg-amber-500/20 text-amber-300 border-amber-500/50 hover:bg-amber-500/30'
                            : 'text-slate-300 hover:text-cyan-300 glass-panel border-slate-700/80 hover:border-cyan-500/50'
                        }`}
                      >
                        {isPaused ? (
                          <Play className="w-3.5 h-3.5 fill-current" />
                        ) : (
                          <Pause className="w-3.5 h-3.5" />
                        )}
                      </button>

                      {/* +1 Minute quick button */}
                      <button
                        type="button"
                        onClick={() => onAddOneMinute(timer.id)}
                        title="Add 1 minute"
                        className="px-2 py-1 rounded-xl glass-panel border border-slate-700/80 hover:border-cyan-500/50 text-slate-300 hover:text-cyan-300 text-[11px] font-bold flex items-center gap-0.5 transition-all hover:scale-105 active:scale-95"
                      >
                        <Plus className="w-3 h-3 text-cyan-400" />
                        <span>1m</span>
                      </button>

                      {/* Cancel Timer button */}
                      <button
                        type="button"
                        onClick={() => onCancel(timer.id)}
                        title="Cancel timer"
                        className="p-1.5 rounded-xl text-slate-400 hover:text-rose-300 hover:bg-rose-950/40 border border-transparent hover:border-rose-500/30 transition-all hover:scale-105 active:scale-95"
                      >
                        <X className="w-4 h-4" />
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
