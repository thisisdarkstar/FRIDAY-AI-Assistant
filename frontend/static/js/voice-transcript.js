/**
 * FRIDAY browser STT transcript buffering and visual activity helpers.
 */

function collectRecognitionTranscript(event) {
    const finalParts = [];
    const interimParts = [];
    const startIndex = Number.isInteger(event.resultIndex)
        ? event.resultIndex
        : Math.max(0, event.results.length - 1);

    for (let i = startIndex; i < event.results.length; i += 1) {
        const result = event.results[i];
        const text = result?.[0]?.transcript?.trim();
        if (!text) continue;

        if (result.isFinal) {
            finalParts.push(text);
        } else {
            interimParts.push(text);
        }
    }

    const finalTranscript = finalParts.join(' ').trim();
    const interimTranscript = interimParts.join(' ').trim();
    return {
        finalTranscript,
        interimTranscript,
        transcript: [finalTranscript, interimTranscript].filter(Boolean).join(' ').trim(),
        hasFinal: finalParts.length > 0,
        isFinal: finalParts.length > 0 && interimParts.length === 0
    };
}

function mergeTranscriptParts(existing, incoming) {
    const left = (existing || '').trim();
    const right = (incoming || '').trim();
    if (!left) return right;
    if (!right) return left;

    const leftLower = left.toLowerCase();
    const rightLower = right.toLowerCase();
    if (rightLower.startsWith(leftLower)) return right;
    if (leftLower.endsWith(rightLower)) return left;

    const leftTokens = left.split(/\s+/);
    const rightTokens = right.split(/\s+/);
    const maxOverlap = Math.min(leftTokens.length, rightTokens.length);
    for (let size = maxOverlap; size > 0; size -= 1) {
        const leftTail = leftTokens.slice(-size).join(' ').toLowerCase();
        const rightHead = rightTokens.slice(0, size).join(' ').toLowerCase();
        if (leftTail === rightHead) {
            return leftTokens.concat(rightTokens.slice(size)).join(' ');
        }
    }

    return `${left} ${right}`;
}

function appendCommandFinalTranscript(transcript) {
    _commandFinalTranscriptBuffer = mergeTranscriptParts(_commandFinalTranscriptBuffer, transcript);
    return _commandFinalTranscriptBuffer;
}

function previewCommandTranscript(interimTranscript = '') {
    return mergeTranscriptParts(_commandFinalTranscriptBuffer, interimTranscript);
}

function clearCommandFinalTranscript() {
    if (_commandFinalFlushTimer) {
        clearTimeout(_commandFinalFlushTimer);
        _commandFinalFlushTimer = null;
    }
    _commandFinalTranscriptBuffer = '';
}

function noteSttVisualActivity(kind = 'interim', transcript = '') {
    const now = Date.now();
    const textLength = (transcript || '').trim().length;
    const textBoost = Math.min(0.28, textLength / 180);
    const levelByKind = {
        start: 0.18,
        interim: 0.48,
        final: 0.9,
        wake: 1,
        processing: 0.72,
    };
    const nextActivity = Math.min(1, (levelByKind[kind] ?? 0.42) + textBoost);

    state.voiceVisual.activity = Math.max(state.voiceVisual.activity * 0.45, nextActivity);
    state.voiceVisual.lastActivityAt = now;
    if (kind === 'final' || kind === 'wake' || kind === 'processing') {
        state.voiceVisual.finalPulseUntil = now + 520;
    }
}

function getSttVisualActivity() {
    const lastActivityAt = state.voiceVisual.lastActivityAt || 0;
    if (!lastActivityAt) {
        return 0;
    }

    const age = Date.now() - lastActivityAt;
    const decay = Math.exp(-age / STT_VISUAL_DECAY_MS);
    const finalBoost = Date.now() < state.voiceVisual.finalPulseUntil ? 0.22 : 0;
    return Math.max(0, Math.min(1, state.voiceVisual.activity * decay + finalBoost));
}

function resetSttVisualActivity() {
    state.voiceVisual.activity = 0;
    state.voiceVisual.lastActivityAt = 0;
    state.voiceVisual.finalPulseUntil = 0;
}

function scheduleCommandFinalFlush(delayMs = COMMAND_FINAL_FLUSH_MS) {
    if (_commandFinalFlushTimer) {
        clearTimeout(_commandFinalFlushTimer);
    }

    _commandFinalFlushTimer = setTimeout(() => {
        _commandFinalFlushTimer = null;
        flushBufferedCommandTranscript();
    }, delayMs);
}

async function flushBufferedCommandTranscript() {
    const transcript = _commandFinalTranscriptBuffer.trim();
    _commandFinalTranscriptBuffer = '';
    if (!transcript || !state.listeningForCommand) {
        return;
    }

    if (isTtsPlaybackActive() || state.ttsState.bargeInActive) {
        state.pendingCommandTranscript = transcript;
        flashVoiceStatus('Queued - will run after I finish speaking...');
        return;
    }

    await processFinalCommandTranscript(transcript);
}

async function processFinalCommandTranscript(transcript) {
    const echoReferenceText = currentInterruptEchoReference();
    const normalized = await normalizeVoiceText(transcript, 'command', echoReferenceText);
    if (!normalized.success) {
        console.error('[JS] Normalize error:', normalized.error);
        return;
    }

    if (normalized.interrupt_detected) {
        if (shouldHandleTtsInterruptNow()) {
            console.log('>>> TTS INTERRUPT DETECTED (API) <<<');
            clearCommandFinalTranscript();
            flashVoiceStatus('Stopping speech...');
            stopTtsPlayback();
            return;
        }
        if (isRecentTtsStopActive() && !isTtsPlaybackActive()) {
            console.log('[STT] Ignoring duplicate backend interrupt after stop:', transcript);
            recoverVoiceStateAfterTtsStop();
            return;
        }
        console.log('[STT] Ignoring backend interrupt match with no active TTS:', transcript);
    }

    if (normalized.probable_tts_echo && (isTtsPlaybackActive() || isWakeAckSuppressed() || isRecentTtsStopActive())) {
        return;
    }

    if (
        !normalized.should_ignore &&
        (normalized.normalized_text.length > 2 || normalized.confirmation_response)
    ) {
        console.log('>>> SENDING COMMAND:', normalized.normalized_text);
        noteSttVisualActivity('processing', normalized.normalized_text);
        flashVoiceStatus('Processing...');
        processVoiceCommand(normalized.normalized_text);
        flashVoiceStatus('Listening for next command...');
        return;
    }

    if (normalized.should_ignore) {
        flashVoiceStatus('Heard: ' + transcript + '...');
    }
}
