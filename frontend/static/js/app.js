/**
 * FRIDAY Web Dashboard - JavaScript
 * Handles voice visualization, API calls, and UI interactions
 */

// ==================== Configuration ====================
const CONFIG = {
    apiBase: '/api',
    refreshInterval: 2000,
    voiceSensitivity: 5,
    maxHistoryItems: 50,
    voicePollingInterval: 500
};

// ==================== State ====================
let state = {
    isListening: false,
    isProcessing: false,
    voiceWave: null,
    audioContext: null,
    analyser: null,
    mediaStream: null,
    animationId: null,
    fridayListening: false,
    fridayTriggered: false,
    voicePollingInterval: null,
    listeningForCommand: false,  // Track command listening mode
    pendingCommandTranscript: null, // command heard while TTS was playing — execute after TTS ends
    wakeAckSuppressUntil: 0,
    ttsState: {
        playing: false,
        currentRequestId: null,
        currentText: '',
        echoReferenceText: '',
        bargeInActive: false,
    },
    recentTtsStop: {
        until: 0,
        echoReferenceText: '',
    },
    pendingTtsSpeechFlush: false,
    recognitionResetPending: false,
    ignoreResultsUntil: 0,
};

let recognition = null;
let _ttsPollTimer = null;
let isFridayWakeWord = false;
let _lastBargeInAt = 0;
let _voiceRecoveryTimer = null;
let _interruptMonitorTimer = null;

const TTS_INTERRUPT_PHRASES = new Set([
    'stop',
    'stop please',
    'stop now',
    'stop right now',
    'stop it',
    'just stop',
    'stop talking',
    'stop speaking',
    'stop reading',
    'stop reading this',
    'stop reading that',
    'dont read this',
    'dont read that',
    'dont say this',
    'dont say that',
    'quiet',
    'quit',
    'quite',
    'quiet please',
    'be quiet',
    'be quiet please',
    'shut up',
    'silence',
    'pause',
    'shh',
    'enough',
    'thats enough',
    'that is enough'
]);

const PROBABLE_INTERRUPT_STEMS = [
    'sto',
    'stop',
    'qui',
    'quiet',
    'quite',
    'be qui',
    'be quiet',
    'shut',
    'sil',
    'pau',
    'enou',
    'enough',
    'thats en',
    'that is en',
    'shh'
];

const WAKE_ACK_REFERENCE_TEXT = "I'm back, Boss.";

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
    console.log('[JS] DOM loaded, initializing...');
    initUI();
    initEventListeners();
    startSystemPolling();
    
    // Load history and screenshots
    loadHistory();
    loadScreenshots();
    
    // Clear history button
    document.getElementById('clearHistory')?.addEventListener('click', clearHistory);
    
    loadVoiceCatalog();
    loadSettings();  // Load LLM settings
    startTtsStatusPolling();  // Always poll so Stop button shows for text commands too
    console.log('[JS] Initialization complete');
});

// Also ensure screenshots load on window load (fallback)
window.addEventListener('load', () => {
    loadScreenshots();
});

