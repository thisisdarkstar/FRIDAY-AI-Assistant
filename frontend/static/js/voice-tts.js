/**
 * FRIDAY TTS playback, echo suppression, and barge-in coordination.
 */

function _accumulateTtsEchoText(text) {
    if (!text) return;
    _ttsSpokenBuffer = (_ttsSpokenBuffer + ' ' + text).trim().slice(-1200);
    if (_ttsSpokenBufferClearTimer) clearTimeout(_ttsSpokenBufferClearTimer);
    _ttsSpokenBufferClearTimer = setTimeout(() => {
        _ttsSpokenBuffer = '';
        _ttsSpokenBufferClearTimer = null;
    }, 5000);
}

async function _primeNonDuckingMicCapture() {
    if (!navigator.mediaDevices?.getUserMedia) return;
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: NON_DUCKING_MIC_CONSTRAINTS
        });
        stream.getTracks().forEach(t => t.stop());
    } catch (_) { /* permission denied or not supported - silently skip */ }
}

function _speakBrowserTts(text) {
    if (!window.speechSynthesis) return false;
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    utterance.onstart = () => {
        console.log('[TTS] Browser fallback speech started');
        state.ttsState.playing = true;
    };
    utterance.onend = () => {
        console.log('[TTS] Browser fallback speech ended');
        _onTtsFinished();
    };
    utterance.onerror = (e) => {
        console.warn('[TTS] Browser fallback speech error:', e);
        _onTtsFinished();
    };
    window.speechSynthesis.speak(utterance);
    return true;
}

function _onTtsFinished() {
    state.ttsState.playing = false;
    state.ttsState.echoReferenceText = '';
    const stopBtn = document.getElementById('stopTtsBtn');
    if (stopBtn) stopBtn.style.display = 'none';
    _setTtsPollRate(_TTS_POLL_IDLE_MS);
}

function speakText(text, options = {}) {
    const { wakeAck = false, suppressMs = 0 } = options;
    console.log('Speaking:', text.substring(0, 50));

    _accumulateTtsEchoText(text);

    const voiceId = getSelectedVoiceId();
    console.log('[TTS] Using voice:', voiceId);

    const estimatedDuration = Math.max(1500, text.length * 80 + 1000);
    if (wakeAck) {
        state.wakeAckReferenceText = text || WAKE_ACK_REFERENCE_TEXT;
        state.wakeAckSuppressUntil = Date.now() + Math.max(suppressMs || 0, estimatedDuration);
    }
    activateTtsFastPoll();

    state.ttsState.playing = true;
    state.ttsState.currentText = text || '';
    state.ttsState.echoReferenceText = text || '';

    const stopBtn = document.getElementById('stopTtsBtn');
    if (stopBtn) stopBtn.style.display = 'inline-flex';

    fetch(`${CONFIG.apiBase}/tts`, {
        method: 'POST',
        headers: apiJsonHeaders(),
        body: JSON.stringify({ text: text, voice: voiceId })
    })
        .then(r => {
            if (!r.ok) throw new Error('TTS failed');
            console.log('[TTS] Playback requested');
        })
        .catch(e => {
            console.error('[TTS] Error, falling back to browser TTS:', e);
            _speakBrowserTts(text);
        });
}

