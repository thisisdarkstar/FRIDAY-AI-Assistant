import React from 'react';

export type AssistantState = 'idle' | 'listening' | 'thinking' | 'speaking';

interface OrbVisualizerProps {
  state: AssistantState;
  onClick?: () => void;
}

export const OrbVisualizer: React.FC<OrbVisualizerProps> = ({ state, onClick }) => {
  const getGlowColor = () => {
    switch (state) {
      case 'listening':
        return 'from-cyan-400 via-blue-500 to-indigo-600 shadow-cyan-500/50';
      case 'thinking':
        return 'from-purple-500 via-pink-500 to-indigo-600 shadow-purple-500/50';
      case 'speaking':
        return 'from-emerald-400 via-cyan-500 to-blue-600 shadow-emerald-500/50';
      default:
        return 'from-cyan-500 via-blue-600 to-slate-800 shadow-blue-500/30';
    }
  };

  const getStatusLabel = () => {
    switch (state) {
      case 'listening':
        return 'LISTENING ("Friday")...';
      case 'thinking':
        return 'THINKING...';
      case 'speaking':
        return 'SPEAKING (Kokoro)';
      default:
        return 'READY';
    }
  };

  return (
    <div className="flex flex-col items-center justify-center cursor-pointer group" onClick={onClick}>
      <div className="relative w-32 h-32 flex items-center justify-center">
        {/* Outer Rotating Arc */}
        <div
          className={`absolute inset-0 rounded-full border-2 border-dashed border-cyan-400/40 animate-spin-slow ${
            state === 'thinking' ? 'border-purple-400/80 animate-spin' : ''
          }`}
        />

        {/* Pulsing Aura */}
        <div
          className={`absolute inset-2 rounded-full bg-gradient-to-tr ${getGlowColor()} opacity-60 blur-xl transition-all duration-700 ${
            state === 'listening' || state === 'speaking' ? 'animate-pulse scale-110' : ''
          }`}
        />

        {/* Inner Core Orb */}
        <div
          className={`relative w-20 h-20 rounded-full bg-gradient-to-br ${getGlowColor()} shadow-2xl flex items-center justify-center transition-transform duration-500 group-hover:scale-105 ${
            state === 'listening' ? 'scale-110' : ''
          }`}
        >
          {/* Holographic Ring reflection */}
          <div className="w-12 h-12 rounded-full border border-white/40 bg-white/10 backdrop-blur-sm flex items-center justify-center">
            <div className="w-4 h-4 rounded-full bg-white shadow-lg animate-ping opacity-75" />
          </div>
        </div>
      </div>

      {/* State Badge */}
      <div className="mt-3 px-3 py-1 rounded-full bg-slate-900/80 border border-cyan-500/30 text-[11px] font-mono tracking-widest text-cyan-300 shadow-lg">
        {getStatusLabel()}
      </div>
    </div>
  );
};
