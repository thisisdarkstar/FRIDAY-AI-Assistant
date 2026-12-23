import React, { useState, useEffect, useCallback, useRef } from 'react';
import { OrbVisualizer } from './components/OrbVisualizer';
import { CapsuleBar } from './components/CapsuleBar';
import { ChatDrawer } from './components/ChatDrawer';
import { QuickActions } from './components/QuickActions';
import { ModelSelector } from './components/ModelSelector';
import { VoiceSelector } from './components/VoiceSelector';
import { ConfirmActionModal, PendingConfirmation } from './components/ConfirmActionModal';
import { ErrorToast } from './components/ErrorToast';
import { GuideOverlay } from './components/GuideOverlay';
import { useAssistantSettings } from './hooks/useAssistantSettings';
import { useAssistantWebSocket } from './hooks/useAssistantWebSocket';
import { useVoiceRecognition } from './hooks/useVoiceRecognition';
import { echoDetector } from './voice/EchoDetector';
import { MessageSquare, Activity, Mic, MicOff, Cpu, Square, Send, Minimize2, Crop, X, SlidersHorizontal } from 'lucide-react';
import { DailySettingsModal } from './components/DailySettingsModal';
import { VisualTimerHUD } from './components/VisualTimerHUD';
import { useActiveTimers } from './hooks/useActiveTimers';
import { getApiBase, apiPost, stopSpeechAndTask, loadSessionToken } from './api';

type UiMode = 'capsule' | 'popup' | 'hud';

