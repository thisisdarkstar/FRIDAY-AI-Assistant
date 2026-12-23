import React, { useRef } from 'react';
import { Mic, MicOff, ChevronUp, ChevronDown, Square, Maximize2, Volume2 } from 'lucide-react';
import { AssistantState } from './OrbVisualizer';

interface CapsuleBarProps {
  state: AssistantState;
  isVoiceActive: boolean;
  isStandby?: boolean;
  audioLevel: number;
  transcript: string;
  latestReply?: string;
  isPopupOpen: boolean;
  currentVoice?: string;
  isVoicePickerOpen?: boolean;
  onToggleVoicePicker?: () => void;
  onToggleMic: () => void;
  onPttHold: () => void;
  onPttRelease: () => void;
  onStop: () => void;
  onTogglePopup: () => void;
  onOpenHud?: () => void;
}

const STATE_RING_CLASS: Record<AssistantState, string> = {
  idle: 'from-cyan-400/80 to-blue-500/80 shadow-[0_0_16px_rgba(34,211,238,0.45)]',
  listening: 'from-rose-400 to-cyan-400 shadow-[0_0_20px_rgba(244,63,94,0.65)]',
  thinking: 'from-amber-400 to-cyan-400 shadow-[0_0_18px_rgba(245,158,11,0.6)] animate-spin',
  speaking: 'from-emerald-400 to-cyan-400 shadow-[0_0_20px_rgba(16,185,129,0.65)]',
};

const STATE_LABEL: Record<AssistantState, string> = {
  idle: 'FRIDAY',
  listening: 'Listening...',
  thinking: 'Thinking...',
  speaking: 'Speaking...',
};

