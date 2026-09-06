export type VoiceState = 'IDLE' | 'LISTENING' | 'PROCESSING' | 'SPEAKING' | 'BARGE_IN';

export interface VoiceSession {
  state: VoiceState;
  listening: boolean;
  ttsPlaying: boolean;
  currentTtsSessionId?: string;
  currentTranscript?: string;
  lastAssistantText?: string;
  userSpeechDetected: boolean;
  bargeInCount: number;
}

export interface EchoEvaluation {
  isEcho: boolean;
  reason: string;
  confidence: number;
}
