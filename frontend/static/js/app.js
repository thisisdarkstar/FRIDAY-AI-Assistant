/**
 * FRIDAY browser voice recognizer, wake handling, and voice-command dispatch.
 */

function scheduleRecognitionRestart(reason, options = {}) {
    if (!isVoiceModeActive()) return;

    const recreate = options.recreate !== false;
    const immediate = !!options.immediate;
    if (_sttRestartTimer) {
        clearTimeout(_sttRestartTimer);
    }

    _sttRestartAttempts += 1;
    const delay = immediate
        ? 30
        : Math.min(STT_RESTART_MAX_MS, STT_RESTART_BASE_MS * (2 ** Math.min(_sttRestartAttempts - 1, 4)));

    logClientEvent('warning', 'stt_restart_scheduled', {
        reason,
        delay_ms: delay,
        attempts: _sttRestartAttempts,
        fridayListening: state.fridayListening,
        listeningForCommand: state.listeningForCommand
    });

    _sttRestartTimer = setTimeout(() => {
        _sttRestartTimer = null;
        if (!isVoiceModeActive()) return;

        if (recognition) {
            const oldRecognition = recognition;
            if (recreate) {
                recognition = null;
                oldRecognition.onend = null;
                oldRecognition.onerror = null;
                oldRecognition.onresult = null;
            }
            // Mark as intentional abort so onerror('aborted') doesn't schedule a
            // competing restart and double-increment _sttRestartAttempts.
            state.recognitionResetPending = true;
            _resetPendingSince = Date.now();
            try {
                oldRecognition.abort();
            } catch (_) {
                try { oldRecognition.stop(); } catch (_ignored) { }
            }
        }

        if (!recognition) {
            recognition = initSpeechRecognition();
        }
        if (!recognition) {
            flashVoiceStatus('Speech recognition not supported');
            logClientEvent('error', 'stt_restart_unavailable', { reason });
            return;
        }

        try {
            noteSttActivity();
            recognition.start();
            _sttRestartAttempts = 0;
            logClientEvent('info', 'stt_restart_started', { reason });
        } catch (e) {
            const message = e?.message || String(e);
            if (!message.toLowerCase().includes('already started')) {
                logClientEvent('warning', 'stt_restart_failed', { reason, error: message });
                scheduleRecognitionRestart(`restart_failed:${reason}`, { recreate: true });
            }
        }
    }, delay);
}

function startSttWatchdog() {
    if (_sttWatchdogTimer) return;
    _sttWatchdogTimer = setInterval(() => {
        if (!isVoiceModeActive() || !recognition) return;

        // Fail-safe: if the reset-pending flag has been on too long, the abort
        // didn't trigger any handler that cleared it. Force-clear and proceed.
        if (state.recognitionResetPending) {
            const pendingAge = _resetPendingSince ? Date.now() - _resetPendingSince : 0;
            if (pendingAge > STT_RESET_PENDING_MAX_MS) {
                logClientEvent('warning', 'stt_reset_pending_stuck_cleared', { pending_age_ms: pendingAge });
                state.recognitionResetPending = false;
                _resetPendingSince = 0;
            } else {
                return;
            }
        }

        const ageMs = Date.now() - _sttLastActivityAt;
        if (ageMs < STT_STALE_MS || isTtsPlaybackActive()) {
            return;
        }

        // Don't kill STT mid-utterance - user is actively speaking a command.
        if (state.listeningForCommand) {
            noteSttActivity();
            return;
        }

        logClientEvent('warning', 'stt_watchdog_stale', {
            age_ms: ageMs,
            fridayListening: state.fridayListening,
            listeningForCommand: state.listeningForCommand
        });
        noteSttActivity();
        scheduleRecognitionRestart('watchdog_stale', { recreate: true, immediate: true });
    }, STT_WATCHDOG_INTERVAL_MS);
}

// ==================== Client-side Transcript Normalization ====================

