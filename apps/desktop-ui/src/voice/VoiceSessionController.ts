import { VoiceSession, VoiceState } from './types';
import { echoDetector } from './EchoDetector';
import { stopSpeechAndTask, loadSessionToken } from '../api';
import { createPcmAudioPipeline, pcmToWav, AudioPipelineHandle } from './PcmAudioWorklet';

export interface VoiceSessionControllerOptions {
  onStateChange: (state: VoiceState) => void;
  onVoiceCommand: (text: string) => void;
  onTranscriptChange: (transcript: string) => void;
  onAudioLevel?: (level: number) => void;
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
  private silenceTimer: any = null;
  private sleepTimer: any = null;
  private isAwake: boolean = false;
  private lastDispatchedText: string = '';
  private lastDispatchedTime: number = 0;
  private lastWakeTime: number = 0;
  private wakeTtlMs: number = 12000; // 12 seconds conversational dialogue window

  // Ultra-Fast AudioWorklet 16kHz PCM streaming pipeline
  private pcmPipeline: AudioPipelineHandle | null = null;
  private pcmAudioChunks: Uint8Array[] = [];
  private isLocalRecording: boolean = false;
  private isSpeakingLocally: boolean = false;
  private isPttHeld: boolean = false;
  private lastSpeechTime: number = 0;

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
      console.info('[VoiceSessionController] SpeechRecognition API not available; initializing Local Whisper fallback.');
      this.startLocalWhisper();
      return true;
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
      } else if (errCode === 'network' || errCode === 'audio-capture' || errCode === 'service-not-allowed') {
        console.info('[VoiceSessionController] WebSpeech network error; switching to Local Whisper audio recorder...');
        this.startLocalWhisper();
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

  public getIsAwake(): boolean {
    return this.isAwake;
  }

  public setAwake(awake: boolean): void {
    if (this.sleepTimer) {
      clearTimeout(this.sleepTimer);
      this.sleepTimer = null;
    }

    this.isAwake = awake;
    if (awake) {
      this.lastWakeTime = Date.now();
      // Start 12s countdown to sleep
      this.sleepTimer = setTimeout(() => {
        if (this.session.state !== 'SPEAKING' && this.session.state !== 'PROCESSING') {
          console.log('[VoiceSessionController] Conversational window expired (~12s). Returning to sleep.');
          this.setAwake(false);
        }
      }, this.wakeTtlMs);

      if (!this.session.ttsPlaying && this.session.state !== 'PROCESSING') {
        this.updateState('LISTENING');
      }
    } else {
      console.log('[VoiceSessionController] FRIDAY is now in STANDBY (sleeping). Awaiting wake word.');
      if (!this.session.ttsPlaying && this.session.state !== 'PROCESSING') {
        this.updateState('IDLE');
      }
    }
  }

  public renewWakeWindow(): void {
    if (this.isAwake) {
      this.lastWakeTime = Date.now();
      if (this.sleepTimer) {
        clearTimeout(this.sleepTimer);
      }
      this.sleepTimer = setTimeout(() => {
        if (this.session.state !== 'SPEAKING' && this.session.state !== 'PROCESSING') {
          console.log('[VoiceSessionController] Conversational window expired (~12s). Returning to sleep.');
          this.setAwake(false);
        }
      }, this.wakeTtlMs);
    }
  }

  public async setVoiceActive(active: boolean): Promise<void> {
    this.session.listening = active;
    if (active) {
      // Explicitly check/request microphone access to ensure permission dialog triggers
      try {
        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
          const stream = await navigator.mediaDevices.getUserMedia({
            audio: {
              echoCancellation: true,
              noiseSuppression: true,
              autoGainControl: true,
            },
          });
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
      // User explicitly enabled microphone -> immediately active listening!
      this.setAwake(true);
      this.updateState('LISTENING');
    } else {
      this.setAwake(false);
      this.stopLocalWhisper();
      if (this.silenceTimer) {
        clearTimeout(this.silenceTimer);
        this.silenceTimer = null;
      }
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
   * Fast command dispatcher with de-duplication guard.
   * Strips optional wake words and prevents duplicate execution across interim silence vs isFinal.
   */
  private dispatchVoiceCommand(rawText: string, matchedPrefix: string | null = null): void {
    const text = (rawText || '').trim();
    if (!text) return;

    const now = Date.now();
    const textLower = text.toLowerCase().trim();
    const lastLower = (this.lastDispatchedText || '').toLowerCase().trim();

    // Guard against duplicate execution across interim debounce, isFinal, or rapid repeated voice dispatches
    if (
      this.lastDispatchedText &&
      now - this.lastDispatchedTime < 3500 &&
      (textLower === lastLower ||
        textLower.startsWith(lastLower) ||
        lastLower.startsWith(textLower) ||
        (textLower.includes(lastLower) && lastLower.length > 5) ||
        (lastLower.includes(textLower) && textLower.length > 5))
    ) {
      console.log('[VoiceSessionController] Duplicate speech event ignored:', text);
      return;
    }

    this.lastDispatchedText = text;
    this.lastDispatchedTime = now;

    if (this.silenceTimer) {
      clearTimeout(this.silenceTimer);
      this.silenceTimer = null;
    }

    this.options.onTranscriptChange('');

    // Ensure state is awake and active dialogue window is renewed
    this.setAwake(true);

    if (matchedPrefix) {
      const lower = text.toLowerCase();
      const prefixIdx = lower.indexOf(matchedPrefix);
      let command = '';
      if (prefixIdx !== -1) {
        command = text.substring(prefixIdx + matchedPrefix.length).replace(/^[,\s.!?-]+/, '').trim();
      }
      if (!command) {
        // User spoke ONLY the wake word ("Hey Friday" / "Friday")
        // Dispatch wake greeting so backend responds "Yes, Boss?" and stays awake in active listening
        console.log('[VoiceSessionController] Wake word alone detected. Dispatching wake greeting.');
        this.options.onVoiceCommand('Hey Friday');
      } else {
        // User spoke "Hey Friday, <command>"
        console.log('[VoiceSessionController] Wake word + command detected. Dispatching command:', command);
        this.options.onVoiceCommand(command);
      }
    } else {
      // Natural conversational follow-up (already awake)
      console.log('[VoiceSessionController] Follow-up voice turn dispatched:', text);
      this.options.onVoiceCommand(text);
    }

    // Briefly abort SpeechRecognition to flush interim buffers for next turn
    try {
      this.recognizer?.abort();
    } catch (_) {}
  }

  /**
   * Continuous STT Handler:
   * Handles user speech concurrently while TTS or agent tasks are running.
   */
  private handleIncomingSpeech(text: string, isFinal: boolean, fromPtt: boolean = false): void {
    const cleanLower = text.toLowerCase().trim();

    // 0. Dual-Layer Echo Gate (runs before hard-stop so echoed TTS sentences like
    // "...Say yes to confirm or no to cancel." never self-trigger hard-stop)
    if (cleanLower.split(/\s+/).length > 2) {
      const earlyEcho = echoDetector.evaluate(text, this.session.ttsPlaying);
      if (earlyEcho.isEcho) {
        return;
      }
    }

    // 1. Fast Stop Phrase Handling (Immediate Hard Stop / Queue & Task Purge)
    const hardStopWords = [
      'stop',
      'shut up',
      'be quiet',
      'cancel',
      'halt',
      'quiet',
      'silence',
      'never mind',
      'nevermind',
      'forget it',
      "that's enough",
      'thats enough',
      'that is enough',
      'enough',
      "okay that's enough",
      "ok that's enough",
      'okay stop',
      'ok stop',
      'stop talking',
      'please stop',
      "alright that's enough",
      'that will do',
      "that'll do",
      'hush',
      'shh',
      'shut down',
      'cut it out',
      'stop it',
    ];
    const hasActionObject =
      /\b(timer|timers|alarm|alarms|reminder|reminders|recording|music|media|video|song|playback|download|pc|computer|laptop|system)\b/i.test(
        cleanLower
      );
    const isHardStop =
      (!hasActionObject &&
        hardStopWords.some(
          (s) =>
            cleanLower === s ||
            cleanLower.endsWith(` ${s}`) ||
            cleanLower.startsWith(`${s} `) ||
            cleanLower.includes(` ${s} `)
        )) ||
      /\b(that'?s enough|that is enough|stop talking|be quiet|shut up)\b/i.test(cleanLower);

    if (isHardStop) {
      console.log('[VoiceSessionController] Fast hard stop recognized:', cleanLower);
      if (this.silenceTimer) {
        clearTimeout(this.silenceTimer);
        this.silenceTimer = null;
      }
      this.triggerBargeIn('stop_phrase');
      this.options.onTranscriptChange('');
      return;
    }

    // 1.5 Pause Words Handling (Silence audio instantly, but allow command to reach backend for bookmarking)
    const pauseWords = ['pause', 'hold on', 'wait a second', 'wait a minute', 'hold up'];
    const isPauseWord = pauseWords.some(
      (p) => cleanLower === p || cleanLower.startsWith(`${p} `) || cleanLower.endsWith(` ${p}`)
    );
    if (isPauseWord && this.session.ttsPlaying) {
      console.log('[VoiceSessionController] Pause phrase over active speech. Silencing speakers.');
      this.triggerBargeIn('pause_phrase');
    }

    // 2. Explicit Sleep Phrase Handling
    const sleepPhrases = ['go to sleep', 'sleep friday', 'goodbye friday', 'bye friday', 'standby friday', 'friday sleep'];
    const isSleepPhrase = sleepPhrases.some((p) => cleanLower === p || cleanLower.includes(p));
    if (isSleepPhrase && this.isAwake) {
      console.log('[VoiceSessionController] Explicit sleep phrase recognized. Going to sleep.');
      this.setAwake(false);
      this.options.onTranscriptChange('');
      return;
    }

    // 3. Dual-Layer Echo Gate
    const echoEval = echoDetector.evaluate(text, this.session.ttsPlaying);
    if (echoEval.isEcho) {
      // Discard speaker echo silently
      return;
    }

    // 5. Wake Word Matching
    const wakePrefixes = ['hey friday', 'hi friday', 'ok friday', 'okay friday', 'friday', 'yo friday', 'hello friday'];
    let matchedPrefix: string | null = null;
    const normalized = cleanLower.replace(/[,\.:!?-]+/g, ' ').replace(/\s+/g, ' ').trim();

    for (const prefix of wakePrefixes) {
      if (normalized === prefix || normalized.startsWith(prefix + ' ')) {
        matchedPrefix = prefix;
        break;
      }
    }

    if (!matchedPrefix) {
      for (const prefix of wakePrefixes) {
        const idx = normalized.indexOf(prefix);
        if (idx !== -1 && (idx === 0 || normalized[idx - 1] === ' ')) {
          matchedPrefix = prefix;
          break;
        }
      }
    }

    // 6. Strict Gate Check: Wake Word vs Active Dialogue Window
    const now = Date.now();
    const isWithinActiveWindow = this.isAwake && (now - this.lastWakeTime < this.wakeTtlMs);

    // Audio-level Barge-In: If TTS is active, barge-in is ONLY permitted if:
    // a) An explicit wake word was detected ("Hey Friday"), OR
    // b) User is in an active conversational window.
    // Random headphone bleed or background noise without a wake word must NEVER interrupt TTS!
    if (this.session.ttsPlaying) {
      if (!matchedPrefix && !isWithinActiveWindow) {
        console.log('[VoiceSessionController] Mic bleed/noise while TTS playing suppressed (no wake word, not awake):', text);
        return;
      }
      console.log('[VoiceSessionController] Authorized user barged in over TTS:', text);
      this.triggerBargeIn('speech_onset');
      this.setAwake(true);
    }

    if (matchedPrefix) {
      // WAKE WORD DETECTED: Awaken FRIDAY and show live transcript
      this.setAwake(true);
      this.options.onTranscriptChange(text);
    } else if (isWithinActiveWindow || fromPtt) {
      // ALREADY AWAKE or explicit Push-to-Talk: process natural follow-up speech
      this.setAwake(true);
      this.renewWakeWindow();
      this.options.onTranscriptChange(text);
    } else {
      // STANDBY & NO WAKE WORD: strictly ignore utterance!
      if (this.isAwake) {
        this.setAwake(false);
      }
      this.updateState(this.session.ttsPlaying ? 'SPEAKING' : 'IDLE');
      if (text.length > 2) {
        this.options.onTranscriptChange('Say "Hey Friday" to wake...');
        if (this.silenceTimer) {
          clearTimeout(this.silenceTimer);
        }
        this.silenceTimer = setTimeout(() => {
          this.options.onTranscriptChange('');
        }, 1800);
      }
      return;
    }

    // 7. Final or Fast Silence-Debounced Dispatch
    if (isFinal && text.trim().length > 0) {
      this.dispatchVoiceCommand(text, matchedPrefix);
    } else if (text.trim().length > 0) {
      if (this.silenceTimer) {
        clearTimeout(this.silenceTimer);
        this.silenceTimer = null;
      }

      const isOnlyWakeWord = Boolean(
        matchedPrefix &&
          (normalized === matchedPrefix ||
            normalized.replace(matchedPrefix, '').trim().length === 0)
      );

      // If user said only wake word, give them a longer window (1400ms) to speak their command.
      // If it contains an actual command, a natural 650ms conversational pause finalizes immediately!
      const debounceDelay = isOnlyWakeWord ? 1400 : 650;

      this.silenceTimer = setTimeout(() => {
        if (this.session.listening && this.isMounted && text.trim().length > 0) {
          console.log('[VoiceSessionController] Silence pause detected; fast finalizing speech.');
          this.dispatchVoiceCommand(text, matchedPrefix);
        }
      }, debounceDelay);
    }
  }

  public triggerBargeIn(reason: string = 'user_speech'): void {
    this.session.bargeInCount++;
    this.session.ttsPlaying = false;
    echoDetector.setActiveTtsChunk('');

    // Instant HTTP abort signal to silence backend speaker audio (<100ms)
    // Only cancel background computer-use tasks if the user explicitly said a stop phrase
    stopSpeechAndTask(reason === 'stop_phrase');

    // Barge-in means user is engaged in active dialogue
    this.setAwake(true);

    this.updateState('BARGE_IN');
    // Rapid transition back to LISTENING
    setTimeout(() => {
      if (this.session.listening && this.isAwake) {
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
    // Pause sleep countdown while assistant is actively speaking
    if (this.sleepTimer) {
      clearTimeout(this.sleepTimer);
      this.sleepTimer = null;
    }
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

      if (this.isAwake) {
        // Assistant finished speaking -> start fresh 12s conversational window for follow-up!
        this.renewWakeWindow();
        this.updateState('LISTENING');
      } else {
        this.updateState('IDLE');
      }
    }
  }

  public onTtsCancelled(sessionId: string): void {
    this.session.ttsPlaying = false;
    this.session.currentTtsSessionId = undefined;
    echoDetector.notifyTtsFinished();

    if (this.isAwake) {
      this.renewWakeWindow();
      this.updateState('LISTENING');
    } else {
      this.updateState('IDLE');
    }
  }

  public onWakeDetected(): void {
    this.setAwake(true);
  }

  public onAgentProcessing(): void {
    // Clear countdown while agent is reasoning/executing tools
    if (this.sleepTimer) {
      clearTimeout(this.sleepTimer);
      this.sleepTimer = null;
    }
    this.updateState('PROCESSING');
  }

  public onAgentCompleted(response: string): void {
    echoDetector.registerSpokenText(response);
    if (!this.session.ttsPlaying) {
      if (this.isAwake) {
        this.renewWakeWindow();
        this.updateState('LISTENING');
      } else {
        this.updateState('IDLE');
      }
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

  public async startLocalWhisper(): Promise<void> {
    if (this.isLocalRecording) return;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });

      this.isLocalRecording = true;
      const RMS_THRESHOLD = 0.032; // Continuous voice activity threshold (filters ambient hum/clicks)
      const SILENCE_MS = 650;      // Balanced pause window: preserves multi-clause commands while cutting lag
      const PRE_ROLL_MAX = 3;      // Keep ~350ms lookback so initial syllables ("Fri-day") are never clipped
      let speechFrames = 0;
      let preRollChunks: Uint8Array[] = [];

      this.pcmPipeline = await createPcmAudioPipeline(stream, (pcm16Chunk, level) => {
        if (!this.session.listening || !this.isMounted) return;
        this.options.onAudioLevel?.(level);

        const now = Date.now();

        // 1. Push-To-Talk Mode: capture every chunk unconditionally while hotkey is held
        if (this.isPttHeld) {
          this.pcmAudioChunks.push(pcm16Chunk);
          return;
        }

        // 2. Continuous Hands-Free Mode: Real-time RMS speech detection with pre-roll
        if (level > RMS_THRESHOLD) {
          speechFrames += 1;
          this.lastSpeechTime = now;
          if (!this.isSpeakingLocally && speechFrames >= 2) {
            this.isSpeakingLocally = true;
            this.pcmAudioChunks = [...preRollChunks];
            preRollChunks = [];
            this.options.onTranscriptChange('Listening...');
            this.updateState('LISTENING');
          }
          if (this.isSpeakingLocally) {
            this.pcmAudioChunks.push(pcm16Chunk);
          } else {
            preRollChunks.push(pcm16Chunk);
            if (preRollChunks.length > PRE_ROLL_MAX) preRollChunks.shift();
          }
        } else {
          speechFrames = 0;
          if (this.isSpeakingLocally) {
            this.pcmAudioChunks.push(pcm16Chunk);
            if (now - this.lastSpeechTime > SILENCE_MS) {
              this.isSpeakingLocally = false;
              preRollChunks = [];
              this.sendPcmChunksToBackend();
            }
          } else {
            preRollChunks.push(pcm16Chunk);
            if (preRollChunks.length > PRE_ROLL_MAX) preRollChunks.shift();
          }
        }
      });

      console.log('[VoiceSessionController] Ultra-Fast 16kHz PCM AudioWorklet online.');
    } catch (err) {
      console.warn('[VoiceSessionController] Could not start PCM Audio Pipeline:', err);
      this.isLocalRecording = false;
    }
  }

  /**
   * Fast in-memory WAV packaging (<0.1ms) and direct transcription dispatch.
   * Completely avoids MediaRecorder, WebM decoding, and backend ffmpeg subprocesses!
   */
  private async sendPcmChunksToBackend(fromPtt: boolean = false): Promise<void> {
    if (this.pcmAudioChunks.length === 0) return;
    const chunks = [...this.pcmAudioChunks];
    this.pcmAudioChunks = [];

    // Filter out accidental clicks/taps (< 0.35s = ~11,200 bytes of 16kHz 16-bit mono)
    let totalBytes = 0;
    for (let i = 0; i < chunks.length; i++) totalBytes += chunks[i].byteLength;
    if (totalBytes < 10000) {
      this.updateState(this.session.ttsPlaying ? 'SPEAKING' : 'IDLE');
      return;
    }

    const wavBlob = pcmToWav(chunks, 16000, 1);
    this.options.onTranscriptChange('Transcribing voice...');
    this.updateState('PROCESSING');

    try {
      let token = await loadSessionToken();
      const apiBase = this.options.getApiBase();
      const headers: Record<string, string> = { 'Content-Type': 'audio/wav' };
      if (token) headers['X-Friday-Token'] = token;

      const url = token
        ? `${apiBase}/api/voice/transcribe?token=${encodeURIComponent(token)}`
        : `${apiBase}/api/voice/transcribe`;

      let res = await fetch(url, {
        method: 'POST',
        headers,
        body: wavBlob,
      });

      if (res.status === 401 || res.status === 403) {
        token = await loadSessionToken(true);
        if (token) headers['X-Friday-Token'] = token;
        const retryUrl = token
          ? `${apiBase}/api/voice/transcribe?token=${encodeURIComponent(token)}`
          : `${apiBase}/api/voice/transcribe`;
        res = await fetch(retryUrl, { method: 'POST', headers, body: wavBlob });
      }

      if (res.ok) {
        const data = await res.json();
        const transcript = (data.text || data.transcript || '').trim();
        if (transcript && transcript !== '[speech engine unavailable]') {
          const cleaned = this.cleanIndianEnglish(transcript);
          this.options.onTranscriptChange(cleaned);
          this.handleIncomingSpeech(cleaned, true, fromPtt);
        } else {
          this.options.onTranscriptChange('');
          this.updateState('IDLE');
        }
      } else {
        console.warn('[LocalWhisper] Transcribe HTTP error:', res.status);
        this.options.onTranscriptChange('');
        this.updateState('IDLE');
      }
    } catch (err) {
      console.warn('[LocalWhisper] Transcribe error:', err);
      this.options.onTranscriptChange('');
      this.updateState('IDLE');
    }
  }

  /**
   * Push-To-Talk Press: Starts accumulating audio immediately with zero latency.
   */
  public pttHold(): void {
    if (!this.session.listening) {
      this.setVoiceActive(true);
    }
    this.isPttHeld = true;
    this.pcmAudioChunks = [];
    this.options.onTranscriptChange('Listening (PTT held)...');
    this.updateState('LISTENING');
  }

  /**
   * Push-To-Talk Release: Instantly cuts speech buffer and dispatches to STT (0ms silence wait).
   */
  public pttRelease(): void {
    if (!this.isPttHeld) return;
    this.isPttHeld = false;
    this.sendPcmChunksToBackend(true);
  }

  public stopLocalWhisper(): void {
    if (this.pcmPipeline) {
      try {
        this.pcmPipeline.stop();
      } catch (_) {}
      this.pcmPipeline = null;
    }
    this.isLocalRecording = false;
    this.isSpeakingLocally = false;
    this.isPttHeld = false;
    this.pcmAudioChunks = [];
  }

  public destroy(): void {
    this.isMounted = false;
    this.stopLocalWhisper();
    if (this.sleepTimer) {
      clearTimeout(this.sleepTimer);
      this.sleepTimer = null;
    }
    if (this.silenceTimer) {
      clearTimeout(this.silenceTimer);
      this.silenceTimer = null;
    }
    try {
      this.recognizer?.stop();
    } catch (_) {}
  }
}
