import { useState, useEffect, useRef, useCallback } from 'react';
import { VoiceSessionController } from '../voice/VoiceSessionController';
import { echoDetector } from '../voice/EchoDetector';
import { VoiceState } from '../voice/types';

const getApiBase = (): string => {
  if (typeof window === 'undefined' || !window.location) return 'http://127.0.0.1:9999';
  const origin = window.location.origin;
  if (!origin || origin === 'null' || origin.startsWith('file:') || window.location.protocol === 'file:' || window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return origin;
};

interface UseVoiceRecognitionProps {
  isVoiceActive?: boolean;
  setIsVoiceActive?: React.Dispatch<React.SetStateAction<boolean>>;
  onVoiceCommand: (text: string) => void;
  isSpeakingRef: React.MutableRefObject<boolean>;
  lastSpokenTextRef: React.MutableRefObject<string>;
  ttsCooldownTimerRef: React.MutableRefObject<any>;
  onStateChange: (state: 'idle' | 'listening' | 'thinking' | 'speaking') => void;
}

export function useVoiceRecognition({
  isVoiceActive: externalIsVoiceActive,
  setIsVoiceActive: externalSetIsVoiceActive,
  onVoiceCommand,
  isSpeakingRef,
  lastSpokenTextRef,
  onStateChange,
}: UseVoiceRecognitionProps) {
  const [internalIsVoiceActive, setInternalIsVoiceActive] = useState<boolean>(() => {
    try {
      return localStorage.getItem('friday_voice_mode') === 'true';
    } catch {
      return false;
    }
  });

  const isVoiceActive = externalIsVoiceActive !== undefined ? externalIsVoiceActive : internalIsVoiceActive;
  const setIsVoiceActive = externalSetIsVoiceActive || setInternalIsVoiceActive;
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [audioLevel, setAudioLevel] = useState(0);
  const controllerRef = useRef<VoiceSessionController | null>(null);

  const onVoiceCommandRef = useRef(onVoiceCommand);
  const onStateChangeRef = useRef(onStateChange);

  // Keep callback refs updated without re-running controller lifecycle
  useEffect(() => {
    onVoiceCommandRef.current = onVoiceCommand;
    onStateChangeRef.current = onStateChange;
  });

  // Map authoritative VoiceState to visual HUD AssistantState
  const mapStateToAssistant = useCallback((state: VoiceState): 'idle' | 'listening' | 'thinking' | 'speaking' => {
    switch (state) {
      case 'SPEAKING':
        return 'speaking';
      case 'PROCESSING':
        return 'thinking';
      case 'BARGE_IN':
      case 'LISTENING':
        return 'listening';
      case 'IDLE':
      default:
        return 'idle';
    }
  }, []);

  // Initialize VoiceSessionController ONCE on mount
  useEffect(() => {
    const controller = new VoiceSessionController({
      onStateChange: (vState: VoiceState) => {
        const hudState = mapStateToAssistant(vState);
        onStateChangeRef.current?.(hudState);
      },
      onVoiceCommand: (command: string) => {
        onVoiceCommandRef.current?.(command);
      },
      onTranscriptChange: (transcript: string) => {
        setVoiceTranscript(transcript);
      },
      onAudioLevel: (level: number) => {
        setAudioLevel(level);
      },
      getApiBase,
    });

    controller.initSpeechRecognition();
    controllerRef.current = controller;

    // If persisted voice mode was active, start microphone
    if (localStorage.getItem('friday_voice_mode') === 'true') {
      controller.setVoiceActive(true).catch(() => {});
    }

    return () => {
      controller.destroy();
      controllerRef.current = null;
    };
  }, [mapStateToAssistant]);

  // Synchronize assistant speech references into echo detector continuously
  useEffect(() => {
    const text = lastSpokenTextRef.current;
    if (text) {
      echoDetector.registerSpokenText(text);
      if (isSpeakingRef.current) {
        echoDetector.setActiveTtsChunk(text);
      }
    }
  }, [lastSpokenTextRef, isSpeakingRef]);

  const onTtsStarted = useCallback((sessionId: string, text: string) => {
    controllerRef.current?.onTtsStarted(sessionId, text);
  }, []);

  const onTtsChunkStarted = useCallback((sessionId: string, chunk: string) => {
    controllerRef.current?.onTtsChunkStarted(sessionId, chunk);
  }, []);

  const onTtsFinished = useCallback((sessionId: string) => {
    controllerRef.current?.onTtsFinished(sessionId);
  }, []);

  const onTtsCancelled = useCallback((sessionId: string) => {
    controllerRef.current?.onTtsCancelled(sessionId);
  }, []);

  const onWakeDetected = useCallback(() => {
    controllerRef.current?.onWakeDetected();
  }, []);

  const setStandby = useCallback((standby: boolean) => {
    controllerRef.current?.setStandby(standby);
  }, []);

  const pttHold = useCallback(() => {
    controllerRef.current?.pttHold();
  }, []);

  const pttRelease = useCallback(() => {
    controllerRef.current?.pttRelease();
  }, []);

  const toggleMicrophone = useCallback(async () => {
    const controller = controllerRef.current;
    if (!controller) {
      alert('Speech recognition is not supported in this browser. Please use Chrome or Edge.');
      return;
    }

    if (isVoiceActive) {
      setIsVoiceActive(false);
      try {
        localStorage.setItem('friday_voice_mode', 'false');
      } catch {}
      await controller.setVoiceActive(false);
      setVoiceTranscript('');
    } else {
      setIsVoiceActive(true);
      try {
        localStorage.setItem('friday_voice_mode', 'true');
      } catch {}
      await controller.setVoiceActive(true);
      setVoiceTranscript('');
    }
  }, [isVoiceActive, setIsVoiceActive]);

  return {
    isVoiceActive,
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
    setStandby,
  };
}