const CLIENT_CORRECTIONS = {
    'screen slot': 'screenshot',
    'screen sort': 'screenshot',
    'screen shot': 'screenshot',
    'skreen shot': 'screenshot',
    'close the edges': 'close edge',
    'close the edge': 'close edge',
    'close microsoft edge': 'close edge',
    'close ms edge': 'close edge',
    'whats app': 'whatsapp',
    'face book': 'facebook',
    'close the page': 'close the tab',
    'close page': 'close tab',
    'screen saap': 'screenshot',
    'screen salt': 'screenshot',
    'screen soot': 'screenshot',
    'scare shot': 'screenshot',
    'screen source': 'screenshot',
    'screen source shot': 'screenshot',
    'skrip': 'screenshot',
    'scrap': 'screenshot',
    'tank you': 'thank you',
    'thanks you': 'thank you',
    'thank u': 'thank you',
    'thnx': 'thanks',
    'thx': 'thanks',
    'tq': 'thank you',
    'whats up': 'whatsapp',
    'watsapp': 'whatsapp',
    'wats up': 'whatsapp',
    'quit whatsapp': 'close whatsapp',
    'be quite': 'be quiet',
    'quite please': 'quiet please',
    'tipe': 'type',
    'kleek': 'click',
    'klik': 'click',
    'clik': 'click',
    'double quick': 'double click',
    'double kick': 'double click',
    'rite': 'write',
    'writ': 'write',
    'pest hair': 'paste here',
    'best hair': 'paste here',
    'pest here': 'paste here',
    'pest code': 'paste code',
    'chicken log': 'check log',
};

const CLIENT_WAKE_WORD_VARIANTS = ['friday', 'fridai', 'frieday', 'fridy', 'fridae', 'fridday'];

const CLIENT_SHORT_FALSE_POSITIVES = new Set([
    'you', 'yeah', 'yep', 'nope', 'okay', 'ok', 'uh', 'um', 'ah', 'oh',
    'sorry', 'please', 'welcome', 'ya', 'yup', 'k', 'kk', 'hmm', 'huh', 'huhu',
]);

const CLIENT_ACKNOWLEDGMENT_PHRASES = new Set([
    'thank you', 'thanks you', 'thanks', 'thanks a lot', 'thank you very much',
    "you're welcome", 'welcome', 'no problem', "it's okay", 'sure', 'ok', 'okay',
    'alright', 'got it', 'understood', 'i see',
]);