function normalizeInterruptCandidate(text) {
    return text
        .toLowerCase()
        .replace(/[’']/g, '')
        .replace(/[^\w\s]/g, ' ')
        .replace(/\s+/g, ' ')
        .trim();
}

function extractInterruptCandidate(text) {
    const normalized = normalizeInterruptCandidate(text);
    if (!normalized) return '';

    let candidate = normalized;
    let updated = candidate;
    do {
        candidate = updated;
        updated = candidate.replace(/^(?:(?:hey\s+)?friday|ok(?:ay)?|please|can\s+you|could\s+you|would\s+you|will\s+you|just)\s+/, '');
    } while (updated !== candidate);
    do {
        candidate = updated;
        updated = candidate.replace(/\s+(please|friday|boss|now|right now|for now|for a second)$/, '');
    } while (updated !== candidate);
    return updated.trim();
}

function isTtsInterruptPhrase(text) {
    const candidate = extractInterruptCandidate(text);

    if (!candidate) return false;
    if (voicePhrasePolicy.ttsInterruptPhrases.has(candidate)) return true;

    for (const prefix of voicePhrasePolicy.interruptActionPrefixes) {
        if (candidate === prefix) return true;
        if (candidate.startsWith(prefix + ' ')) {
            const remainder = candidate.slice(prefix.length).trim();
            if (voicePhrasePolicy.interruptStopObjects.has(remainder)) return true;
        }
    }
    return false;
}

function isProbableInterruptStem(text) {
    const candidate = extractInterruptCandidate(text);
    if (!candidate || voicePhrasePolicy.ttsInterruptPhrases.has(candidate)) {
        return false;
    }
    if (candidate.length < 3) {
        return false;
    }
    if (!voicePhrasePolicy.probableInterruptStems.some((stem) => candidate.startsWith(stem))) {
        return false;
    }
    return Array.from(voicePhrasePolicy.ttsInterruptPhrases).some((phrase) => phrase.startsWith(candidate));
}

function isProbableTtsEchoLocal(text, ttsReferenceText) {
    const transcript = normalizeInterruptCandidate(text);
    const reference = normalizeInterruptCandidate(ttsReferenceText);
    if (!transcript || !reference) {
        return false;
    }
    if (isTtsInterruptPhrase(transcript)) {
        return false;
    }
    if (transcript === reference) {
        return true;
    }

    const transcriptTokens = transcript.split(' ');
    if (transcript.length >= 6 && transcriptTokens.length <= 5) {
        const boundedReference = ` ${reference} `;
        if (boundedReference.includes(` ${transcript} `)) {
            return true;
        }
    }

    const referenceTokenSet = new Set(reference.split(' '));
    const sharedCount = transcriptTokens.filter((token) => referenceTokenSet.has(token)).length;
    const overlap = sharedCount / transcriptTokens.length;

    if (transcriptTokens.length >= 3 && overlap >= 0.8) {
        return true;
    }
    if (transcriptTokens.length === 2 && overlap === 1) {
        return true;
    }
    return false;
}

function stopTtsPlayback() {
    const echoReferenceBeforeStop = currentInterruptEchoReference();

    state.ttsState.playing = false;
    state.ttsState.bargeInActive = false;
    const stopBtn = document.getElementById('stopTtsBtn');
    if (stopBtn) stopBtn.style.display = 'none';

    state.pendingTtsSpeechFlush = false;
    state.pendingCommandTranscript = null;
    state.pendingCommandQueuedAt = 0;
    clearCommandFinalTranscript();
    state.wakeAckSuppressUntil = 0;
    state.wakeAckReferenceText = '';
    state.recentTtsStop.until = Date.now() + 2000;
    state.recentTtsStop.echoReferenceText = echoReferenceBeforeStop || '';
    state.ignoreResultsUntil = Date.now() + 400;

    _setTtsPollRate(_TTS_POLL_IDLE_MS);
    recoverVoiceStateAfterTtsStop();

    fetch(`${CONFIG.apiBase}/tts/stop`, { method: 'POST', headers: apiWriteHeaders() })
        .then(() => console.log('[TTS] Stopped'))
        .catch(e => console.error('[TTS] Stop error:', e));

    fetch(`${CONFIG.apiBase}/command/cancel`, { method: 'POST', headers: apiWriteHeaders() })
        .then(() => console.log('[Cancel] Command cancelled'))
        .catch(e => console.error('[Cancel] Error:', e));
}

const _TTS_POLL_IDLE_MS = 400;
const _TTS_POLL_ACTIVE_MS = 300;

function _applyTtsStatusSnapshot(snapshot = null) {
    const nextState = snapshot || {};
    const newPlaying = !!nextState.playing;
    if (!isRecentTtsStopActive() || !newPlaying) {
        state.ttsState.playing = newPlaying;
    }
    state.ttsState.currentRequestId = nextState.current_request_id || null;
    state.ttsState.currentText = nextState.current_text || '';
    state.ttsState.echoReferenceText = nextState.echo_reference_text || '';
    if (!isRecentTtsStopActive()) {
        state.ttsState.bargeInActive = !!nextState.barge_in_active;
    }
    const stopBtn = document.getElementById('stopTtsBtn');
    if (stopBtn) stopBtn.style.display = state.ttsState.playing ? 'inline-flex' : 'none';
    _updateHeaderStatus();
}

function isTtsPlaybackActive() {
    return !!state.ttsState.playing;
}

function currentTtsEchoReference() {
    const parts = [];
    if (state.ttsState.echoReferenceText) parts.push(state.ttsState.echoReferenceText);
    if (state.ttsState.currentText) parts.push(state.ttsState.currentText);
    if (_ttsSpokenBuffer) parts.push(_ttsSpokenBuffer);
    if (isWakeAckSuppressed()) parts.push(state.wakeAckReferenceText || WAKE_ACK_REFERENCE_TEXT);
    return parts.join(' ').trim();
}

function isRecentTtsStopActive() {
    return Date.now() < state.recentTtsStop.until;
}

function currentInterruptEchoReference() {
    return currentTtsEchoReference()
        || (isRecentTtsStopActive() ? state.recentTtsStop.echoReferenceText : '')
        || '';
}

function shouldHandleTtsInterruptNow() {
    return isTtsPlaybackActive() || !!state.ttsState.bargeInActive;
}

function shouldTreatAsTtsControlNow() {
    return shouldHandleTtsInterruptNow() || !!state.ttsState.currentText || !!_ttsSpokenBuffer;
}

function isWakeAckSuppressed() {
    return Date.now() < state.wakeAckSuppressUntil;
}

function getInterruptMonitorThreshold() {
    const sensitivity = Math.max(1, Math.min(10, Number(CONFIG.voiceSensitivity) || 5));
    return Math.max(0.014, 0.036 - ((sensitivity - 1) * 0.0025));
}

function getInterruptMonitorFrames() {
    const sensitivity = Math.max(1, Math.min(10, Number(CONFIG.voiceSensitivity) || 5));
    if (sensitivity >= 8) return 2;
    if (sensitivity >= 5) return 3;
    return 4;
}

async function ensureInterruptMicMonitor() {
    if (state.analyser && state.mediaStream && state.audioContext) {
        return true;
    }

    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: NON_DUCKING_MIC_CONSTRAINTS
        });

        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) {
            return false;
        }

        const audioContext = state.audioContext || new AudioCtx();
        const source = audioContext.createMediaStreamSource(stream);
        const analyser = audioContext.createAnalyser();
        analyser.fftSize = 1024;
        analyser.smoothingTimeConstant = 0.2;
        source.connect(analyser);

        state.audioContext = audioContext;
        state.mediaStream = stream;
        state.analyser = analyser;
        return true;
    } catch (error) {
        console.warn('[STT] Mic interrupt monitor unavailable:', error);
        return false;
    }
}