// Load settings from backend
async function loadSettings() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`);
        const data = await res.json();
        
        const endpointInput = document.getElementById('apiEndpoint');
        const modelSelect = document.getElementById('modelSelect');
        const currentModelDiv = document.getElementById('currentModel');
        
        if (endpointInput && data.api_endpoint) endpointInput.value = data.api_endpoint;
        if (currentModelDiv && data.model_name) currentModelDiv.textContent = `Current: ${data.model_name}`;
        
        // Load models from LM Studio
        await loadModels();
        
        // Set selected model
        if (modelSelect && data.model_name) modelSelect.value = data.model_name;
        
        console.log('[JS] Settings loaded:', data);
    } catch(e) {
        console.error('[JS] Load settings error:', e);
    }
}

// Load models from endpoint
async function loadModels() {
    const endpointInput = document.getElementById('apiEndpoint');
    const modelSelect = document.getElementById('modelSelect');
    
    if (!endpointInput || !modelSelect) return;
    
    modelSelect.innerHTML = '<option value="">Loading models...</option>';
    
    try {
        const modelsRes = await fetch(`${endpointInput.value}/models`);
        const modelsData = await modelsRes.json();
        
        modelSelect.innerHTML = '';
        
        if (modelsData.data && modelsData.data.length > 0) {
            modelsData.data.forEach(m => {
                const option = document.createElement('option');
                option.value = m.id;
                option.textContent = m.id;
                modelSelect.appendChild(option);
            });
        } else {
            modelSelect.innerHTML = '<option value="">No models found</option>';
        }
    } catch(e) {
        console.log('[JS] Could not fetch models:', e);
        modelSelect.innerHTML = '<option value="">Enter endpoint and refresh</option>';
    }
}

// Save settings
async function saveSettings() {
    const endpointInput = document.getElementById('apiEndpoint');
    const modelSelect = document.getElementById('modelSelect');
    
    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                api_endpoint: endpointInput?.value || '',
                model_name: modelSelect?.value || ''
            })
        });
        
        const data = await res.json();
        if (data.success) {
            console.log('[JS] Settings saved');
            alert('Settings saved! Restart required for changes to take effect.');
        }
    } catch(e) {
        console.error('[JS] Save settings error:', e);
    }
}

async function loadVoiceCatalog() {
    const voiceSelect = document.getElementById('voiceSelect');
    if (!voiceSelect) {
        return;
    }

    try {
        const res = await fetch(`${CONFIG.apiBase}/voices`);
        const data = await res.json();
        if (!data.success || !Array.isArray(data.voices)) {
            throw new Error(data.error || 'No voices available');
        }

        voiceSelect.innerHTML = '';
        data.voices.forEach((voice, index) => {
            const option = document.createElement('option');
            option.value = voice.voice_id;
            option.textContent = voice.label;
            if (index === 0) option.selected = true;
            voiceSelect.appendChild(option);
        });

        voiceSelect.addEventListener('change', () => {
            console.log('Voice changed to:', voiceSelect.value);
            localStorage.setItem('friday_voice', voiceSelect.value);
        });

        const testVoiceBtn = document.getElementById('testVoiceBtn');
        if (testVoiceBtn) {
            testVoiceBtn.addEventListener('click', () => {
                const testText = 'Hello, this is a test of the selected voice.';
                speakText(testText);
            });
        }

        const savedVoice = localStorage.getItem('friday_voice');
        if (savedVoice && data.voices.some(v => v.voice_id === savedVoice)) {
            voiceSelect.value = savedVoice;
        }
    } catch (error) {
        console.error('[JS] Voice catalog error:', error);
        voiceSelect.innerHTML = '<option value="friday">FRIDAY Local</option>';
    }
}

// ==================== UI Initialization ====================
function initUI() {
    const canvas = document.getElementById('voiceCanvas');
    if (canvas) {
        resizeCanvas(canvas);
        window.addEventListener('resize', () => resizeCanvas(canvas));
    }
}

function resizeCanvas(canvas) {
    const rect = canvas.parentElement.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = 100;
}

// ==================== Event Listeners ====================
function initEventListeners() {
    // Stop TTS button — always visible while TTS is playing, click or voice "stop"
    const stopTtsBtn = document.getElementById('stopTtsBtn');
    if (stopTtsBtn) {
        stopTtsBtn.addEventListener('click', async (e) => {
            e.stopPropagation(); // don't toggle voice mode
            await stopTtsPlayback();
            stopTtsBtn.style.display = 'none';
        });
    }

    // Voice section click
    const voiceSection = document.querySelector('.voice-section');
    if (voiceSection) {
        voiceSection.addEventListener('click', function() {
            console.log('Voice section clicked');
            toggleFridayVoice();
        });
    }
    
    // Settings button event
    document.getElementById('settingsBtn')?.addEventListener('click', () => {
        document.getElementById('settingsModal')?.classList.add('active');
    });
    
    // Close settings
    document.getElementById('closeSettings')?.addEventListener('click', () => {
        document.getElementById('settingsModal')?.classList.remove('active');
    });
    
    // Save LLM settings
    document.getElementById('saveLlmSettings')?.addEventListener('click', saveSettings);
    
    // Refresh models button
    document.getElementById('refreshModels')?.addEventListener('click', () => {
        loadModels();
    });
    
    // Update sensitivity display
    document.getElementById('voiceSensitivity')?.addEventListener('input', (e) => {
        const val = document.getElementById('sensitivityValue');
        CONFIG.voiceSensitivity = parseInt(e.target.value, 10);
        if (val) val.textContent = e.target.value;
    });
    const commandInput = document.getElementById('commandInput');
    commandInput?.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendCommand();
    });
    
    // Send button
    document.getElementById('sendBtn')?.addEventListener('click', sendCommand);
    
    // Quick action buttons
    document.querySelectorAll('.action-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const action = btn.dataset.action;
            console.log('Quick action:', action);
            try {
                const res = await fetch(`/api/action/${action}`);
                const data = await res.json();
                if (data.success) {
                    showResponse(`Action ${action} completed`);
                } else {
                    showResponse(`Action ${action} failed: ${data.error}`);
                }
            } catch (err) {
                console.error('Quick action error:', err);
            }
        });
    });
    
    // Volume slider
    const volumeSlider = document.getElementById('volumeSlider');
    volumeSlider?.addEventListener('input', debounce(() => setVolume(volumeSlider.value), 200));
    volumeSlider?.addEventListener('change', () => setVolume(volumeSlider.value, true));
    
    // Brightness slider
    const brightnessSlider = document.getElementById('brightnessSlider');
    brightnessSlider?.addEventListener('input', debounce(() => setBrightness(brightnessSlider.value), 200));
    brightnessSlider?.addEventListener('change', () => setBrightness(brightnessSlider.value, true));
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
    rec.lang = 'en-US';
    
    rec.onresult = async (event) => {
        if (Date.now() < state.ignoreResultsUntil) {
            return;
        }

        const result = event.results[event.results.length - 1];
        const transcript = result[0].transcript.trim();
        const mode = state.listeningForCommand ? 'command' : 'wake';
        const ttsActive = isTtsPlaybackActive();
        const recentStopActive = isRecentTtsStopActive();
        const echoReferenceText = currentInterruptEchoReference();
        
        console.log(
            '--- onresult --- isFinal:',
            result.isFinal,
            '| transcript:',
            transcript,
            '| listeningForCommand:',
            state.listeningForCommand,
            '| ttsActive:',
            ttsActive,
            '| recentStopActive:',
            recentStopActive
        );
        
        // Stop phrases fire immediately regardless of poll state.
        // Calling /api/tts/stop when nothing is playing is harmless.
        if (isTtsInterruptPhrase(transcript)) {
            if (recentStopActive) {
                // Duplicate echo of the stop word itself — ignore cleanly.
                console.log('[STT] Duplicate stop phrase after recent stop, ignoring:', transcript);
                recoverVoiceStateAfterTtsStop();
                return;
            }
            console.log('>>> TTS INTERRUPT (local) <<<');
            state.pendingCommandTranscript = null; // discard any queued command
            flashVoiceStatus('Stopping speech...');
            await stopTtsPlayback();
            return;
        }

        if (ttsActive || state.ttsState.bargeInActive) {
            if (isProbableTtsEchoLocal(transcript, echoReferenceText)) {
                return;
            }
            // Partial stop-word stem during TTS → stop immediately.
            if (isProbableInterruptStem(transcript)) {
                console.log('>>> TTS INTERRUPT STEM DETECTED <<<');
                state.pendingCommandTranscript = null;
                flashVoiceStatus('Stopping speech...');
                await stopTtsPlayback();
                return;
            }
            // Non-interrupt final result during TTS → queue for after TTS ends.
            if (result.isFinal && transcript.length > 2 && state.listeningForCommand) {
                state.pendingCommandTranscript = transcript;
                flashVoiceStatus('Queued — will run after I finish speaking...');
                console.log('[STT] Queued command during TTS:', transcript);
            } else if (transcript.length > 0) {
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
            state.pendingTtsSpeechFlush = false;
            resetRecognitionAfterTtsStop();
            return;
        }

        if (!result.isFinal) {
            if (state.listeningForCommand && transcript.length > 0 && !isWakeAckSuppressed()) {
                flashVoiceStatus('Heard: ' + transcript + '...');
            }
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
                await stopTtsPlayback();
                return;
            }
            if (recentStopActive) {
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
            state.listeningForCommand = true;
            state.wakeAckSuppressUntil = Date.now() + 2200;

            flashVoiceStatus('Wake word detected!');
            speakText("I'm back, Boss.", { wakeAck: true, suppressMs: 2200 });

            setTimeout(() => {
                flashVoiceStatus('Listening for command...');
                console.log('Ready for command - speak now!');
            }, 2200);
            return;
        }

        if (state.listeningForCommand && !normalized.should_ignore && normalized.normalized_text.length > 2) {
            console.log('>>> SENDING COMMAND:', normalized.normalized_text);
            flashVoiceStatus('Processing...');
            processVoiceCommand(normalized.normalized_text);
            flashVoiceStatus('Say next command or say Friday to leave...');
            return;
        }

        if (state.listeningForCommand && normalized.should_ignore) {
            flashVoiceStatus('Heard: ' + transcript + '...');
        }
    };
    
    rec.onend = () => {
        console.log('Recognition ended, fridayListening:', state.fridayListening, 'listeningForCommand:', state.listeningForCommand);

        // Auto-restart if still in listening mode OR command mode
        if (state.fridayListening || state.listeningForCommand) {
            console.log('Auto-restarting...');
            setTimeout(() => {
                try {
                    recognition?.start();
                } catch(e) {
                    console.log('Restart error:', e.message);
                } finally {
                    state.recognitionResetPending = false;
                }
            }, state.recognitionResetPending ? 120 : 300);
        } else {
            state.recognitionResetPending = false;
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
        _applyTtsStatusSnapshot();
        isFridayWakeWord = false;

        if (recognition) {
            try {
                recognition.stop();
            } catch(e) {}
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

        recognition = initSpeechRecognition();

        if (!recognition) {
            statusText.textContent = 'Speech recognition not supported';
            state.fridayListening = false;
            return;
        }

        try {
            recognition.start();
            startInterruptSpeechMonitor();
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
    try {
        console.log('processVoiceCommand:', text);
        if (isTtsInterruptPhrase(text) && shouldHandleTtsInterruptNow()) {
            await stopTtsPlayback();
            showResponse('Stopping speech...');
            flashVoiceStatus('Speech stopped.');
            return;
        }
        showResponse('Processing: ' + text);
        addToHistory(text, 'Processing...');
        activateTtsFastPoll();

        const res = await fetch(`${CONFIG.apiBase}/voice/process`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ transcription: text, sensitivity: CONFIG.voiceSensitivity })
        });
        
        const data = await res.json();
        
        if (data.success) {
            if (data.ignored) {
                flashVoiceStatus('Didn\'t catch a command');
                return;
            }
            if (data.interrupted_tts) {
                showResponse(data.response || 'Stopping speech...');
                flashVoiceStatus('Speech stopped.');
                return;
            }
            showResponse(data.response);
            addToHistory(text, data.response);
            
            // Handle FRIDAY_SLEEP - restart listening for trigger word
            if (data.response && data.response.includes('FRIDAY_SLEEP')) {
                flashVoiceStatus('FRIDAY going to sleep...');
                // Stop listening
                if (recognition) {
                    try { recognition.stop(); } catch(e) {}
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

function speakText(text, options = {}) {
    const { wakeAck = false, suppressMs = 0 } = options;
    console.log('Speaking:', text.substring(0, 50));
    
    // Get selected voice from dropdown
    const voiceSelect = document.getElementById('voiceSelect');
    const voiceId = voiceSelect ? voiceSelect.value : 'friday';
    console.log('[TTS] Using voice:', voiceId);

    const estimatedDuration = Math.max(1500, text.length * 80 + 1000);
    if (wakeAck) {
        state.wakeAckSuppressUntil = Date.now() + Math.max(suppressMs || 0, estimatedDuration);
    }
    activateTtsFastPoll();
    
    fetch(`${CONFIG.apiBase}/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: text, voice: voiceId })
    })
    .then(r => {
        if (!r.ok) throw new Error('TTS failed');
        console.log('[TTS] Playback requested');
    })
    .catch(e => {
        console.error('[TTS] Error:', e);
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
    if (TTS_INTERRUPT_PHRASES.has(candidate)) return true;

    const interruptObjects = new Set([
        'reading',
        'reading this',
        'reading that',
        'talking',
        'speaking',
        'voice',
        'the voice',
        'tts',
        'this',
        'that'
    ]);

    for (const prefix of ['stop', 'quiet', 'pause', 'silence', 'shh']) {
        if (candidate === prefix) return true;
        if (candidate.startsWith(prefix + ' ')) {
            const remainder = candidate.slice(prefix.length).trim();
            if (interruptObjects.has(remainder)) return true;
        }
    }
    return false;
}

function isProbableInterruptStem(text) {
    const candidate = extractInterruptCandidate(text);
    if (!candidate || TTS_INTERRUPT_PHRASES.has(candidate)) {
        return false;
    }
    if (candidate.length < 3) {
        return false;
    }
    if (!PROBABLE_INTERRUPT_STEMS.some((stem) => candidate.startsWith(stem))) {
        return false;
    }
    return Array.from(TTS_INTERRUPT_PHRASES).some((phrase) => phrase.startsWith(candidate));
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

async function stopTtsPlayback(options = {}) {
    try {
        const { resetRecognition = true } = options;
        const echoReferenceBeforeStop = currentInterruptEchoReference();
        await fetch(`${CONFIG.apiBase}/tts/stop`, { method: 'POST' });
        console.log('[TTS] Stopped');
        state.pendingTtsSpeechFlush = false;
        state.pendingCommandTranscript = null;
        state.wakeAckSuppressUntil = 0;
        state.recentTtsStop.until = Date.now() + 1200;
        state.recentTtsStop.echoReferenceText = echoReferenceBeforeStop || '';
        _applyTtsStatusSnapshot();
        _setTtsPollRate(_TTS_POLL_IDLE_MS);
        if (resetRecognition) {
            resetRecognitionAfterTtsStop();
        }
        recoverVoiceStateAfterTtsStop();
    } catch (e) {
        console.error('[TTS] Stop error:', e);
    }
}

// ==================== TTS ↔ STT coordination ====================
// Poll TTS status so onresult knows whether TTS is active.
// STT stays running the whole time — we only filter what gets processed.
//
// Adaptive rate: idle = 1500 ms (low overhead), active = 150 ms (responsive).
// Fast mode is entered whenever a command is dispatched and exits automatically
// once TTS finishes.

const _TTS_POLL_IDLE_MS  = 1500;
const _TTS_POLL_ACTIVE_MS = 150;

function _applyTtsStatusSnapshot(snapshot = null) {
    const nextState = snapshot || {};
    state.ttsState.playing = !!nextState.playing;
    state.ttsState.currentRequestId = nextState.current_request_id || null;
    state.ttsState.currentText = nextState.current_text || '';
    state.ttsState.echoReferenceText = nextState.echo_reference_text || '';
    state.ttsState.bargeInActive = !!nextState.barge_in_active;
    const stopBtn = document.getElementById('stopTtsBtn');
    if (stopBtn) stopBtn.style.display = state.ttsState.playing ? 'inline-flex' : 'none';
}

function isTtsPlaybackActive() {
    return !!state.ttsState.playing;
}

function currentTtsEchoReference() {
    return state.ttsState.echoReferenceText
        || state.ttsState.currentText
        || (isWakeAckSuppressed() ? WAKE_ACK_REFERENCE_TEXT : '');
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
            audio: {
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true,
                channelCount: 1,
            }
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
            // Energy-only detection is intentionally passive.
            // We only stop TTS when the recognizer hears an actual stop phrase
            // or a stop-like stem, so unrelated speech does not interrupt.
        }
    }, 60);
}