function _clientNormalizeTranscript(text) {
    let normalized = text.toLowerCase().trim();
    normalized = normalized.replace(/\s+/g, ' ');
    for (const [wrong, correct] of Object.entries(CLIENT_CORRECTIONS)) {
        const escaped = wrong.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const regex = new RegExp('\\b' + escaped + '\\b', 'g');
        normalized = normalized.replace(regex, correct);
    }
    normalized = normalized.replace(/'/g, '');
    normalized = normalized.replace(/\s+/g, ' ').trim();
    return normalized;
}

function _clientContainsWakeWord(normalized, sensitivity = 5) {
    if (!normalized) return false;
    const words = normalized.split(/\s+/);
    if (words.includes('friday')) return true;
    sensitivity = Math.max(1, Math.min(10, Number(sensitivity) || 5));
    if (sensitivity >= 6) {
        return CLIENT_WAKE_WORD_VARIANTS.some(v => words.includes(v));
    }
    return false;
}

async function _clientNormalizeVoiceText(text, mode, ttsReferenceText = '') {
    const normalized = _clientNormalizeTranscript(text);
    const wakeDetected = _clientContainsWakeWord(normalized);

    let shouldIgnore = false;
    let ignoreReason = null;

    if (!normalized) {
        shouldIgnore = true;
        ignoreReason = 'empty';
    } else if (mode === 'wake') {
        shouldIgnore = !wakeDetected;
        ignoreReason = wakeDetected ? null : 'wake_word_not_detected';
    }

    return {
        success: true,
        raw_text: text,
        normalized_text: normalized,
        should_ignore: shouldIgnore,
        ignore_reason: ignoreReason,
        wake_word_detected: wakeDetected,
        interrupt_detected: false,
        probable_tts_echo: false,
        confirmation_pending: false,
        pending_interaction: false,
        pending: null,
        choices: [],
        confirmation_response: null,
    };
}

// ==================== Speech Recognition ====================
function initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        console.warn('Speech recognition not supported');
        return null;
    }

    const rec = new SpeechRecognition();
    rec.continuous = true;
    rec.interimResults = true;
    rec.lang = 'en-IN';
    noteSttActivity();

    rec.onresult = async (event) => {
        noteSttActivity();
        _sttRestartAttempts = 0;
        const recognized = collectRecognitionTranscript(event);
        const transcript = recognized.transcript;
        if (!transcript) return;
        const isStopPhrase = isTtsInterruptPhrase(transcript);

        // Ignore window (post-TTS echo flush) - stop phrases always pass through.
        if (Date.now() < state.ignoreResultsUntil && !isStopPhrase) {
            return;
        }

        noteSttVisualActivity(recognized.isFinal ? 'final' : 'interim', transcript);

        if (isStopPhrase && shouldHandleTtsInterruptNow()) {
            // Only skip if TTS is confirmed not playing - prevents echo suppression
            // from swallowing legitimate stop commands during multi-chunk playback.
            if (isRecentTtsStopActive() && !isTtsPlaybackActive()) {
                console.log('[STT] Duplicate stop phrase after recent stop, ignoring:', transcript);
                recoverVoiceStateAfterTtsStop();
                return;
            }
            console.log('>>> TTS INTERRUPT (local) <<<');
            state.pendingCommandTranscript = null;
            clearCommandFinalTranscript();
            flashVoiceStatus('Stopping speech...');
            stopTtsPlayback();
            return;
        }

        // TTS already stopped recently - swallow duplicate stop phrase so it doesn't
        // fall through and get processed as a regular command.
        if (isStopPhrase && isRecentTtsStopActive()) {
            recoverVoiceStateAfterTtsStop();
            return;
        }

        // Partial stop-word stem (e.g. "sto", "qui") while TTS is audibly playing.
        if (isTtsPlaybackActive() || state.ttsState.bargeInActive) {
            if (isProbableInterruptStem(transcript)) {
                console.log('>>> TTS INTERRUPT STEM DETECTED <<<');
                state.pendingCommandTranscript = null;
                clearCommandFinalTranscript();
                flashVoiceStatus('Stopping speech...');
                stopTtsPlayback();
                return;
            }
        }

        const mode = state.listeningForCommand ? 'command' : 'wake';
        const ttsActive = isTtsPlaybackActive();
        const recentStopActive = isRecentTtsStopActive();
        const echoReferenceText = currentInterruptEchoReference();

        console.log(
            '--- onresult --- isFinal:',
            recognized.isFinal,
            '| transcript:',
            transcript,
            '| listeningForCommand:',
            state.listeningForCommand,
            '| ttsActive:',
            ttsActive,
            '| recentStopActive:',
            recentStopActive
        );

        if (ttsActive || state.ttsState.bargeInActive) {
            if (isProbableTtsEchoLocal(transcript, echoReferenceText)) {
                return;
            }
            // Non-interrupt final result during TTS → queue for after TTS ends.
            if (recognized.hasFinal && recognized.finalTranscript.length >= 2 && state.listeningForCommand) {
                const queuedTranscript = appendCommandFinalTranscript(recognized.finalTranscript);
                state.pendingCommandTranscript = queuedTranscript;
                state.pendingCommandQueuedAt = Date.now();
                flashVoiceStatus('Queued - will run after I finish speaking...');
                console.log('[STT] Queued command during TTS:', queuedTranscript);
            } else if (transcript.length > 0 && !isWakeAckSuppressed()) {
                // Skip during wake-ack: the ack is short and known, so flushing the
                // recognition buffer afterwards costs us the start of the user's
                // command (resetRecognitionAfterTtsStop adds a 600 ms ignore window).
                state.pendingTtsSpeechFlush = true;
            }
            return;
        }

        if (recentStopActive && isProbableTtsEchoLocal(transcript, echoReferenceText)) {
            console.log('[STT] Ignoring residual TTS echo after stop:', transcript);
            return;
        }

        if (state.pendingTtsSpeechFlush && transcript.length > 0) {
            console.log('[STT] Dropping buffered speech captured during TTS:', transcript);
            suppressPostTtsEcho(350);
            return;
        }

        if (!recognized.isFinal) {
            if (recognized.hasFinal && state.listeningForCommand) {
                appendCommandFinalTranscript(recognized.finalTranscript);
                scheduleCommandFinalFlush();
            } else if (recognized.interimTranscript && _commandFinalTranscriptBuffer) {
                scheduleCommandFinalFlush();
            }
            if (state.listeningForCommand && transcript.length > 0 && !isWakeAckSuppressed()) {
                flashVoiceStatus('Heard: ' + previewCommandTranscript(recognized.interimTranscript || transcript) + '...');
            }
            return;
        }

        if (state.listeningForCommand) {
            appendCommandFinalTranscript(recognized.finalTranscript || transcript);
            flashVoiceStatus('Heard: ' + _commandFinalTranscriptBuffer + '...');
            scheduleCommandFinalFlush();
            return;
        }

        const normalized = await _clientNormalizeVoiceText(transcript, mode, echoReferenceText);

        if (normalized.interrupt_detected) {
            if (shouldHandleTtsInterruptNow()) {
                console.log('>>> TTS INTERRUPT DETECTED (API) <<<');
                flashVoiceStatus('Stopping speech...');
                stopTtsPlayback();
                return;
            }
            if (recentStopActive && !isTtsPlaybackActive()) {
                console.log('[STT] Ignoring duplicate backend interrupt after stop:', transcript);
                recoverVoiceStateAfterTtsStop();
                return;
            }
            if (!shouldHandleTtsInterruptNow()) {
                console.log('[STT] Ignoring backend interrupt match with no active TTS:', transcript);
            }
        }

        if (normalized.probable_tts_echo && (ttsActive || isWakeAckSuppressed() || recentStopActive)) {
            return;
        }

        if (!state.listeningForCommand && normalized.wake_word_detected) {
            console.log('>>> WAKE WORD DETECTED <<<');
            noteSttVisualActivity('wake', transcript);
            state.listeningForCommand = true;
            state.wakeAckSuppressUntil = Date.now() + 2200;
            const wakeAckText = pickWakeAckPhrase();
            state.wakeAckReferenceText = wakeAckText;

            flashVoiceStatus('Wake word detected!');
            speakText(wakeAckText, { wakeAck: true, suppressMs: 2200 });

            setTimeout(() => {
                flashVoiceStatus('Listening for command...');
                console.log('Ready for command - speak now!');
            }, 2200);
            return;
        }

        if (
            state.listeningForCommand &&
            !normalized.should_ignore &&
            (normalized.normalized_text.length > 2 || normalized.confirmation_response)
        ) {
            console.log('>>> SENDING COMMAND:', normalized.normalized_text);
            noteSttVisualActivity('processing', normalized.normalized_text);
            flashVoiceStatus('Processing...');
            processVoiceCommand(normalized.normalized_text);
            flashVoiceStatus('Say next command or say Friday to leave...');
            return;
        }

        if (state.listeningForCommand && normalized.should_ignore) {
            flashVoiceStatus('Heard: ' + transcript + '...');
        }
    };

    rec.onstart = () => {
        noteSttActivity();
        noteSttVisualActivity('start');
        _sttRestartAttempts = 0;
        // Clear the reset-pending flag here too - abort() on a recreated instance
        // nulls the old handlers, so neither onend nor onerror fires to clear it.
        // If we don't clear here, a silent user keeps the flag stuck and the
        // watchdog skips forever, leading to a "wedged" STT.
        state.recognitionResetPending = false;
    };

    rec.onerror = (event) => {
        noteSttActivity();
        console.warn('[STT] Recognition error:', event.error);
        state.recognitionResetPending = false;
        logClientEvent('warning', 'stt_error', {
            error: event.error,
            message: event.message || '',
            fridayListening: state.fridayListening,
            listeningForCommand: state.listeningForCommand
        });
        if (event.error === 'not-allowed') {
            // True permission denial - user must re-grant in browser settings.
            flashVoiceStatus('Microphone permission denied - check browser settings');
            state.fridayListening = false;
            state.listeningForCommand = false;
            return;
        }
        if (event.error === 'audio-capture' || event.error === 'interrupted') {
            // Transient on Windows: audio device switch, TTS conflict, another app grabbed mic.
            // Retry - do NOT permanently kill listening state.
            flashVoiceStatus('Microphone briefly unavailable, retrying...');
            scheduleRecognitionRestart(`error:${event.error}`, { recreate: true });
            return;
        }
        if (event.error === 'no-speech') {
            scheduleRecognitionRestart('error:no-speech', { recreate: true });
            return;
        }
        if (event.error === 'network') {
            console.warn('[STT] Network error - Web Speech API unavailable.');
            flashVoiceStatus('Voice network error. Reconnecting...');
            scheduleRecognitionRestart('error:network', { recreate: true });
            return;
        }
        // 'aborted' with recognitionResetPending = intentional abort from scheduleRecognitionRestart
        // or resetRecognitionAfterTtsStop - onend will handle the restart, skip here.
        if (event.error !== 'aborted' || !state.recognitionResetPending) {
            scheduleRecognitionRestart(`error:${event.error || 'unknown'}`, { recreate: true });
        }
    };

    rec.onend = () => {
        noteSttActivity();
        const wasResetPending = state.recognitionResetPending;
        state.recognitionResetPending = false;
        // Natural end or intentional abort - clear backoff so routine cycling stays fast.
        _sttRestartAttempts = 0;
        console.log('Recognition ended, fridayListening:', state.fridayListening, 'listeningForCommand:', state.listeningForCommand);
        logClientEvent('debug', 'stt_end', {
            fridayListening: state.fridayListening,
            listeningForCommand: state.listeningForCommand,
            resetPending: wasResetPending
        });

        // Auto-restart if still in listening mode OR command mode
        if (state.fridayListening || state.listeningForCommand) {
            console.log('Auto-restarting...');
            scheduleRecognitionRestart('onend', { recreate: true, immediate: true });
        }
    };

    return rec;
}

