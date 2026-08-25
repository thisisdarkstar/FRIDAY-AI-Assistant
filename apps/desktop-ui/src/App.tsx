import React, { useState, useEffect, useRef } from 'react';
import { OrbVisualizer, AssistantState } from './components/OrbVisualizer';
import { ChatDrawer, ChatMessage } from './components/ChatDrawer';
import { QuickActions } from './components/QuickActions';
import { Sparkles, MessageSquare, Activity } from 'lucide-react';

const API_BASE = 'http://127.0.0.1:9999';
const WS_URL = 'ws://127.0.0.1:9999/ws';

export const App: React.FC = () => {
  const [state, setState] = useState<AssistantState>('idle');
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isWsConnected, setIsWsConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  // WebSocket Connection
  useEffect(() => {
    let reconnectTimeout: any;

    const connectWs = () => {
      try {
        const ws = new WebSocket(WS_URL);
        wsRef.current = ws;

        ws.onopen = () => {
          setIsWsConnected(true);
          console.log('[HUD WS] Connected to FRIDAY backend');
        };

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            const now = new Date().toLocaleTimeString();

            if (data.event === 'tool_call') {
              setState('thinking');
              setMessages((prev) => [
                ...prev,
                {
                  id: `tool-${Date.now()}`,
                  role: 'tool',
                  toolName: data.data.name,
                  text: `Executing tool: ${data.data.name}(${JSON.stringify(data.data.arguments || {})})`,
                  timestamp: now,
                },
              ]);
            } else if (data.event === 'tool_result') {
              setMessages((prev) => [
                ...prev,
                {
                  id: `res-${Date.now()}`,
                  role: 'tool',
                  toolName: data.data.name,
                  text: `Result: ${JSON.stringify(data.data.result || {}).slice(0, 300)}...`,
                  timestamp: now,
                },
              ]);
            } else if (data.event === 'response') {
              setState('speaking');
              setMessages((prev) => [
                ...prev,
                {
                  id: `resp-${Date.now()}`,
                  role: 'assistant',
                  text: data.data.text || '',
                  timestamp: now,
                },
              ]);
              setTimeout(() => setState('idle'), 3500);
            } else if (data.event === 'wake_detected') {
              setState('listening');
            }
          } catch (err) {
            console.error('[HUD WS] Error processing message:', err);
          }
        };

        ws.onclose = () => {
          setIsWsConnected(false);
          reconnectTimeout = setTimeout(connectWs, 3000);
        };
      } catch (e) {
        setIsWsConnected(false);
        reconnectTimeout = setTimeout(connectWs, 3000);
      }
    };

    connectWs();

    return () => {
      clearTimeout(reconnectTimeout);
      wsRef.current?.close();
    };
  }, []);

  const handleSendMessage = async (text: string) => {
    const now = new Date().toLocaleTimeString();
    setMessages((prev) => [
      ...prev,
      {
        id: `user-${Date.now()}`,
        role: 'user',
        text,
        timestamp: now,
      },
    ]);

    setState('thinking');

    try {
      const res = await fetch(`${API_BASE}/api/command`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: text }),
      });
      const data = await res.json();

      if (data.response) {
        setState('speaking');
        setMessages((prev) => [
          ...prev,
          {
            id: `asst-${Date.now()}`,
            role: 'assistant',
            text: data.response,
            timestamp: new Date().toLocaleTimeString(),
          },
        ]);
        setTimeout(() => setState('idle'), 3000);
      } else {
        setState('idle');
      }
    } catch (err) {
      setState('idle');
      console.error('Command dispatch error:', err);
    }
  };

  const handleQuickAction = async (action: string) => {
    try {
      if (action === 'crawl') {
        await handleSendMessage('Crawl and summarize the top AI news from https://news.ycombinator.com');
        return;
      }
      await fetch(`${API_BASE}/api/action/${action}`, { method: 'POST' });
    } catch (err) {
      console.error('Quick action error:', err);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-transparent relative">
      {/* Status Bar */}
      <div className="fixed top-4 left-4 flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-slate-800 text-[11px] font-mono">
        <span
          className={`w-2 h-2 rounded-full ${
            isWsConnected ? 'bg-emerald-400 animate-pulse' : 'bg-rose-500'
          }`}
        />
        <span className="text-slate-300">
          {isWsConnected ? 'LIVE WS' : 'CONNECTING...'}
        </span>
      </div>

      {/* Main HUD Container */}
      <div className="flex flex-col items-center">
        <OrbVisualizer state={state} onClick={() => setIsDrawerOpen(!isDrawerOpen)} />

        <QuickActions onAction={handleQuickAction} />

        {/* Drawer Toggle */}
        <button
          onClick={() => setIsDrawerOpen(!isDrawerOpen)}
          className="mt-4 flex items-center gap-2 px-4 py-2 rounded-xl glass-panel border border-cyan-500/20 text-xs font-mono text-cyan-300 hover:bg-slate-900/60 transition-all hover:scale-105"
        >
          <MessageSquare className="w-3.5 h-3.5" />
          <span>{isDrawerOpen ? 'Close Drawer' : 'Open Workspace'}</span>
        </button>
      </div>

      {/* Slide-out Workspace Drawer */}
      <ChatDrawer
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
        messages={messages}
        onSendMessage={handleSendMessage}
        isListening={state === 'listening'}
        onToggleMic={() => setState(state === 'listening' ? 'idle' : 'listening')}
      />
    </div>
  );
};
export default App;