function resetRecognitionAfterTtsStop() {
    if (!(state.fridayListening || state.listeningForCommand) || !recognition || state.recognitionResetPending) {
        return;
    }

    state.recognitionResetPending = true;
    state.ignoreResultsUntil = Date.now() + 400;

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
    }, 120);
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
            headers: { 'Content-Type': 'application/json' },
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
        _applyTtsStatusSnapshot(data);
        if (wasPlaying && !isTtsPlaybackActive()) {
            _setTtsPollRate(_TTS_POLL_IDLE_MS);
            const queued = state.pendingCommandTranscript;
            state.pendingCommandTranscript = null;
            if (state.pendingTtsSpeechFlush) {
                state.pendingTtsSpeechFlush = false;
                resetRecognitionAfterTtsStop();
            }
            if (queued && state.listeningForCommand) {
                // Small delay so the TTS echo fully clears before we process.
                console.log('[STT] Executing queued command after TTS:', queued);
                setTimeout(() => {
                    flashVoiceStatus('Executing: ' + queued);
                    processVoiceCommand(queued);
                }, 350);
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

/** Call this right after dispatching a command so the stop button appears quickly. */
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
            headers: { 'Content-Type': 'application/json' },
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

function flashVoiceStatus(text) {
    const voiceStatus = document.getElementById('voiceStatus');
    const statusText = voiceStatus?.querySelector('.status-text');
    if (statusText) statusText.textContent = text;
}

// ==================== Voice Wave Visualization ====================
function drawIdleVoiceWave() {
    const canvas = document.getElementById('voiceCanvas');
    const ctx = canvas?.getContext('2d');
    if (!ctx || !canvas) return;
    
    if (state.animationId) cancelAnimationFrame(state.animationId);
    
    function animate() {
        if (!state.fridayListening) return;
        
        const width = canvas.width;
        const height = canvas.height;
        const time = Date.now() / 1000;
        
        ctx.fillStyle = '#1a1a2e';
        ctx.fillRect(0, 0, width, height);
        
        ctx.strokeStyle = '#00d4ff';
        ctx.lineWidth = 2;
        ctx.beginPath();
        
        for (let x = 0; x < width; x++) {
            const y = height/2 + Math.sin(x * 0.05 + time * 3) * 20;
            if (x === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }
        
        ctx.stroke();
        state.animationId = requestAnimationFrame(animate);
    }
    
    animate();
}

// ==================== System Status ====================
function startSystemPolling() {
    updateSystemStatus();
    setInterval(updateSystemStatus, CONFIG.refreshInterval);
}

function updateSystemStatus() {
    fetch('/api/system')
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                document.getElementById('volumeSlider').value = data.volume;
                document.getElementById('volumeValue').textContent = data.volume + '%';
                document.getElementById('brightnessSlider').value = data.brightness;
                document.getElementById('brightnessValue').textContent = data.brightness + '%';
                document.getElementById('cpuBar').style.width = data.cpu + '%';
                document.getElementById('cpuValue').textContent = Math.round(data.cpu) + '%';
                document.getElementById('ramBar').style.width = data.ram + '%';
                document.getElementById('ramValue').textContent = Math.round(data.ram) + '%';
                document.getElementById('batteryBar').style.width = data.battery + '%';
                document.getElementById('batteryValue').textContent = data.battery + '%';
            }
        })
        .catch(err => console.error('System status error:', err));
}