function toggleFridayVoice() {
    console.log('toggleFridayVoice called, current state:', state.fridayListening);

    const voiceStatus = document.getElementById('voiceStatus');
    const statusText = voiceStatus?.querySelector('.status-text');
    const statusDot = voiceStatus?.querySelector('.status-dot');

    if (state.fridayListening) {
        // Stop
        console.log('Stopping recognition');
        state.fridayListening = false;
        state.listeningForCommand = false;
        state.wakeAckSuppressUntil = 0;
        state.wakeAckReferenceText = '';
        clearCommandFinalTranscript();
        resetSttVisualActivity();
        _applyTtsStatusSnapshot();
        isFridayWakeWord = false;

        if (recognition) {
            try {
                recognition.stop();
            } catch (e) { }
            recognition = null;
        }
        stopInterruptSpeechMonitor();

        statusDot?.classList.remove('listening');
        statusText.textContent = 'Click to start voice mode';

        const canvas = document.getElementById('voiceCanvas');
        const ctx = canvas?.getContext('2d');
        if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height);

    } else {
        // Start
        console.log('Starting recognition');
        state.fridayListening = true;
        state.justWokeUp = false;
        isFridayWakeWord = false;
        _updateHeaderStatus();

        recognition = initSpeechRecognition();

        if (!recognition) {
            statusText.textContent = 'Speech recognition not supported';
            state.fridayListening = false;
            return;
        }

        if (CONFIG.primeMicCapture) {
            // Optional mic priming. Disabled by default because opening an
            // additional browser mic stream can trigger Windows communications
            // ducking even when audio-processing constraints are off.
            _primeNonDuckingMicCapture().finally(() => { });
        }

        try {
            recognition.start();
            if (CONFIG.enableEnergyBargeIn) {
                startInterruptSpeechMonitor();
            }
            statusDot?.classList.add('listening');
            statusText.textContent = 'Say "Friday" to activate...';
            drawIdleVoiceWave();
        } catch (err) {
            console.error('Failed to start:', err);
            statusText.textContent = 'Failed to start: ' + err.message;
            state.fridayListening = false;
        }
    }
}

