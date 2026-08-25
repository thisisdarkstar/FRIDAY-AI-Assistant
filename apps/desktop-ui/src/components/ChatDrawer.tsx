import React, { useState, useRef, useEffect } from 'react';
import { Send, Terminal, Wrench, X, Mic } from 'lucide-react';

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system' | 'tool';
  text: string;
  toolName?: string;
  timestamp: string;
}

interface ChatDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  messages: ChatMessage[];
  onSendMessage: (text: string) => void;
  isListening: boolean;
  onToggleMic: () => void;
  currentModel?: string;
  onModelChange?: (model: string, provider: string) => void;
}

export const ChatDrawer: React.FC<ChatDrawerProps> = ({
  isOpen,
  onClose,
  messages,
  onSendMessage,
  isListening,
  onToggleMic,
  currentModel = 'qwen2.5:1.5b',
  onModelChange
}) => {
  const [input, setInput] = useState('');
  const [availableModels, setAvailableModels] = useState<any[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetch('http://127.0.0.1:9999/api/models')
      .then((r) => r.json())
      .then((data) => {
        if (data.available_models) {
          setAvailableModels(data.available_models);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    onSendMessage(input);
    setInput('');
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-y-4 right-4 w-96 glass-panel rounded-2xl flex flex-col z-50 border border-cyan-500/30 overflow-hidden shadow-2xl animate-in slide-in-from-right duration-300">
      {/* Header */}
      <div className="flex flex-col border-b border-slate-800/80 bg-slate-900/60 p-3 gap-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Terminal className="w-4 h-4 text-cyan-400" />
            <span className="text-sm font-semibold tracking-wide text-slate-200">FRIDAY Workspace</span>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Model Selector Pill */}
        <div className="flex items-center gap-2 text-[11px] font-mono bg-slate-950/80 px-2.5 py-1.5 rounded-lg border border-slate-800">
          <span className="text-slate-400">Model:</span>
          <select
            value={currentModel}
            onChange={(e) => {
              const selected = availableModels.find((m) => m.name === e.target.value);
              if (selected && onModelChange) {
                onModelChange(selected.name, selected.provider);
              }
            }}
            className="bg-transparent text-cyan-300 font-semibold focus:outline-none flex-1 truncate cursor-pointer"
          >
            {availableModels.length > 0 ? (
              availableModels.map((m) => (
                <option key={m.name} value={m.name} className="bg-slate-900 text-slate-200">
                  {m.name} ({m.provider})
                </option>
              ))
            ) : (
              <option value={currentModel} className="bg-slate-900 text-slate-200">
                {currentModel}
              </option>
            )}
          </select>
        </div>
      </div>

      {/* Messages / Telemetry Stream */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3 font-mono text-xs">
        {messages.length === 0 ? (
          <div className="text-center text-slate-500 py-12">
            Say <span className="text-cyan-400 font-bold">"Friday"</span> or type a command...
          </div>
        ) : (
          messages.map((m) => (
            <div
              key={m.id}
              className={`p-3 rounded-xl ${
                m.role === 'user'
                  ? 'bg-cyan-950/50 border border-cyan-500/30 text-cyan-100 ml-6'
                  : m.role === 'tool'
                  ? 'bg-purple-950/40 border border-purple-500/30 text-purple-200'
                  : 'bg-slate-900/80 border border-slate-800 text-slate-200 mr-6'
              }`}
            >
              <div className="flex items-center justify-between text-[10px] text-slate-400 mb-1">
                <span className="uppercase font-bold tracking-wider flex items-center gap-1">
                  {m.role === 'tool' && <Wrench className="w-3 h-3 text-purple-400" />}
                  {m.toolName || m.role}
                </span>
                <span>{m.timestamp}</span>
              </div>
              <p className="whitespace-pre-wrap leading-relaxed">{m.text}</p>
            </div>
          ))
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="p-3 border-t border-slate-800/80 bg-slate-900/90 flex items-center gap-2">
        <button
          type="button"
          onClick={onToggleMic}
          className={`p-2.5 rounded-xl border transition-all ${
            isListening
              ? 'bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse'
              : 'bg-slate-800/50 border-slate-700 text-slate-300 hover:text-white'
          }`}
        >
          <Mic className="w-4 h-4" />
        </button>

        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Command or query..."
          className="flex-1 bg-slate-950/80 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50"
        />

        <button
          type="submit"
          className="p-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 text-white hover:from-cyan-500 hover:to-blue-500 transition-all shadow-md shadow-cyan-500/20"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};