export const App: React.FC = () => {
  const isElectronShell =
    typeof window !== 'undefined' && Boolean((window as any).electronAPI?.setUiMode);
  const [uiMode, setUiMode] = useState<UiMode>(isElectronShell ? 'capsule' : 'hud');
  const [pendingRegion, setPendingRegion] = useState<{ x: number; y: number; width: number; height: number } | null>(null);
  const pendingRegionRef = React.useRef<{ x: number; y: number; width: number; height: number } | null>(null);
  pendingRegionRef.current = pendingRegion;
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isDailySettingsOpen, setIsDailySettingsOpen] = useState(false);
  const [isVoicePickerOpen, setIsVoicePickerOpen] = useState(false);
  const [clipboardHint, setClipboardHint] = useState<{ category: string; preview: string; content: string } | null>(null);
  const [isStandby, setIsStandby] = useState(false);
  const [capsuleReply, setCapsuleReply] = useState<string>('');
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const lastPreviewMsgIdRef = useRef<string | null>(null);
  const [mainInput, setMainInput] = useState('');
  const [systemStats, setSystemStats] = useState<{ cpu: number; mem: number; battery: number }>({
    cpu: 0,
    mem: 0,
    battery: 100,
  });
  const [pendingConfirmation, setPendingConfirmation] = useState<PendingConfirmation | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Fetch the per-runtime session token once so mutating requests can carry X-Friday-Token.
  useEffect(() => {
    loadSessionToken();
  }, []);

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

  const handleToggleVoicePicker = useCallback(() => {
    if (uiMode === 'capsule') {
      setUiMode('popup');
      setIsVoicePickerOpen(true);
      return;
    }
    setIsVoicePickerOpen((open) => !open);
  }, [uiMode]);

  const [isVoiceActive, setIsVoiceActive] = useState<boolean>(() => {
    try {
      return localStorage.getItem('friday_voice_mode') === 'true';
    } catch {
      return false;
    }
  });

  const ttsVoiceCallbacksRef = React.useRef<{
    onTtsStarted?: (sessionId: string, text: string) => void;
    onTtsChunkStarted?: (sessionId: string, text: string) => void;
    onTtsFinished?: (sessionId: string) => void;
    onTtsCancelled?: (sessionId: string) => void;
    onWakeDetected?: () => void;
    setStandby?: (standby: boolean) => void;
  }>({});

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
    onTtsStarted: (sid, txt) => ttsVoiceCallbacksRef.current.onTtsStarted?.(sid, txt),
    onTtsChunkStarted: (sid, chunk) => ttsVoiceCallbacksRef.current.onTtsChunkStarted?.(sid, chunk),
    onTtsFinished: (sid) => ttsVoiceCallbacksRef.current.onTtsFinished?.(sid),
    onTtsCancelled: (sid) => ttsVoiceCallbacksRef.current.onTtsCancelled?.(sid),
    onWakeDetected: () => ttsVoiceCallbacksRef.current.onWakeDetected?.(),
  });

  // 3. Active Timers & Alarms State
  const { timers, cancelTimer, pauseTimer, resumeTimer, dismissTimer, addOneMinute } = useActiveTimers();

  // 4. Command Dispatcher
  const handleSendMessage = useCallback(
    async (text: string, isVoice: boolean = false) => {
      if (!isVoice) {
        stopSpeechAndTask();
      }

      const userMsgId = `user-${Date.now()}`;
      const now = new Date().toLocaleTimeString();
      setMessages((prev) => [
        ...prev,
        {
          id: userMsgId,
          role: 'user',
          text,
          timestamp: now,
        },
      ]);

      setState('thinking');
      // Do NOT set isSpeakingRef.current = true while thinking; assistant is not speaking yet!

      try {
        const activeRegion = pendingRegionRef.current;
        if (activeRegion) {
          setPendingRegion(null);
          pendingRegionRef.current = null;
        }
        const path = activeRegion
          ? '/api/agent/region-ask'
          : isVoice
            ? '/api/voice/process'
            : '/api/command';
        const payload = activeRegion
          ? { query: text || 'What is this? Explain clearly.', region: activeRegion, speak: true }
          : { command: text, text, speak: true };
        const res = await apiPost(path, payload);
        if (!res.ok) {
          throw new Error(`Request failed (${res.status})`);
        }
        const data = await res.json();

        // If backend ignored utterance because wake word was missing
        if (data.action === 'ignored_no_wake_word') {
          setMessages((prev) => prev.filter((m) => m.id !== userMsgId));
          setState('idle');
          return;
        }

        // Destructive/irreversible action requiring explicit confirmation -> show modal.
        if (data.requires_confirmation && data.pending_confirmation) {
          setPendingConfirmation({
            tool: data.pending_confirmation.tool,
            arguments: data.pending_confirmation.arguments,
            prompt: data.pending_confirmation.prompt || data.response || 'Please confirm this action.',
          });
          setState('idle');
          isSpeakingRef.current = false;
          return;
        }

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
        setErrorMessage(err instanceof Error ? err.message : 'Command failed. Is the FRIDAY backend running?');
        console.error('Command dispatch error:', err);
      }
    },
    [setState, setMessages, isSpeakingRef, lastSpokenTextRef, ttsCooldownTimerRef, isWsConnected]
  );

  // Stop / Cancel: halts TTS playback and cancels any running autonomous task.
  const handleStop = useCallback(() => {
    stopSpeechAndTask();
    isSpeakingRef.current = false;
    setState(isVoiceActive ? 'listening' : 'idle');
  }, [setState, isSpeakingRef, isVoiceActive]);

  // Confirm a pending destructive action by executing it deterministically with confirmed=true.
  const handleConfirmAction = useCallback(async () => {
    const pending = pendingConfirmation;
    setPendingConfirmation(null);
    if (!pending) return;
    setState('thinking');
    try {
      const res = await apiPost('/api/command/confirm', {
        tool: pending.tool,
        arguments: pending.arguments || {},
      });
      const data = await res.json();
      const msg = data.response || (data.success ? 'Done.' : 'Action failed.');
      setMessages((prev) => [
        ...prev,
        { id: `asst-${Date.now()}`, role: 'assistant', text: msg, timestamp: new Date().toLocaleTimeString() },
      ]);
      if (!data.success) setErrorMessage(msg);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : 'Confirmation failed.');
    } finally {
      setState(isVoiceActive ? 'listening' : 'idle');
    }
  }, [pendingConfirmation, setState, setMessages, isVoiceActive]);

  const handleCancelAction = useCallback(() => {
    setPendingConfirmation(null);
    setMessages((prev) => [
      ...prev,
      { id: `asst-${Date.now()}`, role: 'assistant', text: 'Okay, cancelled.', timestamp: new Date().toLocaleTimeString() },
    ]);
  }, [setMessages]);

  // 4. Voice Recognition Hook
  const handleVoiceCommand = useCallback(
    (phrase: string) => {
      let clean = phrase.trim();
      const lower = clean.toLowerCase();
      if (lower.startsWith('hey friday')) clean = clean.substring(10).replace(/^[,\s]+/, '').trim();
      else if (lower.startsWith('hi friday')) clean = clean.substring(9).replace(/^[,\s]+/, '').trim();
      else if (lower.startsWith('friday')) clean = clean.substring(6).replace(/^[,\s]+/, '').trim();

      if (pendingConfirmation) {
        const rawNorm = (clean || phrase).toLowerCase().replace(/[.,!?]+/g, ' ').replace(/\s+/g, ' ').trim();
        const norm = rawNorm.replace(/^(yes|yeah|yep|yup|no|nope)(?:\s+\1)+$/i, '$1');
        if (['yes', 'confirm', 'proceed', 'do it', 'go ahead', 'ok', 'okay', 'sure', 'yeah', 'yup', 'yes please'].includes(norm)) {
          handleConfirmAction();
          return;
        }
        if (['no', 'cancel', 'abort', 'nope', 'dont', "don't", 'never mind', 'nevermind'].includes(norm)) {
          handleCancelAction();
          return;
        }
      }

      handleSendMessage(clean || phrase, true);
    },
    [handleSendMessage, pendingConfirmation, handleConfirmAction, handleCancelAction]
  );

  const handleStateChange = useCallback(
    (newState: 'idle' | 'listening' | 'thinking' | 'speaking') => {
      setState(newState);
    },
    [setState]
  );

  const handleAutopilotClick = useCallback(
    (elementName: string) => {
      handleSendMessage(`click the "${elementName}" button`, false);
    },
    [handleSendMessage]
  );

  const {
    voiceTranscript,
    audioLevel,
    toggleMicrophone,
    pttHold,
    pttRelease,
    onTtsStarted,
    onTtsChunkStarted,
    onTtsFinished,
    onTtsCancelled,
    onWakeDetected,
    setStandby: setVoiceStandby,
  } = useVoiceRecognition({
    isVoiceActive,
    setIsVoiceActive,
    onVoiceCommand: handleVoiceCommand,
    isSpeakingRef,
    lastSpokenTextRef,
    ttsCooldownTimerRef,
    onStateChange: handleStateChange,
  });

  useEffect(() => {
    if (typeof window === 'undefined') return;
    document.body.classList.toggle('capsule-shell', isElectronShell && uiMode !== 'hud');
    const api = (window as any).electronAPI;
    if (api?.setUiMode) {
      api.setUiMode(uiMode);
    }
  }, [uiMode, isElectronShell]);

  useEffect(() => {
    if (pendingConfirmation && uiMode === 'capsule') {
      setUiMode('popup');
    }
  }, [pendingConfirmation, uiMode]);

  useEffect(() => {
    if (typeof window !== 'undefined' && (window as any).electronAPI) {
      const api = (window as any).electronAPI;
      api.toggleVoiceMode(() => {
        toggleMicrophone();
      });
      api.onTogglePopup?.(() => {
        setUiMode((prev) => (prev === 'capsule' ? 'popup' : 'capsule'));
      });
      api.onRegionSelected?.((rect: { x: number; y: number; width: number; height: number }) => {
        setPendingRegion(rect);
        setUiMode((prev) => (prev === 'capsule' ? 'popup' : prev));
      });
    }
  }, [toggleMicrophone]);

  useEffect(() => {
    const onClip = (e: Event) => {
      const detail = (e as CustomEvent).detail;
      if (detail?.content) {
        setClipboardHint(detail);
      }
    };
    window.addEventListener('friday_clipboard_suggestion', onClip);
    return () => window.removeEventListener('friday_clipboard_suggestion', onClip);
  }, []);

  useEffect(() => {
    const onVoiceMode = (e: Event) => {
      const detail = (e as CustomEvent).detail;
      if (typeof detail?.standby === 'boolean') {
        setIsStandby(detail.standby);
        ttsVoiceCallbacksRef.current.setStandby?.(detail.standby);
      }
    };
    window.addEventListener('friday_voice_mode', onVoiceMode);
    return () => window.removeEventListener('friday_voice_mode', onVoiceMode);
  }, []);

  useEffect(() => {
    if (uiMode === 'popup') {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, uiMode]);

  useEffect(() => {
    const last = messages[messages.length - 1];
    if (!last || last.role !== 'assistant' || !last.text) return;
    if (last.id === lastPreviewMsgIdRef.current) return;
    lastPreviewMsgIdRef.current = last.id;

    if (uiMode !== 'capsule') {
      setCapsuleReply('');
      return;
    }

    setCapsuleReply(last.text.replace(/\s+/g, ' ').trim());
    const t = setTimeout(() => setCapsuleReply(''), 6000);
    return () => clearTimeout(t);
  }, [messages, uiMode]);

  useEffect(() => {
    ttsVoiceCallbacksRef.current = {
      onTtsStarted,
      onTtsChunkStarted,
      onTtsFinished,
      onTtsCancelled,
      onWakeDetected,
      setStandby: setVoiceStandby,
    };
  }, [onTtsStarted, onTtsChunkStarted, onTtsFinished, onTtsCancelled, onWakeDetected, setVoiceStandby]);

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

  if (uiMode !== 'hud') {
    const recentMessages = messages.slice(-16);
    return (
      <div className={`w-screen h-screen flex flex-col items-center ${uiMode === 'capsule' ? 'justify-center' : 'justify-end p-2'} bg-transparent select-none overflow-hidden font-sans`}>
        {uiMode === 'popup' && (
          <div className="friday-glass-popup friday-popup-in w-[424px] flex-1 min-h-0 mb-2.5 rounded-2xl border border-cyan-400/25 flex flex-col overflow-hidden">
            {/* Compact Popup Header */}
            <div className="app-drag flex items-center justify-between px-3.5 py-2.5 border-b border-slate-800/80 bg-slate-900/50">
              <div className="flex items-center gap-2">
                <span className="text-xs font-mono font-bold tracking-wider text-cyan-400">FRIDAY</span>
                <span className="text-[10px] font-mono text-slate-400">
                  CPU {systemStats.cpu}% · RAM {systemStats.mem}%
                </span>
              </div>
              <div className="app-no-drag flex items-center gap-1.5">
                <ModelSelector
                  currentModel={currentModel}
                  availableModels={availableModels}
                  onSelectModel={selectModel}
                  onRefreshModels={refreshModels}
                />
                <button
                  type="button"
                  onClick={() => setIsDailySettingsOpen(true)}
                  title="Daily Assistant & Health Settings"
                  className="p-1.5 rounded-lg text-slate-400 hover:text-cyan-300 hover:bg-slate-800/80 transition-colors"
                >
                  <SlidersHorizontal className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => setUiMode('capsule')}
                  title="Collapse to Capsule"
                  className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/80 transition-colors"
                >
                  <Minimize2 className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>

            {/* Workstation Preset Quick Pills */}
            <div className="flex items-center gap-1.5 px-3.5 py-1.5 border-b border-slate-800/60 bg-slate-900/25 overflow-x-auto">
              <span className="text-[10px] font-mono text-slate-500 shrink-0">Presets:</span>
              {(['coding', 'research', 'focus'] as const).map((preset) => (
                <button
                  key={preset}
                  type="button"
                  onClick={() => handleSendMessage(`arrange workspace ${preset}`, false)}
                  className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/40 transition-colors capitalize shrink-0"
                >
                  {preset}
                </button>
              ))}
              <button
                type="button"
                onClick={async () => {
                  try {
                    const res = await fetch(`${getApiBase()}/api/briefing`);
                    const data = await res.json();
                    if (data?.text) {
                      setMessages((prev) => [
                        ...prev,
                        { id: `brief-${Date.now()}`, role: 'assistant', text: data.text, timestamp: new Date().toLocaleTimeString() },
                      ]);
                    }
                  } catch {}
                }}
                className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-emerald-300 hover:border-emerald-500/40 transition-colors shrink-0"
              >
                Brief
              </button>
              <button
                type="button"
                onClick={() => handleSendMessage('list my projects', false)}
                className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-900/90 border border-slate-800 text-cyan-400/90 hover:text-cyan-300 hover:border-cyan-500/40 transition-colors shrink-0"
              >
                D:\Projects
              </button>
            </div>

            {/* Active Timers */}
            {timers.length > 0 && (
              <div className="px-3 pt-2">
                <VisualTimerHUD
                  timers={timers}
                  onCancel={cancelTimer}
                  onPause={pauseTimer}
                  onResume={resumeTimer}
                  onDismiss={dismissTimer}
                  onAddOneMinute={addOneMinute}
                />
              </div>
            )}

            {/* Compact Conversation Feed */}
            <div className="flex-1 min-h-0 overflow-y-auto px-3.5 py-3 space-y-2.5">
              {recentMessages.map((msg) => (
                <div
                  key={msg.id}
                  className={`friday-msg-in flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}
                >
                  <div
                    className={`max-w-[88%] px-3 py-2 rounded-xl text-xs leading-relaxed whitespace-pre-wrap break-words ${
                      msg.role === 'user'
                        ? 'bg-cyan-500/15 border border-cyan-500/30 text-cyan-50'
                        : 'bg-slate-900/90 border border-slate-800 text-slate-200'
                    }`}
                  >
                    {msg.text}
                  </div>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            {/* Clipboard Sentry Suggestion */}
            {clipboardHint && (
              <div className="flex items-center justify-between gap-2 px-3 py-1.5 border-t border-amber-500/30 bg-amber-950/30 text-[11px] text-amber-100">
                <span className="truncate font-mono">
                  Copied {clipboardHint.category.replace('_', ' ')}: {clipboardHint.preview}
                </span>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => {
                      const c = clipboardHint.content;
                      setClipboardHint(null);
                      handleSendMessage(`Explain and help with this copied ${clipboardHint.category.replace('_', ' ')}:\n${c}`, false);
                    }}
                    className="px-2 py-0.5 rounded-md bg-amber-500/20 border border-amber-400/40 hover:bg-amber-500/30 text-amber-100"
                  >
                    Ask
                  </button>
                  <button
                    type="button"
                    onClick={() => setClipboardHint(null)}
                    className="p-0.5 text-slate-400 hover:text-white"
                    title="Dismiss"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            )}

            {/* Pending Region-to-Ask Badge */}
            {pendingRegion && (
              <div className="flex items-center justify-between gap-2 px-3 py-1.5 border-t border-cyan-500/30 bg-cyan-950/35 text-[11px] text-cyan-200">
                <span className="truncate font-mono">
                  Region selected: {pendingRegion.width}×{pendingRegion.height}
                </span>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => handleSendMessage('What is this? Explain clearly.', false)}
                    className="px-2 py-0.5 rounded-md bg-cyan-500/20 border border-cyan-400/40 hover:bg-cyan-500/30 text-cyan-100"
                  >
                    Explain
                  </button>
                  <button
                    type="button"
                    onClick={() => setPendingRegion(null)}
                    className="p-0.5 text-slate-400 hover:text-white"
                    title="Clear region"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            )}

            {/* Popup Input Bar */}
            <form
              onSubmit={handleMainInputSubmit}
              className="flex items-center gap-2 px-3 py-2.5 border-t border-slate-800/80 bg-slate-900/40"
            >
              {isElectronShell && (
                <button
                  type="button"
                  onClick={() => (window as any).electronAPI?.startRegionSnip?.()}
                  className="p-2 rounded-xl bg-slate-900/90 border border-slate-800 text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors"
                  title="Region-to-Ask (Ctrl+Alt+A)"
                >
                  <Crop className="w-3.5 h-3.5" />
                </button>
              )}
              <input
                type="text"
                value={mainInput}
                onChange={(e) => setMainInput(e.target.value)}
                placeholder={pendingRegion ? 'Ask about this region...' : 'Ask FRIDAY...'}
                className="flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"
              />
              <button
                type="submit"
                disabled={!mainInput.trim() && !pendingRegion}
                className="p-2 rounded-xl bg-cyan-500/20 border border-cyan-500/40 text-cyan-300 hover:bg-cyan-500/30 disabled:opacity-40 transition-colors"
                title="Send"
              >
                <Send className="w-3.5 h-3.5" />
              </button>
            </form>
          </div>
        )}

        {uiMode === 'popup' && isVoicePickerOpen && (
          <div className="relative w-[424px] flex justify-end pr-2 z-50">
            <VoiceSelector
              currentVoice={currentVoice}
              onSelectVoice={handleVoiceSwitched}
              defaultOpen
              placement="up"
              hideTrigger
              onClose={() => setIsVoicePickerOpen(false)}
            />
          </div>
        )}

        <CapsuleBar
          state={state}
          isVoiceActive={isVoiceActive}
          isStandby={isStandby}
          audioLevel={audioLevel}
          transcript={voiceTranscript}
          latestReply={capsuleReply}
          isPopupOpen={uiMode === 'popup'}
          currentVoice={currentVoice}
          isVoicePickerOpen={isVoicePickerOpen}
          onToggleVoicePicker={handleToggleVoicePicker}
          onToggleMic={toggleMicrophone}
          onPttHold={pttHold}
          onPttRelease={pttRelease}
          onStop={handleStop}
          onTogglePopup={() => setUiMode((m) => (m === 'capsule' ? 'popup' : 'capsule'))}
          onOpenHud={() => setUiMode('hud')}
        />

        <ConfirmActionModal
          pending={pendingConfirmation}
          onConfirm={handleConfirmAction}
          onCancel={handleCancelAction}
        />
        <ErrorToast message={errorMessage} onDismiss={() => setErrorMessage(null)} />
        <DailySettingsModal
          isOpen={isDailySettingsOpen}
          onClose={() => setIsDailySettingsOpen(false)}
          onRunBriefing={async () => {
            try {
              const res = await fetch(`${getApiBase()}/api/briefing`);
              const data = await res.json();
              if (data?.text) {
                setUiMode((prev) => (prev === 'capsule' ? 'popup' : prev));
                setMessages((prev) => [
                  ...prev,
                  { id: `brief-${Date.now()}`, role: 'assistant', text: data.text, timestamp: new Date().toLocaleTimeString() },
                ]);
              }
            } catch {}
          }}
        />
        <GuideOverlay onAutopilotClick={handleAutopilotClick} />
      </div>
    );
  }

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

        <div className="flex items-center gap-2">
          {isElectronShell && (
            <button
              type="button"
              onClick={() => setUiMode('capsule')}
              title="Collapse to Floating Capsule"
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-full glass-panel border border-cyan-500/30 text-[11px] font-mono text-cyan-300 hover:bg-cyan-500/15 transition-colors"
            >
              <Minimize2 className="w-3.5 h-3.5" />
              <span>Capsule</span>
            </button>
          )}
          <ModelSelector
            currentModel={currentModel}
            availableModels={availableModels}
            onSelectModel={selectModel}
            onRefreshModels={refreshModels}
          />
        </div>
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
            onMouseDown={() => pttHold()}
            onMouseUp={() => pttRelease()}
            onTouchStart={() => pttHold()}
            onTouchEnd={() => pttRelease()}
            title={isVoiceActive ? 'Mute Voice (or hold to Push-to-Talk)' : 'Activate Voice Mode (or hold to Push-to-Talk)'}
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

          {(state === 'thinking' || state === 'speaking') && (
            <button
              type="button"
              onClick={handleStop}
              title="Stop / Cancel"
              aria-label="Stop or cancel the current action"
              className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-rose-500/90 hover:bg-rose-400 text-white font-mono text-xs font-bold transition-all shadow-lg shadow-rose-500/25 active:scale-95"
            >
              <Square className="w-3.5 h-3.5" />
              STOP
            </button>
          )}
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

      {/* Destructive-action confirmation modal */}
      <ConfirmActionModal
        pending={pendingConfirmation}
        onConfirm={handleConfirmAction}
        onCancel={handleCancelAction}
      />

      {/* Transient error surface */}
      <ErrorToast message={errorMessage} onDismiss={() => setErrorMessage(null)} />

      {/* Visual Co-Pilot Spotlight & Guidance Overlay */}
      <GuideOverlay onAutopilotClick={handleAutopilotClick} />
    </div>
  );
};

export default App;