async function cancelCurrentCommand() {
    try {
        await fetch(`${CONFIG.apiBase}/command/cancel`, {
            method: 'POST',
            headers: apiWriteHeaders()
        });
    } catch (e) {
        console.warn('[Cancel] Error cancelling command:', e);
    }
}

async function processVoiceCommand(text) {
    const _tc = performance.now();
    console.log('processVoiceCommand:', text);
    try {
        if (isTtsInterruptPhrase(text) && shouldHandleTtsInterruptNow()) {
            stopTtsPlayback();
            showResponse('Stopping speech...');
            flashVoiceStatus('Speech stopped.');
            telemetry.record('processVoiceCommand', 'interrupt', performance.now() - _tc);
            return;
        }
        showResponse('Processing: ' + text);
        addToHistory(text, 'Processing...');
        activateTtsFastPoll();

        const res = await fetch(`${CONFIG.apiBase}/voice/process`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({
                transcription: text,
                sensitivity: CONFIG.voiceSensitivity,
                voice: getSelectedVoiceId()
            })
        });

        const data = await res.json();
        const serverTime = data.timing_ms || 0;
        const clientTime = performance.now() - _tc;
        telemetry.record('processVoiceCommand', 'server', serverTime);
        telemetry.record('processVoiceCommand', 'total', clientTime);

        if (data.success) {
            if (data.ignored) {
                flashVoiceStatus('Didn\'t catch a command');
                return;
            }
            if (data.interrupted_tts) {
                applyResponseEnvelope(data);
                flashVoiceStatus('Speech stopped.');
                return;
            }
            noteBackendSpeechForEchoSuppression(data);
            const responseText = applyResponseEnvelope(data);
            addToHistory(text, responseText);
            loadArtifacts();

            if (responseText && responseText.includes('FRIDAY_SLEEP')) {
                flashVoiceStatus('FRIDAY going to sleep...');
                if (recognition) {
                    try { recognition.stop(); } catch (e) { }
                }
                state.listeningForCommand = false;
                state.fridayListening = false;
                setTimeout(() => {
                    flashVoiceStatus('Say "Friday" to wake up...');
                    if (!state.fridayListening) {
                        toggleFridayVoice();
                    }
                }, 2000);
                return;
            }

            flashVoiceStatus('Listening for next command...');
        } else {
            showResponse(data.error || 'Failed');
        }

    } catch (err) {
        console.error('Voice command error:', err);
        showResponse('Error: ' + err.message);
    }
}

