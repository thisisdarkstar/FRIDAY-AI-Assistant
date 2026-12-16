import { VoiceSession, VoiceState } from './types';
import { echoDetector } from './EchoDetector';
import { apiPost, stopSpeechAndTask, loadSessionToken } from '../api';
import { createPcmAudioPipeline, AudioPipelineHandle } from './PcmAudioWorklet';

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
  // 0 = keep listening continuously after wake word until explicit standby
  private wakeTtlMs: number = 0;

  // Ultra-Fast AudioWorklet 16kHz PCM streaming pipeline
  private pcmPipeline: AudioPipelineHandle | null = null;
  private pcmAudioChunks: Uint8Array[] = [];
  private isLocalRecording: boolean = false;
  private isSpeakingLocally: boolean = false;
  private isPttHeld: boolean = false;
  private lastSpeechTime: number = 0;
  private speechStartTime: number = 0;
  private activeSpeechFrames: number = 0;
  private isTranscribing: boolean = false;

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
    const isElectron =
      typeof window !== 'undefined' &&
      (Boolean((window as any).electronAPI) || navigator.userAgent.includes('Electron'));
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    // Electron Chromium lacks Google WebSpeech API keys; start local Whisper directly without network error delay.
    if (isElectron || !SpeechRecognition) {
      console.info('[VoiceSessionController] Initializing Local Whisper 16kHz PCM pipeline.');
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
      if (this.wakeTtlMs > 0) {
        this.sleepTimer = setTimeout(() => {
          if (this.session.state !== 'SPEAKING' && this.session.state !== 'PROCESSING') {
            console.log('[VoiceSessionController] Conversational window expired. Returning to standby.');
            this.setAwake(false);
          }
        }, this.wakeTtlMs);
      }

      if (!this.session.ttsPlaying && this.session.state !== 'PROCESSING') {
        this.updateState('LISTENING');
      }
    } else {
      console.log('[VoiceSessionController] FRIDAY is now in STANDBY. Awaiting wake word.');
      if (!this.session.ttsPlaying && this.session.state !== 'PROCESSING') {
        this.updateState('IDLE');
      }
    }
  }

  public setStandby(standby: boolean): void {
    this.setAwake(!standby);
  }

  public renewWakeWindow(): void {
    if (this.isAwake) {
      this.lastWakeTime = Date.now();
      if (this.sleepTimer) {
        clearTimeout(this.sleepTimer);
        this.sleepTimer = null;
      }
      if (this.wakeTtlMs > 0) {
        this.sleepTimer = setTimeout(() => {
          if (this.session.state !== 'SPEAKING' && this.session.state !== 'PROCESSING') {
            console.log('[VoiceSessionController] Conversational window expired. Returning to standby.');
            this.setAwake(false);
          }
        }, this.wakeTtlMs);
      }
    }
  }

  private restoreIdleOrListeningState(): void {
    if (this.session.ttsPlaying) {
      this.updateState('SPEAKING');
    } else if (this.session.listening && this.isAwake) {
      this.updateState('LISTENING');
    } else {
      this.updateState('IDLE');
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
      } else if (!this.isLocalRecording) {
        this.startLocalWhisper();
      }
      if (this.recognizer && !this.isRecognizing) {
        try {
          this.recognizer.start();
        } catch (e) {
          console.debug('[VoiceSessionController] start notice:', e);
        }
      }
      // User explicitly enabled microphone -> immediately active listening and sync backend standby=false!
      this.setAwake(true);
      this.updateState('LISTENING');
      apiPost('/api/voice/standby', { standby: false }).catch(() => {});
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
  private dispatchVoiceCommand(
    rawText: string,
    matchedPrefix: string | null = null,
    enterStandby: boolean = false
  ): void {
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

    if (enterStandby) {
      // Lock standby immediately so slow commands ending with "and standby" don't stay open
      this.setAwake(false);
    } else {
      // Ensure state is awake and active dialogue window is renewed
      this.setAwake(true);
    }

    if (matchedPrefix) {
      const lower = text.toLowerCase();
      const prefixIdx = lower.indexOf(matchedPrefix);
      let command = '';
      if (prefixIdx !== -1) {
        const beforeRaw = text.substring(0, prefixIdx).replace(/[,\s.!?-]+$/, '').trim();
        const after = text.substring(prefixIdx + matchedPrefix.length).replace(/^[,\s.!?-]+/, '').trim();
        const fillerOnly = /^(?:hey|hi|ok|okay|alright|so|well|um|uh|please)$/i.test(beforeRaw);
        const before = fillerOnly ? '' : beforeRaw;
        if (before && after) {
          command = `${before} ${after}`.trim();
        } else if (after) {
          command = after;
        } else if (before) {
          // If only a bare single verb aimed at FRIDAY (e.g. "Close Friday"), keep full phrase intact
          const bareTargetVerb = /^(?:close|minimize|maximize|hide|show|quit|exit|restart)$/i.test(before);
          command = bareTargetVerb ? text.trim() : before;
        }
      }
      if (!command) {
        // User spoke ONLY the wake word ("Hey Friday" / "Friday")
        // Dispatch wake greeting so backend responds "Yes, Boss?" and stays awake in active listening
        console.log('[VoiceSessionController] Wake word alone detected. Dispatching wake greeting.');
        this.options.onVoiceCommand('Hey Friday');
      } else {
        // User spoke "<wake> <command>" or "<command> <wake>"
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

    if (isHardStop && (this.session.ttsPlaying || this.isAwake)) {
      console.log('[VoiceSessionController] Fast hard stop recognized:', cleanLower);
      if (this.silenceTimer) {
        clearTimeout(this.silenceTimer);
        this.silenceTimer = null;
      }
      this.triggerBargeIn('stop_phrase', this.isAwake);
      this.options.onTranscriptChange('');
      return;
    }

    // 1.5 Pause Words Handling (Silence audio instantly, but allow command to reach backend for bookmarking)
    const pauseWords = ['pause', 'hold on', 'wait a second', 'wait a minute', 'hold up'];
    const isPauseWord = pauseWords.some(
      (p) => cleanLower === p || cleanLower.startsWith(`${p} `) || cleanLower.endsWith(` ${p}`)
    );
    if (isPauseWord && this.session.ttsPlaying && this.isAwake) {
      console.log('[VoiceSessionController] Pause phrase over active speech. Silencing speakers.');
      this.triggerBargeIn('pause_phrase', true);
    }

    // 2. Explicit Standby Phrase Recognition (never swallow without syncing backend)
    const mentionsPcSleep = /\b(computer|pc|laptop|system|windows|machine|desktop)\b/i.test(cleanLower);
    const isStandbyPhrase =
      !mentionsPcSleep &&
      /^(?:(?:hey|ok|okay|hi|alright|great|good|fine|nothing|well|so)[\s,]+)*(?:friday[\s,]+)?(?:please\s+|just\s+|now\s+)*(?:go\s+to\s+stand\s*by(?:\s+mode)?|stand\s*by(?:\s+mode|\s+for\s+now)?|go\s+to\s+sleep|sleep\s+(?:mode|now|for\s+now)|that'?s\s+all(?:\s+for\s+now)?)(?:[\s,]+friday)?[.!?]*$/i.test(
        cleanLower
      );
    const hasTrailingStandby =
      !mentionsPcSleep &&
      /(?:\s*,\s*|\s+(?:and|then)\s+)(?:please\s+)?(?:go\s+to\s+stand\s*by(?:\s+mode)?|stand\s*by(?:\s+mode|\s+for\s+now)?|that'?s\s+all(?:\s+for\s+now)?)[.!?]*$/i.test(
        cleanLower
      );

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

    // 6. Strict Gate Check: Wake Word vs Active Continuous Listening
    const now = Date.now();
    const isWithinActiveWindow =
      this.isAwake && (this.wakeTtlMs <= 0 || now - this.lastWakeTime < this.wakeTtlMs);

    // Audio-level Barge-In: If TTS is active, barge-in is permitted ONLY if:
    // a) An explicit wake word was detected ("Hey Friday"), OR
    // b) User is in active listening mode (not standby).
    if (this.session.ttsPlaying) {
      if (!matchedPrefix && !isWithinActiveWindow) {
        console.log('[VoiceSessionController] Mic bleed/noise while TTS playing in standby suppressed:', text);
        return;
      }
      console.log('[VoiceSessionController] Authorized user barged in over TTS:', text);
      this.triggerBargeIn('speech_onset', true);
      this.setAwake(true);
    }

    if (isStandbyPhrase) {
      if (this.isAwake || matchedPrefix) {
        this.dispatchVoiceCommand(text, null, true);
      } else {
        this.restoreIdleOrListeningState();
      }
      return;
    }

    if (matchedPrefix) {
      // WAKE WORD DETECTED: Awaken FRIDAY and keep listening (unless trailing standby requested)
      if (hasTrailingStandby) {
        this.setAwake(false);
      } else {
        this.setAwake(true);
      }
      this.options.onTranscriptChange(text);
    } else if (isWithinActiveWindow || fromPtt) {
      // ALREADY AWAKE or explicit Push-to-Talk: process natural follow-up speech
      if (hasTrailingStandby) {
        this.setAwake(false);
      } else {
        this.setAwake(true);
        this.renewWakeWindow();
      }
      this.options.onTranscriptChange(text);
    } else {
      // STANDBY & NO WAKE WORD: strictly ignore utterance!
      if (this.isAwake) {
        this.setAwake(false);
      }
      this.restoreIdleOrListeningState();
      if (text.length > 2) {
        this.options.onTranscriptChange('Say "Hey Friday" to wake...');
        if (this.silenceTimer) {
          clearTimeout(this.silenceTimer);
        }
        this.silenceTimer = setTimeout(() => {
          this.options.onTranscriptChange('');
        }, 1500);
      }
      return;
    }

    // 7. Final or Fast Silence-Debounced Dispatch
    if (isFinal && text.trim().length > 0) {
      this.dispatchVoiceCommand(text, matchedPrefix, hasTrailingStandby);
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
          this.dispatchVoiceCommand(text, matchedPrefix, hasTrailingStandby);
        }
      }, debounceDelay);
    }
  }

  public triggerBargeIn(reason: string = 'user_speech', keepAwake: boolean = true): void {
    this.session.bargeInCount++;
    this.session.ttsPlaying = false;
    echoDetector.setActiveTtsChunk('');

    // Instant HTTP abort signal to silence backend speaker audio (<100ms)
    // Only cancel background computer-use tasks if the user explicitly said a stop phrase
    stopSpeechAndTask(reason === 'stop_phrase');

    if (keepAwake) {
      this.setAwake(true);
    }

    this.updateState(keepAwake ? 'BARGE_IN' : 'IDLE');
    // Rapid transition back to LISTENING (or IDLE if standby)
    setTimeout(() => {
      this.restoreIdleOrListeningState();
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
    // Ignore late cancellation events for an older superseded TTS session
    if (sessionId && this.session.currentTtsSessionId && this.session.currentTtsSessionId !== sessionId) {
      return;
    }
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
      const BASE_RMS_THRESHOLD = 0.032; // Continuous voice activity threshold (filters ambient hum/clicks)
      const TTS_RMS_THRESHOLD = 0.048;  // Elevated gate during TTS to avoid speaker bleed while allowing barge-in
      const PRE_ROLL_MAX_MS = 360;      // Real 360ms lookback so initial syllables ("Hey Fri-day") are never clipped
      const ONSET_MIN_MS = 120;         // Require 120ms sustained energy (filters <50ms keycaps/clicks/pops)
      const ACTIVE_MIN_MS = 120;        // Require >=120ms real speech energy in clip before Whisper upload
      const MAX_STANDBY_CAPTURE_MS = 5500;
      const MAX_ACTIVE_CAPTURE_MS = 15000;
      let sustainedSpeechMs = 0;
      let activeSpeechMs = 0;
      let preRollChunks: Uint8Array[] = [];
      let preRollBytes = 0;
      const maxPreRollBytes = Math.round(PRE_ROLL_MAX_MS * 32); // 16kHz * Int16 = 32 bytes/ms

      this.pcmPipeline = await createPcmAudioPipeline(stream, (pcm16Chunk, level) => {
        if (!this.session.listening || !this.isMounted) return;
        this.options.onAudioLevel?.(level);

        const now = Date.now();
        const chunkMs = Math.max(1, pcm16Chunk.byteLength / 32);

        // 1. Push-To-Talk Mode: capture every chunk unconditionally while hotkey is held
        if (this.isPttHeld) {
          this.pcmAudioChunks.push(pcm16Chunk);
          this.activeSpeechFrames += 1;
          return;
        }

        const activeThreshold = this.session.ttsPlaying ? TTS_RMS_THRESHOLD : BASE_RMS_THRESHOLD;
        const silenceMs = this.session.ttsPlaying ? 380 : this.isAwake ? 720 : 420;

        // 2. Continuous Hands-Free Mode: Duration-accurate RMS speech detection with pre-roll
        if (level > activeThreshold) {
          sustainedSpeechMs += chunkMs;
          this.lastSpeechTime = now;
          if (!this.isSpeakingLocally && sustainedSpeechMs >= ONSET_MIN_MS) {
            this.isSpeakingLocally = true;
            this.speechStartTime = now;
            activeSpeechMs = sustainedSpeechMs;
            this.activeSpeechFrames = 1;
            this.pcmAudioChunks = [...preRollChunks];
            preRollChunks = [];
            preRollBytes = 0;
            if (this.isAwake && !this.session.ttsPlaying) {
              this.options.onTranscriptChange('Listening...');
              this.updateState('LISTENING');
            }
          }
          if (this.isSpeakingLocally) {
            activeSpeechMs += chunkMs;
            this.activeSpeechFrames += 1;
            this.pcmAudioChunks.push(pcm16Chunk);
            const capMs = this.isAwake ? MAX_ACTIVE_CAPTURE_MS : MAX_STANDBY_CAPTURE_MS;
            if (now - this.speechStartTime > capMs) {
              this.isSpeakingLocally = false;
              sustainedSpeechMs = 0;
              preRollChunks = [];
              preRollBytes = 0;
              if (this.isAwake) {
                this.sendPcmChunksToBackend();
              } else {
                // Continuous background media in standby (>5.5s without pause) -> discard instead of burning Whisper
                this.pcmAudioChunks = [];
                this.activeSpeechFrames = 0;
              }
              activeSpeechMs = 0;
            }
          } else {
            preRollChunks.push(pcm16Chunk);
            preRollBytes += pcm16Chunk.byteLength;
            while (preRollBytes > maxPreRollBytes && preRollChunks.length > 1) {
              const removed = preRollChunks.shift();
              if (removed) preRollBytes -= removed.byteLength;
            }
          }
        } else {
          sustainedSpeechMs = 0;
          if (this.isSpeakingLocally) {
            this.pcmAudioChunks.push(pcm16Chunk);
            if (now - this.lastSpeechTime > silenceMs) {
              this.isSpeakingLocally = false;
              preRollChunks = [];
              preRollBytes = 0;
              if (activeSpeechMs >= ACTIVE_MIN_MS) {
                this.sendPcmChunksToBackend();
              } else {
                this.pcmAudioChunks = [];
                this.restoreIdleOrListeningState();
              }
              activeSpeechMs = 0;
              this.activeSpeechFrames = 0;
            }
          } else {
            preRollChunks.push(pcm16Chunk);
            preRollBytes += pcm16Chunk.byteLength;
            while (preRollBytes > maxPreRollBytes && preRollChunks.length > 1) {
              const removed = preRollChunks.shift();
              if (removed) preRollBytes -= removed.byteLength;
            }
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
   * Zero-copy 16kHz Int16 PCM upload to backend Whisper fast-path (avoids WAV packaging & soundfile decode).
   */
  private async sendPcmChunksToBackend(fromPtt: boolean = false): Promise<void> {
    if (this.pcmAudioChunks.length === 0) return;
    const chunks = [...this.pcmAudioChunks];
    this.pcmAudioChunks = [];

    // Filter out accidental clicks/taps (< 0.35s = ~11,200 bytes of 16kHz 16-bit mono)
    let totalBytes = 0;
    for (let i = 0; i < chunks.length; i++) totalBytes += chunks[i].byteLength;
    if (totalBytes < 11200) {
      this.restoreIdleOrListeningState();
      return;
    }

    // Avoid overlapping concurrent Whisper uploads during rapid noise spikes
    if (this.isTranscribing && !fromPtt) {
      this.restoreIdleOrListeningState();
      return;
    }

    const pcmBytes = new Uint8Array(totalBytes);
    let offset = 0;
    for (let i = 0; i < chunks.length; i++) {
      pcmBytes.set(chunks[i], offset);
      offset += chunks[i].byteLength;
    }

    if (this.isAwake && !this.session.ttsPlaying) {
      this.options.onTranscriptChange('Transcribing voice...');
      this.updateState('PROCESSING');
    }
    this.isTranscribing = true;

    try {
      let token = await loadSessionToken();
      const apiBase = this.options.getApiBase();
      const headers: Record<string, string> = { 'Content-Type': 'audio/pcm' };
      if (token) headers['X-Friday-Token'] = token;

      const url = token
        ? `${apiBase}/api/voice/transcribe?token=${encodeURIComponent(token)}`
        : `${apiBase}/api/voice/transcribe`;

      let res = await fetch(url, {
        method: 'POST',
        headers,
        body: pcmBytes,
      });

      if (res.status === 401 || res.status === 403) {
        token = await loadSessionToken(true);
        if (token) headers['X-Friday-Token'] = token;
        const retryUrl = token
          ? `${apiBase}/api/voice/transcribe?token=${encodeURIComponent(token)}`
          : `${apiBase}/api/voice/transcribe`;
        res = await fetch(retryUrl, { method: 'POST', headers, body: pcmBytes });
      }

      if (res.ok) {
        const data = await res.json();
        const transcript = (data.text || data.transcript || '').trim();
        if (transcript && transcript !== '[speech engine unavailable]') {
          const cleaned = this.cleanIndianEnglish(transcript);
          if (this.isAwake) {
            this.options.onTranscriptChange(cleaned);
          }
          this.handleIncomingSpeech(cleaned, true, fromPtt);
        } else {
          if (this.isAwake) this.options.onTranscriptChange('');
          this.restoreIdleOrListeningState();
        }
      } else {
        console.warn('[LocalWhisper] Transcribe HTTP error:', res.status);
        this.options.onTranscriptChange('');
        this.restoreIdleOrListeningState();
      }
    } catch (err) {
      console.warn('[LocalWhisper] Transcribe error:', err);
      this.options.onTranscriptChange('');
      this.restoreIdleOrListeningState();
    } finally {
      this.isTranscribing = false;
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
