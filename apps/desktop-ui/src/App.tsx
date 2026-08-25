import React, { useState, useEffect, useRef } from 'react';
import { OrbVisualizer, AssistantState } from './components/OrbVisualizer';
import { ChatDrawer, ChatMessage } from './components/ChatDrawer';
import { QuickActions } from './components/QuickActions';
import { Sparkles, MessageSquare, Activity, Volume2, Mic, MicOff, Cpu } from 'lucide-react';

const API_BASE = 'http://127.0.0.1:9999';
const WS_URL = 'ws://127.0.0.1:9999/ws';

export const App: React.FC = () => {
  const [state, setState] = useState<AssistantState>('idle');
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isWsConnected, setIsWsConnected] = useState(false);
  const [isVoiceActive, setIsVoiceActive] = useState(false);
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [currentModel, setCurrentModel] = useState('qwen2.5:1.5b');
  
  const wsRef = useRef<WebSocket | null>(null);
  const recognitionRef = useRef<any>(null);
  const isSpeakingRef = useRef<boolean>(false);
  const lastSpokenTextRef = useRef<string>('');
  const ttsCooldownTimerRef = useRef<any>(null);

  // Initialize Speech Recognition with Acoustic Echo Gating
  useEffect(() => {
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (SpeechRecognition) {
      const recognizer = new SpeechRecognition();
      recognizer.continuous = true;
      recognizer.interimResults = true;
      recognizer.lang = 'en-US';

      recognizer.onstart = () => {
        setIsVoiceActive(true);
        console.log('[STT] Voice recognition active.');
      };

      recognizer.onresult = (event: any) => {
        // Acoustic Echo Gate: If assistant is currently speaking or in cooldown, discard captured audio!
        if (isSpeakingRef.current) {
          console.log('[STT Gate] Discarding speaker audio feedback while assistant is speaking.');
          return;
        }

        let interim = '';
        let final = '';

        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            final += event.results[i][0].transcript;
          } else {
            interim += event.results[i][0].transcript;
          }
        }

        const currentText = final || interim;
        setVoiceTranscript(currentText);

        if (final.trim()) {
          console.log('[STT] Final transcription:', final);
          handleVoiceCommand(final.trim());
        }
      };

      recognizer.onerror = (err: any) => {
        console.warn('[STT] Recognition error:', err.error);
        if (err.error !== 'no-speech') {
          setIsVoiceActive(false);
        }
      };

      recognizer.onend = () => {
        // Auto-restart if user kept voice active
        if (isVoiceActive) {
          try {
            recognizer.start();
          } catch (_) {}
        }
      };

      recognitionRef.current = recognizer;
    }
  }, [isVoiceActive]);

  const toggleMicrophone = () => {
    if (!recognitionRef.current) {
      alert('Speech recognition is not supported in this browser. Please use Google Chrome or Microsoft Edge.');
      return;
    }

    if (isVoiceActive) {
      setIsVoiceActive(false);
      recognitionRef.current.stop();
      setState('idle');
    } else {
      setIsVoiceActive(true);
      setState('listening');
      try {
        recognitionRef.current.start();
      } catch (_) {}
    }
  };

  // WebSocket Telemetry Connection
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

            if (data.event === 'tts_start') {
              isSpeakingRef.current = true;
              clearTimeout(ttsCooldownTimerRef.current);
              setState('speaking');
            } else if (data.event === 'tts_end') {
              // Add a 1.2s acoustic cooldown before unmuting STT to catch room reverb
              ttsCooldownTimerRef.current = setTimeout(() => {
                isSpeakingRef.current = false;
                setState(isVoiceActive ? 'listening' : 'idle');
              }, 1200);
            } else if (data.event === 'model_switched') {
              if (data.data?.model) {
                setCurrentModel(data.data.model);
              }
            } else if (data.event === 'tool_call') {
              setState('thinking');
              setMessages((prev) => [
                ...prev,
                {
                  id: `tool-${Date.now()}`,
                  role: 'tool',
                  toolName: data.data.name,
                  text: `Tool: ${data.data.name}(${JSON.stringify(data.data.arguments || {})})`,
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
                  text: `Result: ${JSON.stringify(data.data.result || {}).slice(0, 250)}`,
                  timestamp: now,
                },
              ]);
            } else if (data.event === 'response') {
              setState('speaking');
              isSpeakingRef.current = true;
              lastSpokenTextRef.current = (data.data.text || '').toLowerCase().trim();

              setMessages((prev) => [
                ...prev,
                {
                  id: `resp-${Date.now()}`,
                  role: 'assistant',
                  text: data.data.text || '',
                  timestamp: now,
                },
              ]);

              clearTimeout(ttsCooldownTimerRef.current);
              ttsCooldownTimerRef.current = setTimeout(() => {
                isSpeakingRef.current = false;
                setState(isVoiceActive ? 'listening' : 'idle');
              }, 3500);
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
      clearTimeout(ttsCooldownTimerRef.current);
      wsRef.current?.close();
    };
  }, [isVoiceActive]);

  const handleVoiceCommand = async (text: string) => {
    // If the captured text is just an echo of the assistant's own previous response, drop it!
    const cleanLower = text.toLowerCase().trim();
    if (lastSpokenTextRef.current && (
      lastSpokenTextRef.current.includes(cleanLower) ||
      cleanLower.includes(lastSpokenTextRef.current)
    )) {
      console.log('[STT Echo Filter] Dropping detected assistant echo:', text);
      return;
    }

    let cleanText = text;
    // Strip wake word prefix if spoken
    if (cleanText.toLowerCase().startsWith('friday')) {
      cleanText = cleanText.substring(6).trim();
    } else if (cleanText.toLowerCase().startsWith('hey friday')) {
      cleanText = cleanText.substring(10).trim();
    }

    if (!cleanText) {
      setState('listening');
      return;
    }

    await handleSendMessage(cleanText, true);
  };

  const handleSendMessage = async (text: string, isVoice: boolean = false) => {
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
    isSpeakingRef.current = true; // Gate mic while processing command

    try {
      const endpoint = isVoice ? `${API_BASE}/api/voice/process` : `${API_BASE}/api/command`;
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: text, text, speak: true }),
      });
      const data = await res.json();
      const responseText = data.response || data.text || '';

      if (responseText) {
        setState('speaking');
        lastSpokenTextRef.current = responseText.toLowerCase().trim();
        setMessages((prev) => [
          ...prev,
          {
            id: `asst-${Date.now()}`,
            role: 'assistant',
            text: responseText,
            timestamp: new Date().toLocaleTimeString(),
          },
        ]);

        clearTimeout(ttsCooldownTimerRef.current);
        ttsCooldownTimerRef.current = setTimeout(() => {
          isSpeakingRef.current = false;
          setState(isVoiceActive ? 'listening' : 'idle');
        }, 3500);
      } else {
        isSpeakingRef.current = false;
        setState(isVoiceActive ? 'listening' : 'idle');
      }
    } catch (err) {
      isSpeakingRef.current = false;
      setState(isVoiceActive ? 'listening' : 'idle');
      console.error('Command dispatch error:', err);
    }
  };

  const handleModelChange = async (model: string, provider: string) => {
    try {
      const res = await fetch(`${API_BASE}/api/models/switch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model, provider }),
      });
      const data = await res.json();
      if (data.success) {
        setCurrentModel(model);
        console.log(`[Model] Switched to ${model} (${provider})`);
      }
    } catch (err) {
      console.error('Model switch error:', err);
    }
  };

  const handleQuickAction = async (action: string) => {
    try {
      if (action === 'crawl') {
        await handleSendMessage('Crawl and extract top tech articles from https://news.ycombinator.com');
        return;
      }
      await fetch(`${API_BASE}/api/action/${action}`, { method: 'POST' });
    } catch (err) {
      console.error('Quick action error:', err);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-transparent relative select-none">
      {/* Top Status Indicators */}
      <div className="fixed top-4 left-4 flex items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-slate-800 text-[11px] font-mono shadow-lg">
          <span
            className={`w-2 h-2 rounded-full ${
              isWsConnected ? 'bg-emerald-400 animate-pulse' : 'bg-rose-500'
            }`}
          />
          <span className="text-slate-300">
            {isWsConnected ? 'ONLINE' : 'CONNECTING...'}
          </span>
        </div>

        <button
          onClick={toggleMicrophone}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-[11px] font-mono transition-all shadow-lg ${
            isVoiceActive
              ? 'bg-rose-950/60 border-rose-500 text-rose-300 animate-pulse'
              : 'glass-panel border-slate-800 text-slate-400 hover:text-white'
          }`}
        >
          {isVoiceActive ? <Mic className="w-3 h-3 text-rose-400" /> : <MicOff className="w-3 h-3" />}
          <span>{isVoiceActive ? 'MIC ACTIVE ("Friday")' : 'MIC MUTED'}</span>
        </button>

        {/* Active Model Pill */}
        <div className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-full glass-panel border border-slate-800 text-[11px] font-mono text-cyan-300 shadow-lg">
          <Cpu className="w-3 h-3 text-cyan-400" />
          <span>{currentModel}</span>
        </div>
      </div>

      {/* Main Holographic HUD */}
      <div className="flex flex-col items-center">
        <OrbVisualizer
          state={state}
          onClick={() => setIsDrawerOpen(!isDrawerOpen)}
        />

        {/* Real-time Voice Live Subtitle */}
        {voiceTranscript && isVoiceActive && (
          <div className="mt-3 px-4 py-1.5 rounded-xl bg-slate-950/70 border border-cyan-500/20 text-xs font-mono text-cyan-200 max-w-md text-center truncate shadow-lg">
            "{voiceTranscript}"
          </div>
        )}

        <QuickActions onAction={handleQuickAction} />

        {/* Drawer Toggle Button */}
        <button
          onClick={() => setIsDrawerOpen(!isDrawerOpen)}
          className="mt-4 flex items-center gap-2 px-4 py-2 rounded-xl glass-panel border border-cyan-500/30 text-xs font-mono text-cyan-300 hover:bg-slate-900/60 transition-all hover:scale-105 shadow-xl"
        >
          <MessageSquare className="w-3.5 h-3.5" />
          <span>{isDrawerOpen ? 'Hide Workspace' : 'Open Workspace'}</span>
        </button>
      </div>

      {/* Slide-out Workspace Drawer */}
      <ChatDrawer
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
        messages={messages}
        onSendMessage={(txt) => handleSendMessage(txt, false)}
        isListening={isVoiceActive}
        onToggleMic={toggleMicrophone}
        currentModel={currentModel}
        onModelChange={handleModelChange}
      />
    </div>
  );
};
export default App;
