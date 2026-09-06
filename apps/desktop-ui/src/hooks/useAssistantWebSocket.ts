import { useState, useEffect, useRef } from 'react';
import { AssistantState } from '../components/OrbVisualizer';
import { ChatMessage } from '../components/ChatDrawer';

const getWsUrl = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const host =
    window.location.port === '5173' || window.location.port === '5174'
      ? '127.0.0.1:9999'
      : window.location.host || '127.0.0.1:9999';
  return `${protocol}//${host}/ws`;
};

interface UseAssistantWebSocketProps {
  isVoiceActive?: boolean;
  onModelSwitched?: (model: string, provider: string) => void;
  onVoiceSwitched?: (voiceId: string) => void;
}

export function useAssistantWebSocket({
  isVoiceActive = false,
  onModelSwitched,
  onVoiceSwitched,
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

  useEffect(() => {
    onModelSwitchedRef.current = onModelSwitched;
    onVoiceSwitchedRef.current = onVoiceSwitched;
    isVoiceActiveRef.current = isVoiceActive;
  }, [onModelSwitched, onVoiceSwitched, isVoiceActive]);

  useEffect(() => {
    let reconnectTimeout: any = null;
    let isMounted = true;

    const connectWs = () => {
      if (!isMounted) return;
      try {
        const wsUrl = getWsUrl();
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
          if (!isMounted) return;
          setIsWsConnected(true);
          console.log('[HUD WS] Connected to FRIDAY backend at', wsUrl);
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
              const text = data.data?.text || '';
              if (text) {
                lastSpokenTextRef.current = text.toLowerCase().trim();
              }
            } else if (eventType === 'tts_chunk_started') {
              isSpeakingRef.current = true;
              setState('speaking');
              const chunk = (data.data?.text || '').toLowerCase().trim();
              if (chunk) {
                lastSpokenTextRef.current = lastSpokenTextRef.current
                  ? `${lastSpokenTextRef.current} ${chunk}`
                  : chunk;
              }
            } else if (
              eventType === 'tts_end' ||
              eventType === 'tts_finished' ||
              eventType === 'tts_cancelled' ||
              eventType === 'voice.barge_in'
            ) {
              clearTimeout(ttsCooldownTimerRef.current);
              isSpeakingRef.current = false;
              setState(isVoiceActiveRef.current ? 'listening' : 'idle');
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
            } else if (eventType === 'tool_result') {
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
            }
          } catch (err) {
            console.error('[HUD WS] Error processing message:', err);
          }
        };

        ws.onclose = () => {
          if (!isMounted) return;
          setIsWsConnected(false);
          clearTimeout(reconnectTimeout);
          reconnectTimeout = setTimeout(connectWs, 3000);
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
