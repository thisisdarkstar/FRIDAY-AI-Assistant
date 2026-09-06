import { VoiceSession, VoiceState } from './types';
import { echoDetector } from './EchoDetector';

export interface VoiceSessionControllerOptions {
  onStateChange: (state: VoiceState) => void;
  onVoiceCommand: (text: string) => void;
  onTranscriptChange: (transcript: string) => void;
  getApiBase: () => string;
}

export class VoiceSessionController {
  private session: VoiceSession = {
    state: 'IDLE',
    listening: false,
    ttsPlaying: false,
    userSpeechDetected: false,
    bargeInCount: 0,
  };

  private recognizer: any = null;
  private isRecognizing: boolean = false;
  private options: VoiceSessionControllerOptions;
  private isMounted: boolean = true;

  constructor(options: VoiceSessionControllerOptions) {
    this.options = options;
  }

  public updateCallbacks(newOptions: Partial<VoiceSessionControllerOptions>): void {
    this.options = { ...this.options, ...newOptions };
  }

  public getSession(): VoiceSession {
    return { ...this.session };
  }

  public initSpeechRecognition(): boolean {
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      console.warn('[VoiceSessionController] SpeechRecognition API not available in this browser.');
      return false;
    }

    const recognizer = new SpeechRecognition();
    recognizer.continuous = true;
    recognizer.interimResults = true;
    recognizer.maxAlternatives = 1;
    recognizer.lang = navigator.language || 'en-US';

    recognizer.onstart = () => {
      this.isRecognizing = true;
      console.log('[VoiceSessionController] SpeechRecognition started successfully.');
    };

    recognizer.onaudiostart = () => {
      console.log('[VoiceSessionController] Microphone audio stream active.');
    };

    recognizer.onspeechstart = () => {
      console.log('[VoiceSessionController] Speech detected by microphone.');
      if (this.session.ttsPlaying) {
        this.triggerBargeIn('speech_start_event');
      }
    };