export const CapsuleBar: React.FC<CapsuleBarProps> = ({
  state,
  isVoiceActive,
  isStandby = false,
  audioLevel,
  transcript,
  latestReply = '',
  isPopupOpen,
  currentVoice,
  isVoicePickerOpen = false,
  onToggleVoicePicker,
  onToggleMic,
  onPttHold,
  onPttRelease,
  onStop,
  onTogglePopup,
  onOpenHud,
}) => {
  const normLevel = Math.min(1, Math.max(0, audioLevel * 12));
  const statusText = transcript
    ? transcript
    : isVoiceActive && state === 'idle'
    ? 'Listening ("Friday")'
    : STATE_LABEL[state];

  // 5-bar visual gesture heights
  const barMultipliers = [0.55, 0.85, 1.0, 0.85, 0.55];
  const didDragRef = useRef(false);

  const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    if (e.button !== 0) return;
    // Allow dragging from anywhere on the capsule except right-side action buttons
    const target = e.target as HTMLElement;
    if (target.closest('[data-no-drag="true"]')) return;

    didDragRef.current = false;
    let lastX = e.screenX;
    let lastY = e.screenY;

    const onMove = (ev: PointerEvent) => {
      const dx = ev.screenX - lastX;
      const dy = ev.screenY - lastY;
      if (Math.abs(dx) >= 2 || Math.abs(dy) >= 2) {
        didDragRef.current = true;
        lastX = ev.screenX;
        lastY = ev.screenY;
        (window as any).electronAPI?.moveWindowBy?.(dx, dy);
      }
    };

    const onUp = () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
      setTimeout(() => {
        didDragRef.current = false;
      }, 50);
    };

    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
  };

  const handleCapsuleClick = () => {
    if (didDragRef.current) return;
    onTogglePopup();
  };

  return (
    <div
      onPointerDown={handlePointerDown}
      className={`friday-glass-capsule relative overflow-hidden flex items-center justify-between gap-2.5 w-[352px] h-[64px] px-3 rounded-full border select-none cursor-grab active:cursor-grabbing transition-all duration-300 ${
        isStandby && state === 'idle'
          ? 'border-indigo-400/25 opacity-85'
          : state === 'thinking'
          ? 'border-amber-400/45'
          : 'border-cyan-400/30'
      }`}
    >
      {state === 'thinking' && (
        <div className="pointer-events-none absolute inset-x-0 top-0 h-[2px] overflow-hidden">
          <div className="friday-thinking-sweep h-full w-1/2 bg-gradient-to-r from-transparent via-amber-400/90 to-transparent" />
        </div>
      )}
      {/* Left: Visual Gesture Orb + Reactive Waveform */}
      <button
        type="button"
        onClick={handleCapsuleClick}
        title={isPopupOpen ? 'Drag to move · Click to collapse' : 'Drag to move · Click to expand'}
        className="relative flex items-center justify-center w-10 h-10 rounded-full shrink-0 group focus:outline-none"
      >
        <span
          className={`absolute inset-0 rounded-full bg-gradient-to-tr opacity-85 transition-transform duration-150 ${STATE_RING_CLASS[state]}`}
          style={{
            transform: `scale(${state === 'listening' ? 1 + normLevel * 0.22 : state === 'speaking' ? 1.08 : 1})`,
          }}
        />
        <span className="relative z-10 flex items-center justify-center gap-[2.5px] w-8 h-8 rounded-full bg-slate-950/90 border border-white/10">
          {barMultipliers.map((mult, idx) => {
            const heightPx =
              state === 'listening'
                ? Math.max(4, Math.round(4 + normLevel * 14 * mult))
                : state === 'speaking'
                ? Math.round(6 + 10 * mult)
                : state === 'thinking'
                ? 8
                : Math.round(4 + 3 * mult);
            return (
              <span
                key={idx}
                className={`w-[2.5px] rounded-full transition-[height,background-color] duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] ${
                  state === 'listening'
                    ? 'bg-rose-400'
                    : state === 'speaking'
                    ? 'bg-emerald-400 audio-bar'
                    : state === 'thinking'
                    ? 'bg-amber-400 animate-pulse'
                    : isStandby
                    ? 'bg-indigo-300/60'
                    : 'bg-cyan-400/80'
                }`}
                style={state === 'speaking' ? undefined : { height: `${heightPx}px` }}
              />
            );
          })}
        </span>
      </button>

      {/* Center: Status & Live Transcript */}
      <button
        type="button"
        onClick={handleCapsuleClick}
        className="flex-1 min-w-0 text-left px-1 focus:outline-none"
        title="Drag to move · Click to toggle FRIDAY popup"
      >
        <div className="flex items-center gap-1.5">
          <span
            className={`w-1.5 h-1.5 rounded-full shrink-0 ${
              state === 'listening'
                ? 'bg-rose-400 animate-ping'
                : state === 'speaking'
                ? 'bg-emerald-400 animate-pulse'
                : state === 'thinking'
                ? 'bg-amber-400 animate-pulse'
                : 'bg-cyan-400'
            }`}
          />
          <span className="text-xs font-mono font-medium text-slate-100 truncate">
            {isStandby && state === 'idle' ? 'Standby · Say "Friday"' : statusText}
          </span>
        </div>
        <div className="text-[10px] font-mono text-slate-400 truncate transition-opacity duration-200">
          {!isPopupOpen && latestReply
            ? latestReply
            : isPopupOpen
            ? 'Ctrl+Alt+F to collapse'
            : 'Ctrl+Alt+Space voice · Drag to move'}
        </div>
      </button>

      {/* Right: Action Controls */}
      <div data-no-drag="true" className="flex items-center gap-1.5 shrink-0">
        {(state === 'speaking' || state === 'thinking') && (
          <button
            type="button"
            onClick={onStop}
            title="Stop"
            className="p-2 rounded-full bg-rose-500/20 border border-rose-500/50 text-rose-300 hover:bg-rose-500/30 transition-colors"
          >
            <Square className="w-3.5 h-3.5 fill-current" />
          </button>
        )}

        {onToggleVoicePicker && (
          <button
            type="button"
            onClick={onToggleVoicePicker}
            title={`Select voice (current: ${
              (currentVoice || 'en-GB-SoniaNeural')
                .replace(/^en-[A-Z]{2}-/, '')
                .replace(/MultilingualNeural|ExpressiveNeural|Neural/, '')
            })`}
            className={`p-2 rounded-full border transition-colors ${
              isVoicePickerOpen
                ? 'bg-emerald-500/20 border-emerald-400 text-emerald-300'
                : 'bg-slate-900/90 border-slate-700 text-slate-300 hover:text-emerald-300 hover:border-emerald-500/50'
            }`}
          >
            <Volume2 className="w-3.5 h-3.5" />
          </button>
        )}

        <button
          type="button"
          onClick={onToggleMic}
          onMouseDown={onPttHold}
          onMouseUp={onPttRelease}
          onTouchStart={onPttHold}
          onTouchEnd={onPttRelease}
          title={isVoiceActive ? 'Mute Voice (or hold to Push-to-Talk)' : 'Activate Voice (or hold to Push-to-Talk)'}
          className={`p-2 rounded-full border transition-all ${
            isVoiceActive
              ? 'bg-rose-500/25 border-rose-400 text-rose-300 shadow-[0_0_12px_rgba(244,63,94,0.4)]'
              : 'bg-slate-900/90 border-slate-700 text-slate-300 hover:text-white hover:border-cyan-500/50'
          }`}
        >
          {isVoiceActive ? <Mic className="w-3.5 h-3.5" /> : <MicOff className="w-3.5 h-3.5" />}
        </button>

        {isPopupOpen && onOpenHud && (
          <button
            type="button"
            onClick={onOpenHud}
            title="Expand to Full HUD"
            className="p-2 rounded-full bg-slate-900/90 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors"
          >
            <Maximize2 className="w-3.5 h-3.5" />
          </button>
        )}

        <button
          type="button"
          onClick={onTogglePopup}
          title={isPopupOpen ? 'Collapse to Capsule' : 'Open Popup'}
          className="p-2 rounded-full bg-slate-900/90 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors"
        >
          {isPopupOpen ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronUp className="w-3.5 h-3.5" />}
        </button>
      </div>
    </div>
  );
};