// ==================== Command Handling ====================
async function sendCommand() {
    const input = document.getElementById('commandInput');
    const text = input?.value.trim();
    if (!text) return;
    
    input.value = '';
    await processCommand(text);
}

async function processCommand(text) {
    // Check for stop command - stop TTS first
    if (isTtsInterruptPhrase(text) && shouldHandleTtsInterruptNow()) {
        await stopTtsPlayback();
        showResponse('Stopping...');
        return;
    }
    
    showResponse('Processing: ' + text);
    addToHistory(text, 'Processing...');
    activateTtsFastPoll();

    try {
        const res = await fetch(`${CONFIG.apiBase}/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: text })
        });
        
        const data = await res.json();
        
        if (data.success) {
            showResponse(data.response);
            addToHistory(text, data.response);
        } else {
            showResponse(data.error || 'Failed');
            addToHistory(text, data.error || 'Failed');
        }
    } catch (err) {
        console.error('Command error:', err);
        showResponse('Error: ' + err.message);
    }
}

function showResponse(text) {
    const responseEl = document.getElementById('responseText');
    if (responseEl) responseEl.textContent = text;
}

function addToHistory(query, response) {
    let history = JSON.parse(localStorage.getItem('friday_history') || '[]');
    history.unshift({ query, response, time: Date.now() });
    history = history.slice(0, CONFIG.maxHistoryItems);
    localStorage.setItem('friday_history', JSON.stringify(history));
    renderHistory();
}

function loadHistory() {
    renderHistory();
}

function clearHistory() {
    if (!confirm('Clear all command history?')) return;
    localStorage.removeItem('friday_history');
    renderHistory();
}

function renderHistory() {
    const history = JSON.parse(localStorage.getItem('friday_history') || '[]');
    const container = document.getElementById('historyList');
    if (!container) return;
    
    container.innerHTML = history.map(item => `
        <div class="history-item">
            <div class="history-query">${escapeHtml(item.query)}</div>
            <div class="history-response">${escapeHtml(item.response)}</div>
        </div>
    `).join('');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ==================== Quick Actions ====================
async function setVolume(level, persist = false) {
    try {
        await fetch(`${CONFIG.apiBase}/volume`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ level: parseInt(level) })
        });
    } catch (err) {
        console.error('Volume error:', err);
    }
}

async function setBrightness(level, persist = false) {
    try {
        await fetch(`${CONFIG.apiBase}/brightness`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ level: parseInt(level) })
        });
    } catch (err) {
        console.error('Brightness error:', err);
    }
}

// ==================== Utilities ====================
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        setTimeout(() => func.apply(this, args), wait);
    };
}

// ==================== Screenshots Gallery ====================
async function loadScreenshots() {
    try {
        console.log('[Screenshots] Fetching...');
        const res = await fetch('/api/screenshots');
        const data = await res.json();
        console.log('[Screenshots] Response:', data);
        
        const grid = document.getElementById('screenshotsGrid');
        
        if (!data.success || !data.files || data.files.length === 0) {
            grid.innerHTML = '<p class="empty-screenshots">No screenshots yet</p>';
            return;
        }
        
        // Load all screenshots with thumbnails
        const screenshotItems = await Promise.all(data.files.map(async (s) => {
            try {
                const thumbRes = await fetch(`/api/screenshots/${s.index}/thumbnail`);
                const thumbData = await thumbRes.json();
                return { ...s, thumbnail: thumbData.success ? thumbData.data : null };
            } catch {
                return { ...s, thumbnail: null };
            }
        }));
        
        grid.innerHTML = screenshotItems.map(s => `
            <div class="screenshot-item" data-index="${s.index}">
                <span class="screenshot-index">#${s.index}</span>
                <div class="screenshot-thumb">
                    ${s.thumbnail 
                        ? `<img src="${s.thumbnail}" alt="${s.name}">` 
                        : '<span class="thumb-placeholder">📷</span>'}
                </div>
                <div class="screenshot-name">${s.name}</div>
                <div class="screenshot-actions">
                    <button class="open-btn" onclick="openScreenshot(${s.index})">Open</button>
                    <button class="delete-btn" onclick="deleteScreenshot(${s.index})">Del</button>
                </div>
            </div>
        `).join('');
    } catch (err) {
        console.error('[Screenshots] Load error:', err);
        const grid = document.getElementById('screenshotsGrid');
        if (grid) grid.innerHTML = '<p class="empty-screenshots">Error loading screenshots</p>';
    }
}

async function openScreenshot(index) {
    try {
        await fetch(`/api/screenshots/${index}/open`, { method: 'POST' });
    } catch (err) {
        console.error('Open screenshot error:', err);
    }
}

async function deleteScreenshot(index) {
    try {
        await fetch(`/api/screenshots/${index}/delete`, { method: 'POST' });
        loadScreenshots();
    } catch (err) {
        console.error('Delete screenshot error:', err);
    }
}

async function deleteAllScreenshots() {
    if (!confirm('Delete all screenshots?')) return;
    try {
        await fetch('/api/screenshots/delete_all', { method: 'POST' });
        loadScreenshots();
    } catch (err) {
        console.error('Delete all screenshots error:', err);
    }
}

// Initialize screenshots on load
document.addEventListener('DOMContentLoaded', () => {
    loadScreenshots();
    
    const refreshBtn = document.getElementById('refreshScreenshots');
    if (refreshBtn) refreshBtn.addEventListener('click', loadScreenshots);
    
    const deleteAllBtn = document.getElementById('deleteAllScreenshots');
    if (deleteAllBtn) deleteAllBtn.addEventListener('click', deleteAllScreenshots);
});