    recognizer.onresult = (event: any) => {
      let interim = '';
      let final = '';

      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          final += event.results[i][0].transcript;
        } else {
          interim += event.results[i][0].transcript;
        }
      }

      const activeText = this.cleanIndianEnglish((final || interim).trim());
      if (activeText) {
        this.handleIncomingSpeech(activeText, Boolean(final.trim()));
      }
    };

    recognizer.onerror = (err: any) => {
      const errCode = err?.error || err;
      console.warn('[VoiceSessionController] STT notice:', errCode);
      if (errCode === 'not-allowed') {
        alert('Microphone permission denied. Please allow microphone access in your browser address bar.');
        this.setVoiceActive(false);
      } else if (errCode === 'no-speech') {
        // Normal silence timeout, safely handled by onend auto-restart
      }
    };

    recognizer.onend = () => {
      this.isRecognizing = false;
      console.log('[VoiceSessionController] SpeechRecognition ended.');
      // Continuous hot mic: if voice mode is on, auto-restart immediately
      if (this.session.listening && this.isMounted) {
        setTimeout(() => {
          if (this.session.listening && this.isMounted && !this.isRecognizing && this.recognizer) {
            try {
              this.recognizer.start();
            } catch (e) {
              console.debug('[VoiceSessionController] Restart notice:', e);
            }
          }
        }, 80);
      }
    };

    this.recognizer = recognizer;
    return true;
  }

  public async setVoiceActive(active: boolean): Promise<void> {
    this.session.listening = active;
    if (active) {
      // Explicitly check/request microphone access to ensure permission dialog triggers
      try {
        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          stream.getTracks().forEach((track) => track.stop());
        }
      } catch (micErr) {
        console.warn('[VoiceSessionController] getUserMedia error:', micErr);
        alert('Could not access microphone. Please allow microphone permissions in your browser.');
        this.session.listening = false;
        this.updateState('IDLE');
        return;
      }

      if (!this.recognizer) {
        this.initSpeechRecognition();
      }
      if (this.recognizer && !this.isRecognizing) {
        try {
          this.recognizer.start();
        } catch (e) {
          console.warn('[VoiceSessionController] start error:', e);
        }
      }
      this.updateState(this.session.ttsPlaying ? 'SPEAKING' : 'LISTENING');
    } else {
      if (this.recognizer && this.isRecognizing) {
        try {
          this.recognizer.stop();
        } catch (_) {}
      }
      this.isRecognizing = false;
      this.options.onTranscriptChange('');
      this.updateState(this.session.ttsPlaying ? 'SPEAKING' : 'IDLE');
    }
  }

  /**
   * Continuous STT Handler:
   * Handles user speech concurrently while TTS or agent tasks are running.
   */
  private handleIncomingSpeech(text: string, isFinal: boolean): void {
    const cleanLower = text.toLowerCase().trim();

    // 1. Fast Stop Phrase Handling
    const stopWords = ['stop', 'shut up', 'be quiet', 'cancel', 'halt', 'quiet', 'silence', 'pause'];
    const isStopWord = stopWords.some(
      (s) => cleanLower === s || cleanLower.endsWith(` ${s}`) || cleanLower.startsWith(`${s} `)
    );

    if (isStopWord) {
      console.log('[VoiceSessionController] Fast stop phrase recognized:', cleanLower);
      this.triggerBargeIn('stop_phrase');
      this.options.onTranscriptChange('');
      return;
    }

    // 2. Dual-Layer Echo Gate
    const echoEval = echoDetector.evaluate(text, this.session.ttsPlaying);
    if (echoEval.isEcho) {
      // Discard speaker echo silently
      return;
    }

    // 3. Audio-level Barge-In: User is speaking genuine words over active TTS
    if (this.session.ttsPlaying) {
      console.log('[VoiceSessionController] User barged in over TTS:', text);
      this.triggerBargeIn('speech_onset');
    }

    // 4. Update Transcript Visualizer
    this.options.onTranscriptChange(text);

    // 5. Final Dispatch
    if (isFinal && text.trim().length > 0) {
      this.options.onTranscriptChange('');
      let command = text.trim();

      // Strip optional wake word if spoken ("Friday open chrome" -> "open chrome")
      const lower = command.toLowerCase();
      if (lower.startsWith('hey friday')) command = command.substring(10).replace(/^[,\s]+/, '').trim();
      else if (lower.startsWith('hi friday')) command = command.substring(9).replace(/^[,\s]+/, '').trim();
      else if (lower.startsWith('friday')) command = command.substring(6).replace(/^[,\s]+/, '').trim();

      console.log('[VoiceSessionController] Dispatching voice command:', command || text);
      this.options.onVoiceCommand(command || text);
    }
  }

  public triggerBargeIn(reason: string = 'user_speech'): void {
    this.session.bargeInCount++;
    this.session.ttsPlaying = false;
    echoDetector.setActiveTtsChunk('');

    // Instant HTTP abort signal to silence backend speaker audio (<100ms)
    fetch(`${this.options.getApiBase()}/api/tts/stop`, { method: 'POST' }).catch(() => {});

    this.updateState('BARGE_IN');
    // Rapid transition back to LISTENING
    setTimeout(() => {
      if (this.session.listening) {
        this.updateState('LISTENING');
      } else {
        this.updateState('IDLE');
      }
    }, 80);
  }

  // --- WebSocket Event Handlers ---

  public onTtsStarted(sessionId: string, text: string): void {
    this.session.ttsPlaying = true;
    this.session.currentTtsSessionId = sessionId;
    this.session.lastAssistantText = text;
    echoDetector.registerSpokenText(text);
    echoDetector.setActiveTtsChunk(text);
    this.updateState('SPEAKING');
  }

  public onTtsChunkStarted(sessionId: string, chunkText: string): void {
    this.session.ttsPlaying = true;
    this.session.currentTtsSessionId = sessionId;
    echoDetector.setActiveTtsChunk(chunkText);
    echoDetector.registerSpokenText(chunkText);
  }

  public onTtsFinished(sessionId: string): void {
    if (this.session.currentTtsSessionId === sessionId || !sessionId) {
      this.session.ttsPlaying = false;
      this.session.currentTtsSessionId = undefined;
      echoDetector.notifyTtsFinished();
      this.updateState(this.session.listening ? 'LISTENING' : 'IDLE');
    }
  }

  public onTtsCancelled(sessionId: string): void {
    this.session.ttsPlaying = false;
    this.session.currentTtsSessionId = undefined;
    echoDetector.notifyTtsFinished();
    this.updateState(this.session.listening ? 'LISTENING' : 'IDLE');
  }

  public onAgentProcessing(): void {
    this.updateState('PROCESSING');
  }

  public onAgentCompleted(response: string): void {
    echoDetector.registerSpokenText(response);
    if (!this.session.ttsPlaying) {
      this.updateState(this.session.listening ? 'LISTENING' : 'IDLE');
    }
  }

  private updateState(newState: VoiceState): void {
    this.session.state = newState;
    this.options.onStateChange(newState);
  }

  private cleanIndianEnglish(s: string): string {
    let clean = s || '';
    clean = clean.replace(/\b(u\s*tube|you\s*tube|ytube)\b/gi, 'YouTube');
    clean = clean.replace(/\b(whats\s*app|whatsaap|whatapp)\b/gi, 'WhatsApp');
    clean = clean.replace(/\b(v\s*s\s*code|visual\s*studio\s*code)\b/gi, 'VS Code');
    clean = clean.replace(/\b(fraiday|fridey|frieday|priday)\b/gi, 'Friday');
    clean = clean.replace(/\b(google\s*crome|crome)\b/gi, 'Google Chrome');
    return clean;
  }

  public destroy(): void {
    this.isMounted = false;
    try {
      this.recognizer?.stop();
    } catch (_) {}
  }
}