// ── Streaming code generation (SSE via POST + ReadableStream) ───────────────────

let _codeStreamAbort = null;

function _parseSseEvent(line) {
    if (line.startsWith('event: ')) return {type: 'event', value: line.slice(7).trim()};
    if (line.startsWith('data: ')) {
        try { return {type: 'data', value: JSON.parse(line.slice(6))}; }
        catch { return {type: 'data', value: line.slice(6)}; }
    }
    return null;
}

async function streamCodeGeneration(query) {
    const el = document.getElementById('responseText');
    showResponse('Generating code...');
    _codeStreamAbort = new AbortController();

    try {
        const res = await fetch(`${CONFIG.apiBase}/code/stream`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({query}),
            signal: _codeStreamAbort.signal,
        });

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buf = '';
        let planText = '';
        let codeText = '';
        let currentEvent = '';

        while (true) {
            const {done, value} = await reader.read();
            if (done) break;

            buf += decoder.decode(value, {stream: true});
            const lines = buf.split('\n');
            buf = lines.pop() || '';

            for (const line of lines) {
                if (!line.trim()) {
                    if (currentEvent === 'code' && codeText) {
                        el.textContent = codeText;
                    }
                    currentEvent = '';
                    continue;
                }

                const parsed = _parseSseEvent(line);
                if (!parsed) continue;

                if (parsed.type === 'event') {
                    currentEvent = parsed.value;
                } else if (parsed.type === 'data' && parsed.value) {
                    const d = parsed.value;
                    if (currentEvent === 'plan' && d.token) {
                        planText += d.token;
                    } else if (currentEvent === 'code' && d.token) {
                        codeText += d.token;
                        el.textContent = codeText;
                    } else if (currentEvent === 'code_done' && d.code) {
                        codeText = d.code;
                        el.textContent = codeText;
                    } else if (currentEvent === 'error' && d.error) {
                        showResponse('Error: ' + d.error);
                    }
                }
            }
        }

        if (codeText) {
            showResponse(codeText);
            addToHistory(query, codeText);
        }
    } catch (err) {
        if (err.name !== 'AbortError') {
            console.error('Stream code error:', err);
            showResponse('Code generation failed: ' + err.message);
        }
    }
}

function abortCodeStream() {
    if (_codeStreamAbort) {
        _codeStreamAbort.abort();
        _codeStreamAbort = null;
    }
}

