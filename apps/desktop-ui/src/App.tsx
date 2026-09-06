import React, { useState, useEffect, useCallback } from 'react';
import { OrbVisualizer } from './components/OrbVisualizer';
import { ChatDrawer } from './components/ChatDrawer';
import { QuickActions } from './components/QuickActions';
import { ModelSelector } from './components/ModelSelector';
import { useAssistantSettings } from './hooks/useAssistantSettings';
import { useAssistantWebSocket } from './hooks/useAssistantWebSocket';
import { useVoiceRecognition } from './hooks/useVoiceRecognition';
import { echoDetector } from './voice/EchoDetector';
import { MessageSquare, Activity, Mic, MicOff, Cpu } from 'lucide-react';
import { VisualTimerHUD } from './components/VisualTimerHUD';
import { useActiveTimers } from './hooks/useActiveTimers';

const getApiBase = () => {
  if (window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return window.location.origin || 'http://127.0.0.1:9999';
};

export const App: React.FC = () => {
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [mainInput, setMainInput] = useState('');
  const [systemStats, setSystemStats] = useState<{ cpu: number; mem: number; battery: number }>({
    cpu: 0,
    mem: 0,
    battery: 100,
  });

  // 1. Assistant Settings Hook (Models & Voices)
  const {
    currentModel,
    currentVoice,
    availableModels,
    setCurrentModel,
    setCurrentVoice,
    selectModel,
    selectVoice,
    refreshModels,
  } = useAssistantSettings();

  const handleModelSwitched = useCallback(
    (model: string, provider: string) => {
      setCurrentModel(model);
      localStorage.setItem('friday_selected_model', model);
      if (provider) localStorage.setItem('friday_selected_provider', provider);
    },
    [setCurrentModel]
  );

  const handleVoiceSwitched = useCallback(
    (voiceId: string) => {
      setCurrentVoice(voiceId);
      localStorage.setItem('friday_selected_voice', voiceId);
    },
    [setCurrentVoice]
  );

  const [isVoiceActive, setIsVoiceActive] = useState<boolean>(() => {
    try {
      return localStorage.getItem('friday_voice_mode') === 'true';
    } catch {
      return false;
    }
  });

  // 2. WebSocket Telemetry Hook
  const {
    state,
    setState,
    messages,
    setMessages,
    isWsConnected,
    isSpeakingRef,
    lastSpokenTextRef,
    ttsCooldownTimerRef,
  } = useAssistantWebSocket({
    isVoiceActive,
    onModelSwitched: handleModelSwitched,
    onVoiceSwitched: handleVoiceSwitched,
  });

  // 3. Active Timers & Alarms State
  const { timers, cancelTimer, pauseTimer, resumeTimer, dismissTimer, addOneMinute } = useActiveTimers();

  // 4. Command Dispatcher
  const handleSendMessage = useCallback(
    async (text: string, isVoice: boolean = false) => {
      const apiBase = getApiBase();
      fetch(`${apiBase}/api/tts/stop`, { method: 'POST' }).catch(() => {});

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
      // Do NOT set isSpeakingRef.current = true while thinking; assistant is not speaking yet!

      try {
        const endpoint = isVoice ? `${apiBase}/api/voice/process` : `${apiBase}/api/command`;
        const res = await fetch(endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ command: text, text, speak: true }),
        });
        const data = await res.json();
        const responseText = data.response || data.text || '';

        if (responseText) {
          setState('speaking');
          isSpeakingRef.current = true;
          lastSpokenTextRef.current = responseText.toLowerCase().trim();
          echoDetector.registerSpokenText(responseText);
          setMessages((prev) => {
            if (
              prev.length > 0 &&
              prev[prev.length - 1].role === 'assistant' &&
              prev[prev.length - 1].text === responseText
            ) {
              return prev;
            }
            return [
              ...prev,
              {
                id: `asst-${Date.now()}`,
                role: 'assistant',
                text: responseText,
                timestamp: new Date().toLocaleTimeString(),
              },
            ];
          });

          if (!isWsConnected) {
            clearTimeout(ttsCooldownTimerRef.current);
            const estimatedMs = Math.min(90000, Math.max(8000, responseText.split(' ').length * 600 + 4000));
            ttsCooldownTimerRef.current = setTimeout(() => {
              isSpeakingRef.current = false;
              setState('idle');
            }, estimatedMs);
          }
        } else {
          isSpeakingRef.current = false;
          setState('idle');
        }
      } catch (err) {
        isSpeakingRef.current = false;
        setState('idle');
        console.error('Command dispatch error:', err);
      }
    },
    [setState, setMessages, isSpeakingRef, lastSpokenTextRef, ttsCooldownTimerRef, isWsConnected]
  );

  // 4. Voice Recognition Hook
  const handleVoiceCommand = useCallback(
    (phrase: string) => {
      let clean = phrase.trim();
      const lower = clean.toLowerCase();
      if (lower.startsWith('hey friday')) clean = clean.substring(10).replace(/^[,\s]+/, '').trim();
      else if (lower.startsWith('hi friday')) clean = clean.substring(9).replace(/^[,\s]+/, '').trim();
      else if (lower.startsWith('friday')) clean = clean.substring(6).replace(/^[,\s]+/, '').trim();
      handleSendMessage(clean || phrase, true);
    },
    [handleSendMessage]
  );

  const handleStateChange = useCallback(
    (newState: 'idle' | 'listening' | 'thinking' | 'speaking') => {
      setState(newState);
    },
    [setState]
  );

  const { voiceTranscript, toggleMicrophone } = useVoiceRecognition({
    isVoiceActive,
    setIsVoiceActive,
    onVoiceCommand: handleVoiceCommand,
    isSpeakingRef,
    lastSpokenTextRef,
    ttsCooldownTimerRef,
    onStateChange: handleStateChange,
  });

  // 5. Hardware Vitals Polling
  useEffect(() => {
    let isMounted = true;
    const apiBase = getApiBase();
    const fetchStats = () => {
      fetch(`${apiBase}/api/telemetry`)
        .then((r) => r.json())
        .then((data) => {
          if (!isMounted) return;
          if (data.telemetry) {
            setSystemStats({
              cpu: Math.round(data.telemetry.cpu_percent || 0),
              mem: Math.round(data.telemetry.memory_percent || 0),
              battery: Math.round(data.telemetry.battery?.percent || 100),
            });
          }
        })
        .catch(() => {});
    };

    fetchStats();
    const timer = setInterval(fetchStats, 5000);
    return () => {
      isMounted = false;
      clearInterval(timer);
    };
  }, []);

  const handleMainInputSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!mainInput.trim()) return;
    handleSendMessage(mainInput.trim(), false);
    setMainInput('');
  };

  const handleQuickAction = async (action: string) => {
    if (action === 'crawl') {
      await handleSendMessage('Crawl and summarize top 5 tech articles from https://news.ycombinator.com');
    } else if (action === 'weather') {
      await handleSendMessage('What is the current weather forecast?');
    } else if (action === 'health') {
      await handleSendMessage('Run system diagnostics and report CPU, memory, and disk health.');
    } else if (action === 'downloads') {
      await handleSendMessage('List the latest 5 downloaded files in my Downloads directory.');
    } else if (action === 'timer') {
      await handleSendMessage('Set a 1 minute timer for quick focus.');
    }
  };

  return (
    <div className="min-h-screen w-full flex flex-col items-center justify-between p-4 sm:p-6 bg-slate-950/95 relative select-none overflow-hidden font-sans">
      {/* 3D Holographic Globe Component */}
      <OrbVisualizer
        state={state}
        onClick={() => setIsDrawerOpen(!isDrawerOpen)}
      />

      {/* Top Holographic Navigation Bar */}
      <div className="fixed top-4 left-4 right-4 flex items-center justify-between z-30 pointer-events-auto">
        <div className="flex items-center gap-2.5">
          <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-full glass-panel border border-cyan-500/30 text-[11px] font-mono shadow-2xl backdrop-blur-md">
            <span
              className={`w-2 h-2 rounded-full ${
                isWsConnected ? 'bg-cyan-400 animate-pulse glow-cyan' : 'bg-rose-500'
              }`}
            />
            <span className="text-slate-200 font-bold tracking-wider">
              {isWsConnected ? 'FRIDAY // v2.1' : 'DISCONNECTED'}
            </span>
          </div>

          <button
            onClick={toggleMicrophone}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-full border text-[11px] font-mono transition-all shadow-2xl backdrop-blur-md ${
              isVoiceActive
                ? 'bg-rose-950/80 border-rose-500 text-rose-300 shadow-rose-500/30 animate-pulse'
                : 'glass-panel border-slate-800 text-slate-400 hover:text-white hover:border-slate-700'
            }`}
          >
            {isVoiceActive ? <Mic className="w-3.5 h-3.5 text-rose-400" /> : <MicOff className="w-3.5 h-3.5" />}
            <span>{isVoiceActive ? 'VOICE LISTENING ("Friday")' : 'MIC OFF'}</span>
          </button>

          <div className="hidden lg:flex items-center gap-3 px-3.5 py-1.5 rounded-full glass-panel border border-slate-800 text-[11px] font-mono text-slate-400 backdrop-blur-md">
            <div className="flex items-center gap-1">
              <Cpu className="w-3 h-3 text-cyan-400" />
              <span>CPU: <strong className="text-slate-200">{systemStats.cpu}%</strong></span>
            </div>
            <div className="flex items-center gap-1">
              <Activity className="w-3 h-3 text-emerald-400" />
              <span>RAM: <strong className="text-slate-200">{systemStats.mem}%</strong></span>
            </div>
          </div>
        </div>

        <ModelSelector
          currentModel={currentModel}
          availableModels={availableModels}
          onSelectModel={selectModel}
          onRefreshModels={refreshModels}
        />
      </div>

      {/* Center Subtitle & Live Transcript Box */}
      <div className="flex-1 flex flex-col items-center justify-center z-10 pointer-events-none mt-12 max-w-xl w-full px-4">
        {voiceTranscript && isVoiceActive && (
          <div className="mb-4 px-6 py-3 rounded-2xl glass-panel-glow border border-cyan-400/40 text-xs font-mono text-cyan-200 max-w-lg text-center shadow-2xl backdrop-blur-xl animate-in fade-in zoom-in duration-200 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
            <span className="italic">"{voiceTranscript}"</span>
          </div>
        )}
      </div>

      {/* Bottom Floating Control Console */}
      <div className="flex flex-col items-center z-20 pointer-events-auto pb-3 gap-3 w-full max-w-3xl px-4">
        {/* Holographic Active Timer & Countdown HUD */}
        <VisualTimerHUD
          timers={timers}
          onCancel={cancelTimer}
          onPause={pauseTimer}
          onResume={resumeTimer}
          onDismiss={dismissTimer}
          onAddOneMinute={addOneMinute}
        />

        <form
          onSubmit={handleMainInputSubmit}
          className="w-full flex items-center gap-2 p-1.5 pl-4 rounded-2xl glass-panel-glow border border-cyan-500/30 shadow-2xl backdrop-blur-2xl transition-all focus-within:border-cyan-400 focus-within:shadow-cyan-500/20"
        >
          <input
            type="text"
            value={mainInput}
            onChange={(e) => setMainInput(e.target.value)}
            placeholder='Ask Friday, execute command, or say "Friday"...'
            className="flex-1 bg-transparent border-none text-xs sm:text-sm text-slate-100 placeholder-slate-500 focus:outline-none font-sans"
          />

          <button
            type="button"
            onClick={toggleMicrophone}
            title={isVoiceActive ? 'Mute Voice' : 'Activate Voice Mode'}
            className={`p-2 rounded-xl border transition-all ${
              isVoiceActive
                ? 'bg-rose-500/20 border-rose-500 text-rose-400 animate-pulse'
                : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white'
            }`}
          >
            <Mic className="w-4 h-4" />
          </button>

          <button
            type="submit"
            disabled={!mainInput.trim()}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-mono text-xs font-bold transition-all shadow-lg shadow-cyan-500/25 hover:scale-105 active:scale-95 disabled:opacity-40 disabled:pointer-events-none"
          >
            SEND
          </button>
        </form>

        <QuickActions onAction={handleQuickAction} />

        <button
          onClick={() => setIsDrawerOpen(!isDrawerOpen)}
          className="flex items-center gap-2 px-5 py-1.5 rounded-xl glass-panel border border-cyan-500/20 text-[11px] font-mono text-cyan-300 hover:bg-slate-900/90 transition-all hover:scale-105 shadow-2xl backdrop-blur-md"
        >
          <MessageSquare className="w-3.5 h-3.5" />
          <span>{isDrawerOpen ? 'Close Telemetry' : `Telemetry & Workspace (${messages.length})`}</span>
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
        onModelChange={selectModel}
        currentVoice={currentVoice}
        onVoiceChange={selectVoice}
        availableModels={availableModels}
      />
    </div>
  );
};

export default App;