function stopInterruptSpeechMonitor() {
    if (_interruptMonitorTimer) {
        clearInterval(_interruptMonitorTimer);
        _interruptMonitorTimer = null;
    }
}

async function startInterruptSpeechMonitor() {
    stopInterruptSpeechMonitor();
    const ready = await ensureInterruptMicMonitor();
    if (!ready || !state.analyser) {
        return;
    }

    if (state.audioContext && state.audioContext.state === 'suspended') {
        try {
            await state.audioContext.resume();
        } catch (error) {
            console.warn('[STT] Could not resume audio context for interrupt monitor:', error);
        }
    }

    let consecutiveSpeechFrames = 0;
    const timeData = new Uint8Array(state.analyser.fftSize);

    _interruptMonitorTimer = setInterval(() => {
        if (!(state.fridayListening || state.listeningForCommand)) {
            consecutiveSpeechFrames = 0;
            return;
        }

        if (!(isTtsPlaybackActive() || state.ttsState.bargeInActive) || isRecentTtsStopActive()) {
            consecutiveSpeechFrames = 0;
            return;
        }

        state.analyser.getByteTimeDomainData(timeData);
        const speechThreshold = getInterruptMonitorThreshold();
        const requiredFrames = getInterruptMonitorFrames();

        let sum = 0;
        for (let i = 0; i < timeData.length; i += 1) {
            const normalized = (timeData[i] - 128) / 128;
            sum += normalized * normalized;
        }
        const rms = Math.sqrt(sum / timeData.length);

        if (rms >= speechThreshold) {
            consecutiveSpeechFrames += 1;
        } else {
            consecutiveSpeechFrames = 0;
        }

        if (consecutiveSpeechFrames >= requiredFrames) {
            consecutiveSpeechFrames = 0;
            console.log('[STT] Energy barge-in: voice detected during TTS - pausing to verify phrase');
            flashVoiceStatus('Listening...');
            state.ttsState.bargeInActive = true;
            requestTtsBargeIn(2500);
        }
    }, 60);
}

function resetRecognitionAfterTtsStop() {
    if (!(state.fridayListening || state.listeningForCommand) || !recognition || state.recognitionResetPending) {
        return;
    }

    state.recognitionResetPending = true;
    _resetPendingSince = Date.now();
    state.ignoreResultsUntil = Date.now() + 300;

    try {
        recognition.abort();
    } catch (e) {
        try {
            recognition.stop();
        } catch (_ignored) {
            state.recognitionResetPending = false;
        }
    }
}

function suppressPostTtsEcho(ms = 450) {
    state.pendingTtsSpeechFlush = false;
    clearCommandFinalTranscript();

    state.ignoreResultsUntil = Date.now() + ms;

    if (state.listeningForCommand) {
        flashVoiceStatus('Listening for next command...');
    } else if (state.fridayListening) {
        flashVoiceStatus('Say "Friday" to activate...');
    }
}

