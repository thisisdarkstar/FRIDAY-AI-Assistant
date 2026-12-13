import { useState, useEffect, useRef } from 'react';
import { AssistantState } from '../components/OrbVisualizer';
import { ChatMessage } from '../components/ChatDrawer';
import { getAuthenticatedWsUrl } from '../api';

interface UseAssistantWebSocketProps {
  isVoiceActive?: boolean;
  onModelSwitched?: (model: string, provider: string) => void;
  onVoiceSwitched?: (voiceId: string) => void;
  onTtsStarted?: (sessionId: string, text: string) => void;
  onTtsChunkStarted?: (sessionId: string, text: string) => void;
  onTtsFinished?: (sessionId: string) => void;
  onTtsCancelled?: (sessionId: string) => void;
  onWakeDetected?: () => void;
}

export function useAssistantWebSocket({
  isVoiceActive = false,
  onModelSwitched,
  onVoiceSwitched,
  onTtsStarted,
  onTtsChunkStarted,
  onTtsFinished,
  onTtsCancelled,
  onWakeDetected,
}: UseAssistantWebSocketProps = {}) {
  const [state, setState] = useState<AssistantState>('idle');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isWsConnected, setIsWsConnected] = useState(false);

  const wsRef = useRef<WebSocket | null>(null);
  const isSpeakingRef = useRef<boolean>(false);
  const lastSpokenTextRef = useRef<string>('');
  const ttsCooldownTimerRef = useRef<any>(null);

  const onModelSwitchedRef = useRef(onModelSwitched);
  const onVoiceSwitchedRef = useRef(onVoiceSwitched);
  const isVoiceActiveRef = useRef(isVoiceActive);
  const onTtsStartedRef = useRef(onTtsStarted);
  const onTtsChunkStartedRef = useRef(onTtsChunkStarted);
  const onTtsFinishedRef = useRef(onTtsFinished);
  const onTtsCancelledRef = useRef(onTtsCancelled);
  const onWakeDetectedRef = useRef(onWakeDetected);

  useEffect(() => {
    onModelSwitchedRef.current = onModelSwitched;
    onVoiceSwitchedRef.current = onVoiceSwitched;
    isVoiceActiveRef.current = isVoiceActive;
    onTtsStartedRef.current = onTtsStarted;
    onTtsChunkStartedRef.current = onTtsChunkStarted;
    onTtsFinishedRef.current = onTtsFinished;
    onTtsCancelledRef.current = onTtsCancelled;
    onWakeDetectedRef.current = onWakeDetected;
  }, [
    onModelSwitched,
    onVoiceSwitched,
    isVoiceActive,
    onTtsStarted,
    onTtsChunkStarted,
    onTtsFinished,
    onTtsCancelled,
    onWakeDetected,
  ]);

  useEffect(() => {
    let reconnectTimeout: any = null;
    let isMounted = true;

    const connectWs = async (forceRefresh = false) => {
      if (!isMounted) return;
      try {
        const wsUrl = await getAuthenticatedWsUrl(forceRefresh);
        if (!isMounted) return;
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
          if (!isMounted) return;
          setIsWsConnected(true);
          console.log('[HUD WS] Connected to FRIDAY backend');
        };

        ws.onmessage = (event) => {
          if (!isMounted) return;
          try {
            const data = JSON.parse(event.data);
            const now = new Date().toLocaleTimeString();
            const eventType = data.type || data.event;

            if (eventType === 'tts_start' || eventType === 'tts_started') {
              isSpeakingRef.current = true;
              clearTimeout(ttsCooldownTimerRef.current);
              setState('speaking');
              const ttsInfo = data.data?.data || data.data || {};
              const text = ttsInfo.text || '';
              if (text) {
                lastSpokenTextRef.current = text.toLowerCase().trim();
              }
              onTtsStartedRef.current?.(ttsInfo.session_id || '', text);
            } else if (eventType === 'tts_chunk_started') {
              isSpeakingRef.current = true;
              setState('speaking');
              const ttsInfo = data.data?.data || data.data || {};
              const chunk = (ttsInfo.text || '').toLowerCase().trim();
              if (chunk) {
                lastSpokenTextRef.current = lastSpokenTextRef.current
                  ? `${lastSpokenTextRef.current} ${chunk}`
                  : chunk;
              }
              onTtsChunkStartedRef.current?.(ttsInfo.session_id || '', chunk);
            } else if (
              eventType === 'tts_end' ||
              eventType === 'tts_finished' ||
              eventType === 'tts_cancelled' ||
              eventType === 'voice.barge_in'
            ) {
              clearTimeout(ttsCooldownTimerRef.current);
              isSpeakingRef.current = false;
              const ttsInfo = data.data?.data || data.data || {};
              const sid = ttsInfo.session_id || ttsInfo.previous_tts_session_id || '';
              const isInterrupted =
                eventType === 'tts_cancelled' ||
                eventType === 'voice.barge_in' ||
                (eventType === 'tts_end' && Boolean(ttsInfo.interrupted));
              if (isInterrupted) {
                if (onTtsCancelledRef.current) {
                  onTtsCancelledRef.current(sid);
                } else {
                  setState(isVoiceActiveRef.current ? 'listening' : 'idle');
                }
              } else {
                if (onTtsFinishedRef.current) {
                  onTtsFinishedRef.current(sid);
                } else {
                  setState(isVoiceActiveRef.current ? 'listening' : 'idle');
                }
              }
            } else if (eventType === 'agent_processing') {
              setState('thinking');
            } else if (eventType === 'model_switched') {
              if (data.data?.model && onModelSwitchedRef.current) {
                onModelSwitchedRef.current(data.data.model, data.data.provider || '');
              }
            } else if (eventType === 'voice_switched') {
              if (data.data?.voice_id && onVoiceSwitchedRef.current) {
                onVoiceSwitchedRef.current(data.data.voice_id);
              }
            } else if (eventType === 'tool_call') {
              setState('thinking');
              const toolName = data.data?.name || data.data?.tool || 'tool';
              const args = data.data?.arguments || {};
              setMessages((prev) => [
                ...prev,
                {
                  id: `tool-${Date.now()}`,
                  role: 'tool',
                  toolName: toolName,
                  text: `Tool: ${toolName}(${JSON.stringify(args)})`,
                  timestamp: now,
                },
              ]);
            } else if (eventType === 'tool_result') {
              const toolName = data.data?.name || data.data?.tool || 'tool';
              const resData = data.data?.result !== undefined ? data.data.result : data.data;
              setMessages((prev) => [
                ...prev,
                {
                  id: `res-${Date.now()}`,
                  role: 'tool',
                  toolName: toolName,
                  text: `Result: ${JSON.stringify(resData).slice(0, 250)}`,
                  timestamp: now,
                },
              ]);
            } else if (eventType === 'task_progress') {
              setState('thinking');
            } else if (eventType === 'task_failed') {
              const errText = data.data?.error || 'Task execution failed';
              const fType = data.data?.failure_type || 'UNKNOWN';
              setMessages((prev) => [
                ...prev,
                {
                  id: `fail-${Date.now()}`,
                  role: 'assistant',
                  text: `[Error: ${fType}] ${errText}`,
                  timestamp: now,
                },
              ]);
            } else if (eventType === 'agent_response' || eventType === 'response' || eventType === 'agent_completed') {
              const respText = data.data?.text || data.data?.response || '';
              if (respText) {
                lastSpokenTextRef.current = respText.toLowerCase().trim();
                setMessages((prev) => {
                  if (
                    prev.length > 0 &&
                    prev[prev.length - 1].role === 'assistant' &&
                    prev[prev.length - 1].text === respText
                  ) {
                    return prev;
                  }
                  return [
                    ...prev,
                    {
                      id: `resp-${Date.now()}`,
                      role: 'assistant',
                      text: respText,
                      timestamp: now,
                    },
                  ];
                });
              }
            } else if (eventType === 'wake_detected') {
              setState('listening');
              onWakeDetectedRef.current?.();
            } else if (
              eventType === 'timer_created' ||
              eventType === 'timer_cancelled' ||
              eventType === 'timer_expired' ||
              eventType === 'reminder_alert'
            ) {
              window.dispatchEvent(
                new CustomEvent('friday_timer_event', {
                  detail: { type: eventType, data: data.data || data },
                })
              );
            } else if (eventType === 'guide_target') {
              window.dispatchEvent(
                new CustomEvent('friday_guide_target', {
                  detail: data.data || data,
                })
              );
            } else if (eventType === 'screen_overlay') {
              (window as any).electronAPI?.sendOverlayCommand?.(data.data || data);
            } else if (eventType === 'clipboard_suggestion') {
              window.dispatchEvent(
                new CustomEvent('friday_clipboard_suggestion', {
                  detail: data.data || data,
                })
              );
            } else if (eventType === 'voice_mode') {
              window.dispatchEvent(
                new CustomEvent('friday_voice_mode', {
                  detail: data.data || data,
                })
              );
            }
          } catch (err) {
            console.error('[HUD WS] Error processing message:', err);
          }
        };

        ws.onclose = () => {
          if (!isMounted) return;
          setIsWsConnected(false);
          clearTimeout(reconnectTimeout);
          reconnectTimeout = setTimeout(() => connectWs(true), 3000);
        };

        ws.onerror = () => {
          if (!isMounted) return;
          setIsWsConnected(false);
        };
      } catch (e) {
        if (!isMounted) return;
        setIsWsConnected(false);
        clearTimeout(reconnectTimeout);
        reconnectTimeout = setTimeout(connectWs, 3000);
      }
    };

    connectWs();

    return () => {
      isMounted = false;
      clearTimeout(reconnectTimeout);
      clearTimeout(ttsCooldownTimerRef.current);
      if (wsRef.current) {
        wsRef.current.onclose = null;
        wsRef.current.onerror = null;
        wsRef.current.onmessage = null;
        wsRef.current.onopen = null;
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, []);

  return {
    state,
    setState,
    messages,
    setMessages,
    isWsConnected,
    isSpeakingRef,
    lastSpokenTextRef,
    ttsCooldownTimerRef,
  };
}
