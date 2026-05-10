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

        // Don't kill STT mid-utterance — user is actively speaking a command.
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

        // Ignore window (post-TTS echo flush) — stop phrases always pass through.
        if (Date.now() < state.ignoreResultsUntil && !isStopPhrase) {
            return;
        }

        noteSttVisualActivity(recognized.isFinal ? 'final' : 'interim', transcript);

        if (isStopPhrase && shouldHandleTtsInterruptNow()) {
            // Only skip if TTS is confirmed not playing — prevents echo suppression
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

        // TTS already stopped recently — swallow duplicate stop phrase so it doesn't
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
                flashVoiceStatus('Queued — will run after I finish speaking...');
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

        const normalized = await normalizeVoiceText(transcript, mode, echoReferenceText);
        if (!normalized.success) {
            console.error('[JS] Normalize error:', normalized.error);
            return;
        }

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
        // Clear the reset-pending flag here too — abort() on a recreated instance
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
            // True permission denial — user must re-grant in browser settings.
            flashVoiceStatus('Microphone permission denied — check browser settings');
            state.fridayListening = false;
            state.listeningForCommand = false;
            return;
        }
        if (event.error === 'audio-capture' || event.error === 'interrupted') {
            // Transient on Windows: audio device switch, TTS conflict, another app grabbed mic.
            // Retry — do NOT permanently kill listening state.
            flashVoiceStatus('Microphone briefly unavailable, retrying...');
            scheduleRecognitionRestart(`error:${event.error}`, { recreate: true });
            return;
        }
        if (event.error === 'no-speech') {
            scheduleRecognitionRestart('error:no-speech', { recreate: true });
            return;
        }
        if (event.error === 'network') {
            console.warn('[STT] Network error — Web Speech API unavailable.');
            flashVoiceStatus('Voice network error. Reconnecting...');
            scheduleRecognitionRestart('error:network', { recreate: true });
            return;
        }
        // 'aborted' with recognitionResetPending = intentional abort from scheduleRecognitionRestart
        // or resetRecognitionAfterTtsStop — onend will handle the restart, skip here.
        if (event.error !== 'aborted' || !state.recognitionResetPending) {
            scheduleRecognitionRestart(`error:${event.error || 'unknown'}`, { recreate: true });
        }
    };

    rec.onend = () => {
        noteSttActivity();
        const wasResetPending = state.recognitionResetPending;
        state.recognitionResetPending = false;
        // Natural end or intentional abort — clear backoff so routine cycling stays fast.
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

async function processVoiceCommand(text) {
    console.log('processVoiceCommand:', text);
    try {
        if (isTtsInterruptPhrase(text) && shouldHandleTtsInterruptNow()) {
            stopTtsPlayback();
            showResponse('Stopping speech...');
            flashVoiceStatus('Speech stopped.');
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

            // Handle FRIDAY_SLEEP - restart listening for trigger word
            if (responseText && responseText.includes('FRIDAY_SLEEP')) {
                flashVoiceStatus('FRIDAY going to sleep...');
                // Stop listening
                if (recognition) {
                    try { recognition.stop(); } catch (e) { }
                }
                state.listeningForCommand = false;
                state.fridayListening = false;

                // Wait a moment then restart listening for trigger word
                setTimeout(() => {
                    flashVoiceStatus('Say "Friday" to wake up...');
                    if (!state.fridayListening) {
                        toggleFridayVoice(); // Auto-restart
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