function ensureRecognitionActive() {
    if (!(state.fridayListening || state.listeningForCommand)) {
        return;
    }

    if (!recognition) {
        recognition = initSpeechRecognition();
        if (!recognition) {
            return;
        }
    }

    try {
        recognition.start();
    } catch (e) {
        const message = String(e?.message || '').toLowerCase();
        if (!message.includes('already started')) {
            console.log('[STT] Recovery start skipped:', e.message || e);
        }
    }
}

function recoverVoiceStateAfterTtsStop() {
    if (_voiceRecoveryTimer) {
        clearTimeout(_voiceRecoveryTimer);
    }

    _voiceRecoveryTimer = setTimeout(() => {
        if (isTtsPlaybackActive()) {
            return;
        }

        if (!isRecentTtsStopActive()) {
            state.recentTtsStop.echoReferenceText = '';
        }

        if (state.listeningForCommand) {
            flashVoiceStatus('Listening for next command...');
            showResponse('Speech stopped.');
            ensureRecognitionActive();
            return;
        }

        if (state.fridayListening) {
            flashVoiceStatus('Say "Friday" to activate...');
            showResponse('Speech stopped.');
            ensureRecognitionActive();
            return;
        }

        flashVoiceStatus('Click to start voice mode');
    }, 50);
}

async function requestTtsBargeIn(holdMs = 1200) {
    const now = Date.now();
    if (now - _lastBargeInAt < 250) {
        return;
    }
    _lastBargeInAt = now;
    activateTtsFastPoll();
    try {
        const res = await fetch(`${CONFIG.apiBase}/tts/barge-in`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ hold_ms: holdMs })
        });
        const data = await res.json();
        if (data.success) {
            _applyTtsStatusSnapshot(data);
        }
    } catch (e) {
        console.error('[TTS] Barge-in error:', e);
    }
}

async function _pollTtsOnce() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/tts/status`);
        const data = await res.json();
        const wasPlaying = isTtsPlaybackActive();
        const wasBargeIn = state.ttsState.bargeInActive;
        _applyTtsStatusSnapshot(data);
        if (wasBargeIn && !state.ttsState.bargeInActive && isTtsPlaybackActive()) {
            flashVoiceStatus('Speaking...');
        }
        if (wasPlaying && !isTtsPlaybackActive()) {
            _setTtsPollRate(_TTS_POLL_IDLE_MS);
            const queued = state.pendingCommandTranscript;
            const queuedAgeMs = state.pendingCommandQueuedAt ? Date.now() - state.pendingCommandQueuedAt : 0;
            state.pendingCommandTranscript = null;
            state.pendingCommandQueuedAt = 0;
            clearCommandFinalTranscript();
            if (state.pendingTtsSpeechFlush) {
                suppressPostTtsEcho(450);
            }
            if (queued && state.listeningForCommand && !isRecentTtsStopActive() && queuedAgeMs < 15000) {
                const echoRef = state.recentTtsStop.echoReferenceText || _ttsSpokenBuffer;
                if (echoRef && isProbableTtsEchoLocal(queued, echoRef)) {
                    console.log('[STT] Discarding queued command - identified as TTS echo:', queued);
                    suppressPostTtsEcho(350);
                } else {
                    console.log('[STT] Executing queued command after TTS:', queued);
                    setTimeout(() => {
                        flashVoiceStatus('Executing: ' + queued);
                        processVoiceCommand(queued);
                    }, 80);
                }
            }
        }
    } catch (e) { /* server busy */ }
}

function _setTtsPollRate(ms) {
    if (_ttsPollTimer) clearInterval(_ttsPollTimer);
    _ttsPollTimer = setInterval(_pollTtsOnce, ms);
}

function startTtsStatusPolling() {
    if (_ttsPollTimer) return;
    _ttsPollTimer = setInterval(_pollTtsOnce, _TTS_POLL_IDLE_MS);
}

function activateTtsFastPoll() {
    _setTtsPollRate(_TTS_POLL_ACTIVE_MS);
    _pollTtsOnce();
}

function stopTtsStatusPolling() {
    if (_ttsPollTimer) {
        clearInterval(_ttsPollTimer);
        _ttsPollTimer = null;
    }
}

async function normalizeVoiceText(text, mode, ttsReferenceText = '') {
    try {
        const res = await fetch(`${CONFIG.apiBase}/voice/normalize`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({
                text,
                mode,
                sensitivity: CONFIG.voiceSensitivity,
                tts_reference_text: ttsReferenceText
            })
        });
        return await res.json();
    } catch (error) {
        return { success: false, error: error.message };
    }
}
