import React, { useState, useEffect } from 'react';
import { Target, Check, Sparkles, X, MousePointer } from 'lucide-react';

export interface GuideTargetData {
  instruction: string;
  target?: {
    id?: number;
    name: string;
    type?: string;
    rect?: { x: number; y: number; w: number; h: number } | null;
  } | null;
  rect?: { x: number; y: number; w: number; h: number } | null;
  note?: string;
}

interface GuideOverlayProps {
  onAutopilotClick?: (elementName: string) => void;
}

export const GuideOverlay: React.FC<GuideOverlayProps> = ({ onAutopilotClick }) => {
  const [guideData, setGuideData] = useState<GuideTargetData | null>(null);

  useEffect(() => {
    const handleGuideEvent = (event: CustomEvent<GuideTargetData>) => {
      if (event.detail && event.detail.instruction) {
        setGuideData(event.detail);
      }
    };

    window.addEventListener('friday_guide_target' as any, handleGuideEvent);
    return () => {
      window.removeEventListener('friday_guide_target' as any, handleGuideEvent);
    };
  }, []);

  if (!guideData) return null;

  const rect = guideData.rect || guideData.target?.rect;
  const targetName = guideData.target?.name || 'Selected Element';

  return (
    <div className="fixed inset-0 pointer-events-none z-50 overflow-hidden animate-fade-in font-sans">
      {/* 1. Target Bounding Box Spotlight (if screen coordinates available) */}
      {rect && rect.w > 0 && rect.h > 0 && (
        <div
          className="absolute border-2 border-cyan-400 rounded-lg pointer-events-auto shadow-[0_0_25px_rgba(6,182,212,0.6)] animate-pulse"
          style={{
            left: `${rect.x}px`,
            top: `${rect.y}px`,
            width: `${rect.w}px`,
            height: `${rect.h}px`,
            transition: 'all 0.25s ease-out',
          }}
        >
          {/* Target Spotlight Corner Crosshairs */}
          <div className="absolute -top-1 -left-1 w-2.5 h-2.5 border-t-2 border-l-2 border-cyan-300" />
          <div className="absolute -top-1 -right-1 w-2.5 h-2.5 border-t-2 border-r-2 border-cyan-300" />
          <div className="absolute -bottom-1 -left-1 w-2.5 h-2.5 border-b-2 border-l-2 border-cyan-300" />
          <div className="absolute -bottom-1 -right-1 w-2.5 h-2.5 border-b-2 border-r-2 border-cyan-300" />

          {/* Floating Pointer Tag above the element */}
          <div className="absolute -top-7 left-0 transform -translate-y-full bg-slate-950/90 text-cyan-300 border border-cyan-500/50 px-2 py-0.5 rounded text-[10px] font-mono whitespace-nowrap shadow-md backdrop-blur-md flex items-center gap-1">
            <Target className="w-3 h-3 text-cyan-400 animate-spin" />
            <span>{targetName}</span>
          </div>
        </div>
      )}

      {/* 2. Co-Pilot Guidance Instruction Banner (Pinned to top center) */}
      <div className="absolute top-6 left-1/2 transform -translate-x-1/2 pointer-events-auto bg-slate-900/95 border border-cyan-500/40 rounded-2xl p-4 shadow-2xl backdrop-blur-xl max-w-md w-full animate-slide-down flex flex-col gap-2.5">
        <div className="flex items-center justify-between border-b border-cyan-500/20 pb-2">
          <div className="flex items-center gap-2 text-cyan-400 font-mono text-xs font-semibold">
            <Sparkles className="w-3.5 h-3.5" />
            <span>FRIDAY VISUAL CO-PILOT</span>
          </div>
          <button
            onClick={() => setGuideData(null)}
            className="text-slate-400 hover:text-slate-200 transition-colors"
            title="Dismiss guide"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>

        <p className="text-sm font-medium text-slate-100 leading-snug">
          {guideData.instruction}
        </p>

        {guideData.note && (
          <p className="text-[11px] font-mono text-cyan-300/80">
            {guideData.note}
          </p>
        )}

        <div className="flex items-center justify-end gap-2 pt-1">
          {onAutopilotClick && targetName && (
            <button
              onClick={() => {
                onAutopilotClick(targetName);
                setGuideData(null);
              }}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-mono text-xs font-bold transition-all shadow-md active:scale-95"
            >
              <MousePointer className="w-3 h-3" />
              <span>Do it for me (Autopilot)</span>
            </button>
          )}

          <button
            onClick={() => setGuideData(null)}
            className="flex items-center gap-1 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-mono text-xs transition-all"
          >
            <Check className="w-3 h-3 text-emerald-400" />
            <span>Got it</span>
          </button>
        </div>
      </div>
    </div>
  );
};
