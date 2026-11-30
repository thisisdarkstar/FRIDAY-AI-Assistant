import React, { useState, useRef, useEffect } from 'react';
import { Send, Terminal, Wrench, X, Mic, Copy, Check, Sparkles, Volume2 } from 'lucide-react';
import { ModelSelector } from './ModelSelector';
import { VoiceSelector } from './VoiceSelector';

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system' | 'tool';
  text: string;
  toolName?: string;
  timestamp: string;
}

const getApiBase = (): string => {
  if (typeof window === 'undefined' || !window.location) return 'http://127.0.0.1:9999';
  const origin = window.location.origin;
  if (!origin || origin === 'null' || origin.startsWith('file:') || window.location.protocol === 'file:' || window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return origin;
};

interface ChatDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  messages: ChatMessage[];
  onSendMessage: (text: string) => void;
  isListening: boolean;
  onToggleMic: () => void;
  currentModel?: string;
  onModelChange?: (model: string, provider: string) => void;
  currentVoice?: string;
  onVoiceChange?: (voiceId: string) => void;
  availableModels?: any[];
}

export const ChatDrawer: React.FC<ChatDrawerProps> = ({
  isOpen,
  onClose,
  messages,
  onSendMessage,
  isListening,
  onToggleMic,
  currentModel = 'openai/gpt-oss-120b',
  onModelChange,
  currentVoice,
  onVoiceChange,
  availableModels: propAvailableModels,
}) => {
  const [input, setInput] = useState('');
  const [internalModels, setInternalModels] = useState<any[]>([]);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  const availableModels = propAvailableModels && propAvailableModels.length > 0 ? propAvailableModels : internalModels;

  useEffect(() => {
    if (propAvailableModels && propAvailableModels.length > 0) return;
    const apiBase = getApiBase();
    fetch(`${apiBase}/api/models`)
      .then((r) => r.json())
      .then((data) => {
        if (data.available_models) {
          setInternalModels(data.available_models);
        }
      })
      .catch(() => {});
  }, [propAvailableModels]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    onSendMessage(input);
    setInput('');
  };

  const copyToClipboard = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-y-4 right-4 w-[430px] max-w-[95vw] glass-panel-glow rounded-3xl flex flex-col z-50 border border-cyan-500/30 overflow-hidden shadow-2xl animate-in slide-in-from-right duration-300">
      {/* Header */}
      <div className="flex flex-col border-b border-cyan-500/20 bg-slate-950/80 p-4 gap-2.5">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <div className="w-7 h-7 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center">
              <Terminal className="w-4 h-4 text-cyan-400" />
            </div>
            <div>
              <div className="text-xs font-bold font-mono tracking-wider text-slate-100 flex items-center gap-1.5">
                FRIDAY TELEMETRY
                <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping" />
              </div>
              <div className="text-[10px] font-mono text-cyan-400/80">Neural Workspace v2.0</div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-xl hover:bg-slate-800/80 text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Neural Brain Model Selector */}
        <div className="flex items-center justify-between pt-1 border-t border-slate-800/60">
          <span className="text-[11px] font-mono text-slate-400 flex items-center gap-1">
            <Sparkles className="w-3 h-3 text-cyan-400" /> Model:
          </span>
          <ModelSelector
            currentModel={currentModel}
            availableModels={availableModels}
            onSelectModel={(m, p) => onModelChange && onModelChange(m, p)}
          />
        </div>

        {/* Voice Persona Selector */}
        <div className="flex items-center justify-between pt-1 border-t border-slate-800/60">
          <span className="text-[11px] font-mono text-slate-400 flex items-center gap-1">
            <Volume2 className="w-3 h-3 text-emerald-400" /> Voice:
          </span>
          <VoiceSelector currentVoice={currentVoice} onSelectVoice={onVoiceChange} />
        </div>
      </div>

      {/* Messages / Telemetry Stream */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3 font-mono text-xs hologram-grid">
        {messages.length === 0 ? (
          <div className="text-center text-slate-500 py-16 flex flex-col items-center gap-2">
            <Terminal className="w-8 h-8 text-slate-600 mb-1" />
            <span className="text-xs">No telemetry recorded yet.</span>
            <span className="text-[11px] text-cyan-400/90 font-bold">Say "Friday" or enter a query.</span>
          </div>
        ) : (
          messages.map((m) => (
            <div
              key={m.id}
              className={`p-3.5 rounded-2xl transition-all relative group ${
                m.role === 'user'
                  ? 'bg-cyan-950/40 border border-cyan-500/30 text-cyan-100 ml-6 shadow-lg shadow-cyan-950/30'
                  : m.role === 'tool'
                  ? 'bg-purple-950/30 border border-purple-500/30 text-purple-200 shadow-md'
                  : 'bg-slate-900/80 border border-slate-800/90 text-slate-200 mr-4 shadow-xl'
              }`}
            >
              <div className="flex items-center justify-between text-[10px] text-slate-400 mb-1.5">
                <span className={`uppercase font-bold tracking-wider flex items-center gap-1.5 ${
                  m.role === 'user' ? 'text-cyan-400' : m.role === 'tool' ? 'text-purple-400' : 'text-emerald-400'
                }`}>
                  {m.role === 'tool' && <Wrench className="w-3 h-3 text-purple-400" />}
                  {m.role === 'assistant' && <Sparkles className="w-3 h-3 text-emerald-400" />}
                  {m.toolName || m.role}
                </span>
                <div className="flex items-center gap-2">
                  <span>{m.timestamp}</span>
                  <button
                    onClick={() => copyToClipboard(m.id, m.text)}
                    className="opacity-0 group-hover:opacity-100 transition-opacity p-0.5 hover:text-white"
                    title="Copy text"
                  >
                    {copiedId === m.id ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                  </button>
                </div>
              </div>
              <p className="whitespace-pre-wrap leading-relaxed select-text font-sans text-xs">{m.text}</p>
            </div>
          ))
        )}
        <div ref={bottomRef} />
      </div>

      {/* Bottom Input Form */}
      <form onSubmit={handleSubmit} className="p-3.5 border-t border-slate-800/80 bg-slate-950/90 flex items-center gap-2">
        <button
          type="button"
          onClick={onToggleMic}
          className={`p-2.5 rounded-xl border transition-all ${
            isListening
              ? 'bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse'
              : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white hover:border-slate-700'
          }`}
        >
          <Mic className="w-4 h-4" />
        </button>

        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Command Friday or type prompt..."
          className="flex-1 bg-slate-900/90 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/20 font-sans"
        />

        <button
          type="submit"
          className="p-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 text-white hover:from-cyan-500 hover:to-blue-500 transition-all shadow-lg shadow-cyan-500/25 hover:scale-105 active:scale-95"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};
