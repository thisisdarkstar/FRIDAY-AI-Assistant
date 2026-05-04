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
    voicePollingInterval: 500,
    primeMicCapture: false,
    enableEnergyBargeIn: false
};

const DASHBOARD_WRITE_TOKEN = document.querySelector('meta[name="friday-write-token"]')?.content || '';

function apiWriteHeaders(extra = {}) {
    const headers = { ...extra };
    if (DASHBOARD_WRITE_TOKEN) {
        headers['X-Friday-Write-Token'] = DASHBOARD_WRITE_TOKEN;
    }
    return headers;
}

function apiJsonHeaders(extra = {}) {
    return apiWriteHeaders({ 'Content-Type': 'application/json', ...extra });
}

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
    pendingCommandQueuedAt: 0,
    wakeAckSuppressUntil: 0,
    wakeAckReferenceText: '',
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
    voiceVisual: {
        activity: 0,
        lastActivityAt: 0,
        finalPulseUntil: 0,
    },
};

let recognition = null;
let _ttsPollTimer = null;
let isFridayWakeWord = false;
let _lastBargeInAt = 0;
let _voiceRecoveryTimer = null;
let _interruptMonitorTimer = null;
let _sttWatchdogTimer = null;
let _sttRestartTimer = null;
let _sttRestartAttempts = 0;
let _sttLastActivityAt = Date.now();
let _resetPendingSince = 0;
let _commandFinalTranscriptBuffer = '';
let _commandFinalFlushTimer = null;

// Rolling buffer of recently spoken TTS text — used for echo suppression across chunks.
let _ttsSpokenBuffer = '';
let _ttsSpokenBufferClearTimer = null;

const STT_RESTART_BASE_MS = 200;
const STT_RESTART_MAX_MS = 2000;
const STT_WATCHDOG_INTERVAL_MS = 2000;
const STT_STALE_MS = 5000;
const STT_RESET_PENDING_MAX_MS = 2500;
const COMMAND_FINAL_FLUSH_MS = 700;
const STT_VISUAL_DECAY_MS = 720;
const NON_DUCKING_MIC_CONSTRAINTS = {
    echoCancellation: false,
    noiseSuppression: false,
    autoGainControl: false,
    suppressLocalAudioPlayback: false,
    channelCount: 1,
};

const DEFAULT_TTS_INTERRUPT_PHRASES = [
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
];

const DEFAULT_INTERRUPT_STOP_OBJECTS = [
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
];

const DEFAULT_INTERRUPT_ACTION_PREFIXES = ['stop', 'quiet', 'pause', 'silence', 'shh'];

const DEFAULT_PROBABLE_INTERRUPT_STEMS = [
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

let voicePhrasePolicy = {
    ttsInterruptPhrases: new Set(DEFAULT_TTS_INTERRUPT_PHRASES),
    interruptStopObjects: new Set(DEFAULT_INTERRUPT_STOP_OBJECTS),
    interruptActionPrefixes: DEFAULT_INTERRUPT_ACTION_PREFIXES.slice(),
    probableInterruptStems: DEFAULT_PROBABLE_INTERRUPT_STEMS.slice()
};

const WAKE_ACK_REFERENCE_TEXT = "I'm back, Boss.";
const WAKE_ACK_PHRASES = [
    "I'm back, Boss.",
    "Ready, Boss.",
    "I'm here, Boss.",
    "Listening, Boss.",
    "Online, Boss.",
    "Go ahead, Boss.",
    "At your service, Boss."
];
let _lastWakeAckPhrase = '';

function isVoiceModeActive() {
    return state.fridayListening || state.listeningForCommand;
}

function noteSttActivity() {
    _sttLastActivityAt = Date.now();
}

function pickWakeAckPhrase() {
    const options = WAKE_ACK_PHRASES.filter((phrase) => phrase !== _lastWakeAckPhrase);
    const pool = options.length ? options : WAKE_ACK_PHRASES;
    const phrase = pool[Math.floor(Math.random() * pool.length)] || WAKE_ACK_REFERENCE_TEXT;
    _lastWakeAckPhrase = phrase;
    return phrase;
}

async function logClientEvent(level, event, details = {}) {
    try {
        await fetch(`${CONFIG.apiBase}/client-log`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ level, event, details })
        });
    } catch (_) {
        // Browser diagnostics must never interfere with the voice loop.
    }
}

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

        logClientEvent('warning', 'stt_watchdog_stale', {
            age_ms: ageMs,
            fridayListening: state.fridayListening,
            listeningForCommand: state.listeningForCommand
        });
        noteSttActivity();
        scheduleRecognitionRestart('watchdog_stale', { recreate: true, immediate: true });
    }, STT_WATCHDOG_INTERVAL_MS);
}

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
    console.log('[JS] DOM loaded, initializing...');
    initUI();
    initEventListeners();
    initActivityTabs();
    startSystemPolling();

    // Load backend-backed daily context
    loadHistory();
    loadArtifacts();
    loadScreenshots();

    // Clear history button
    document.getElementById('clearHistory')?.addEventListener('click', clearHistory);
    document.getElementById('refreshArtifacts')?.addEventListener('click', loadArtifacts);

    loadVoiceCatalog();
    loadSettings();  // Load LLM settings
    startTtsStatusPolling();  // Always poll so Stop button shows for text commands too
    startSttWatchdog();
    loadHealthStatus();
    setInterval(loadHealthStatus, 30000);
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
        const apiKeyInput = document.getElementById('apiKey');
        const modelSelect = document.getElementById('modelSelect');
        const codingModelSelect = document.getElementById('codingModelSelect');
        const currentModelDiv = document.getElementById('currentModel');
        const currentCodingModelDiv = document.getElementById('currentCodingModel');

        if (endpointInput && data.api_endpoint) endpointInput.value = data.api_endpoint;
        if (apiKeyInput && data.api_key) apiKeyInput.value = data.api_key;
        if (currentModelDiv && data.model_name) currentModelDiv.textContent = `Current: ${data.model_name}`;
        if (currentCodingModelDiv && data.coding_model) currentCodingModelDiv.textContent = `Current: ${data.coding_model}`;

        // Fetch models list then set saved selections
        await loadModels();

        if (modelSelect && data.model_name) modelSelect.value = data.model_name;
        if (codingModelSelect && data.coding_model) codingModelSelect.value = data.coding_model;

        console.log('[JS] Settings loaded:', data);
    } catch (e) {
        console.error('[JS] Load settings error:', e);
    }
}

// Fetch models from endpoint and populate both dropdowns
async function loadModels() {
    const endpointInput = document.getElementById('apiEndpoint');
    const apiKeyInput = document.getElementById('apiKey');
    const modelSelect = document.getElementById('modelSelect');
    const codingModelSelect = document.getElementById('codingModelSelect');

    if (!endpointInput || !modelSelect || !codingModelSelect) return;

    const loadingOption = '<option value="">Fetching models...</option>';
    modelSelect.innerHTML = loadingOption;
    codingModelSelect.innerHTML = loadingOption;

    try {
        const baseUrl = endpointInput.value.replace(/\/$/, '');
        const headers = {};
        if (apiKeyInput?.value) {
            headers['X-LLM-API-Key'] = apiKeyInput.value;
        }
        const modelsRes = await fetch(`${CONFIG.apiBase}/models?url=${encodeURIComponent(baseUrl)}`, { headers });
        const modelsData = await modelsRes.json();

        const models = (modelsData.data && modelsData.data.length > 0)
            ? modelsData.data
            : [];

        if (models.length === 0) {
            modelSelect.innerHTML = '<option value="">No models found</option>';
            codingModelSelect.innerHTML = '<option value="">No models found</option>';
            return;
        }

        modelSelect.innerHTML = '';
        codingModelSelect.innerHTML = '';

        models.forEach(m => {
            const makOpt = () => {
                const opt = document.createElement('option');
                opt.value = m.id;
                opt.textContent = m.id;
                return opt;
            };
            modelSelect.appendChild(makOpt());
            codingModelSelect.appendChild(makOpt());
        });
    } catch (e) {
        console.log('[JS] Could not fetch models:', e);
        const errOption = '<option value="">Enter URL and click refresh</option>';
        modelSelect.innerHTML = errOption;
        codingModelSelect.innerHTML = errOption;
    }
}

// Save settings
async function saveSettings() {
    const endpointInput = document.getElementById('apiEndpoint');
    const apiKeyInput = document.getElementById('apiKey');
    const modelSelect = document.getElementById('modelSelect');
    const codingModelSelect = document.getElementById('codingModelSelect');
    const currentModelDiv = document.getElementById('currentModel');
    const currentCodingModelDiv = document.getElementById('currentCodingModel');

    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({
                api_endpoint: endpointInput?.value || '',
                api_key: apiKeyInput?.value || '',
                model_name: modelSelect?.value || '',
                coding_model: codingModelSelect?.value || ''
            })
        });

        const data = await res.json();
        if (data.success) {
            if (currentModelDiv && modelSelect?.value) currentModelDiv.textContent = `Current: ${modelSelect.value}`;
            if (currentCodingModelDiv && codingModelSelect?.value) currentCodingModelDiv.textContent = `Current: ${codingModelSelect.value}`;
            console.log('[JS] Settings saved');
            alert(data.runtime_reloaded ? 'Settings saved and applied.' : 'Settings saved.');
        }
    } catch (e) {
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
        applyVoicePhrasePolicy(data.voice_phrase_policy);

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

function applyVoicePhrasePolicy(policy = null) {
    if (!policy || typeof policy !== 'object') {
        return;
    }

    if (Array.isArray(policy.tts_interrupt_phrases)) {
        voicePhrasePolicy.ttsInterruptPhrases = new Set(policy.tts_interrupt_phrases);
    }
    if (Array.isArray(policy.interrupt_stop_objects)) {
        voicePhrasePolicy.interruptStopObjects = new Set(policy.interrupt_stop_objects);
    }
    if (Array.isArray(policy.interrupt_action_prefixes)) {
        voicePhrasePolicy.interruptActionPrefixes = policy.interrupt_action_prefixes.slice();
    }
    if (Array.isArray(policy.probable_interrupt_stems)) {
        voicePhrasePolicy.probableInterruptStems = policy.probable_interrupt_stems.slice();
    }
}

function getSelectedVoiceId() {
    const voiceSelect = document.getElementById('voiceSelect');
    return voiceSelect?.value || localStorage.getItem('friday_voice') || 'friday';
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
    const parent = canvas.parentElement;
    const rect = parent.getBoundingClientRect();
    const styles = window.getComputedStyle(parent);
    const paddingX = parseFloat(styles.paddingLeft || '0') + parseFloat(styles.paddingRight || '0');
    const paddingY = parseFloat(styles.paddingTop || '0') + parseFloat(styles.paddingBottom || '0');
    const width = Math.max(220, Math.floor(rect.width - paddingX));
    const height = Math.max(160, Math.floor(rect.height - paddingY));
    const dpr = window.devicePixelRatio || 1;

    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
}

// ==================== Event Listeners ====================
function initEventListeners() {
    // Stop TTS button — always visible while TTS is playing, click or voice "stop"
    const stopTtsBtn = document.getElementById('stopTtsBtn');
    if (stopTtsBtn) {
        stopTtsBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // don't toggle voice mode
            stopTtsPlayback();
            stopTtsBtn.style.display = 'none';
        });
    }

    // Voice section click
    const voiceSection = document.querySelector('.voice-section');
    if (voiceSection) {
        voiceSection.addEventListener('click', function () {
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
                const res = await fetch(`/api/action/${action}`, {
                    method: 'POST',
                    headers: apiJsonHeaders(),
                    body: JSON.stringify({})
                });
                const data = await res.json();
                if (data.success) {
                    showResponse(data.response || `Action ${action} completed`);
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

function initActivityTabs() {
    const tabs = Array.from(document.querySelectorAll('[data-activity-tab]'));
    const panels = Array.from(document.querySelectorAll('[data-activity-panel]'));

    if (!tabs.length || !panels.length) return;

    const activateTab = (target) => {
        tabs.forEach((tab) => {
            const active = tab.dataset.activityTab === target;
            tab.classList.toggle('active', active);
            tab.setAttribute('aria-selected', active ? 'true' : 'false');
        });

        panels.forEach((panel) => {
            const active = panel.dataset.activityPanel === target;
            panel.classList.toggle('active', active);
            panel.hidden = !active;
        });
    };

    tabs.forEach((tab) => {
        tab.addEventListener('click', () => activateTab(tab.dataset.activityTab));
    });
}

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
        flashVoiceStatus('Queued — will run after I finish speaking...');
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
            if (recognized.hasFinal && recognized.finalTranscript.length > 2 && state.listeningForCommand) {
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
    } catch (_) { /* permission denied or not supported — silently skip */ }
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

    // Optimistically update local state so the UI and onresult stop treating
    // TTS as active before the network round-trip completes.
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

    // Ignore window to discard buffered TTS echo — stop phrases still bypass this
    // so barge-in continues to work. 400ms is enough for Chrome STT finalization
    // (300-500ms) while leaving less dead time before the next command lands.
    state.ignoreResultsUntil = Date.now() + 400;

    _setTtsPollRate(_TTS_POLL_IDLE_MS);
    recoverVoiceStateAfterTtsStop();

    fetch(`${CONFIG.apiBase}/tts/stop`, { method: 'POST', headers: apiWriteHeaders() })
        .then(() => console.log('[TTS] Stopped'))
        .catch(e => console.error('[TTS] Stop error:', e));
}

// ==================== TTS ↔ STT coordination ====================
// Poll TTS status so onresult knows whether TTS is active.
// STT stays running the whole time — we only filter what gets processed.
//
// Adaptive rate: idle = 1500 ms (low overhead), active = 150 ms (responsive).
// Fast mode is entered whenever a command is dispatched and exits automatically
// once TTS finishes.

const _TTS_POLL_IDLE_MS = 400;
const _TTS_POLL_ACTIVE_MS = 80;

function _applyTtsStatusSnapshot(snapshot = null) {
    const nextState = snapshot || {};
    const newPlaying = !!nextState.playing;
    // If we just issued a stop, don't let a stale poll response flip playing back on.
    if (!isRecentTtsStopActive() || !newPlaying) {
        state.ttsState.playing = newPlaying;
    }
    state.ttsState.currentRequestId = nextState.current_request_id || null;
    state.ttsState.currentText = nextState.current_text || '';
    state.ttsState.echoReferenceText = nextState.echo_reference_text || '';
    // Guard: if we just issued a stop, the backend may not have processed it yet.
    // Don't let a stale poll response flip bargeInActive back on and cause onresult
    // to queue commands as if TTS is still active.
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
            console.log('[STT] Energy barge-in: voice detected during TTS — pausing to verify phrase');
            flashVoiceStatus('Listening...');
            // Optimistic local flag so onresult immediately treats results as barge-in context.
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
        // Barge-in hold expired and TTS resumed — restore speaking status text.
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
                    console.log('[STT] Discarding queued command — identified as TTS echo:', queued);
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

function _updateHeaderStatus() {
    const dot = document.getElementById('agentStatusDot');
    const text = document.getElementById('agentStatusText');
    if (!dot || !text) return;

    let label, cls;
    if (isTtsPlaybackActive()) {
        label = 'Speaking'; cls = 'speaking';
    } else if (state.listeningForCommand) {
        label = 'Awaiting command'; cls = 'command';
    } else if (state.fridayListening) {
        label = 'Listening'; cls = 'listening';
    } else {
        label = 'Idle'; cls = '';
    }

    text.textContent = label;
    dot.className = 'status-dot' + (cls ? ' ' + cls : '');
}

function flashVoiceStatus(text) {
    const voiceStatus = document.getElementById('voiceStatus');
    const statusText = voiceStatus?.querySelector('.status-text');
    if (statusText) statusText.textContent = text;
    _updateHeaderStatus();
}

// ==================== Voice Globe Visualization ====================

// Each voice gets a unique color when TTS is playing.
// Index 0 is the default teal (idle / STT), indices 1–7 are TTS voice colors.
const VOICE_COLOR_PALETTE = [
    [85, 216, 206],   // 0 — default teal (idle / STT)
    [155, 89, 182],   // 1 — purple
    [52, 152, 219],   // 2 — blue
    [80, 210, 130],   // 3 — green
    [230, 150, 50],   // 4 — orange
    [233, 80, 155],   // 5 — pink
    [231, 100, 80],   // 6 — coral
    [200, 170, 40],   // 7 — gold
];

function voiceIdToColorIndex(voiceId) {
    let h = 0;
    for (let i = 0; i < voiceId.length; i++) {
        h = (h * 31 + voiceId.charCodeAt(i)) >>> 0;
    }
    // Map to 1–7 so the result is never the default teal
    return (h % (VOICE_COLOR_PALETTE.length - 1)) + 1;
}

function drawIdleVoiceWave() {
    const canvas = document.getElementById('voiceCanvas');
    const ctx = canvas?.getContext('2d');
    if (!ctx || !canvas) return;

    if (state.animationId) cancelAnimationFrame(state.animationId);

    const pulseRings = [];
    let lastPulseAt = 0;

    function animate() {
        if (!state.fridayListening) return;

        const dpr = window.devicePixelRatio || 1;
        const w = canvas.clientWidth || canvas.width / dpr;
        const h = canvas.clientHeight || canvas.height / dpr;
        const now = Date.now();
        const t = now / 1000;
        const cx = w / 2;
        const cy = h / 2;
        const r = Math.max(48, Math.min(w, h) * 0.32);
        const sttActivity = getSttVisualActivity();
        const idlePulse = (Math.sin(t * 1.5) + 1) / 2;

        const ttsActive = isTtsPlaybackActive();
        const colorIdx = ttsActive ? voiceIdToColorIndex(getSelectedVoiceId()) : 0;
        const [cr, cg, cb] = VOICE_COLOR_PALETTE[colorIdx];

        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.fillStyle = '#090f14';
        ctx.fillRect(0, 0, w, h);

        const glowA = (ttsActive ? 0.12 : 0.08) + idlePulse * 0.025 + sttActivity * 0.08;
        const glow = ctx.createRadialGradient(cx, cy, r * 0.2, cx, cy, r * 1.45);
        glow.addColorStop(0, `rgba(${cr}, ${cg}, ${cb}, ${glowA})`);
        glow.addColorStop(0.55, `rgba(${cr}, ${cg}, ${cb}, ${glowA * 0.35})`);
        glow.addColorStop(1, `rgba(${cr}, ${cg}, ${cb}, 0)`);
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(cx, cy, r * 1.65, 0, Math.PI * 2);
        ctx.fill();

        // Outer pulse rings — continuous while listening or speaking.
        // Keeps the existing globe animation unchanged; only restores the outer pulse.
        const pulseActive = ttsActive || state.ttsState.bargeInActive || sttActivity > 0.16;
        const pulseInterval = ttsActive ? 560 : 760;
        const pulseLife = ttsActive ? 1050 : 950;

        if (pulseActive && now - lastPulseAt > pulseInterval) {
            pulseRings.push({
                at: now,
                intensity: Math.max(0.45, sttActivity)
            });
            lastPulseAt = now;
        }

        for (let i = pulseRings.length - 1; i >= 0; i--) {
            const ring = pulseRings[i];
            const age = (now - ring.at) / pulseLife;

            if (age >= 1) {
                pulseRings.splice(i, 1);
                continue;
            }

            const alpha = (1 - age) * (0.22 + ring.intensity * 0.24);
            const pulseRadius = r * (1.03 + age * 0.42);

            ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha})`;
            ctx.lineWidth = 1.15 + (1 - age) * 0.55;
            ctx.beginPath();
            ctx.arc(cx, cy, pulseRadius, 0, Math.PI * 2);
            ctx.stroke();
        }

        ctx.save();
        ctx.translate(cx, cy);

        const rotation = t * 0.25;

        ctx.lineWidth = 1.1;
        [-0.55, 0, 0.55].forEach((lat) => {
            const ly = Math.sin(lat) * r * 0.72;
            const lxr = Math.cos(lat) * r;
            ctx.strokeStyle = `rgba(173, 186, 199, ${0.12 + idlePulse * 0.04})`;
            ctx.beginPath();
            ctx.ellipse(0, ly, lxr, r * 0.13, 0, 0, Math.PI * 2);
            ctx.stroke();
        });

        for (let i = 0; i < 5; i += 1) {
            const phase = rotation + (i * Math.PI) / 5;
            const width = Math.max(r * 0.12, Math.abs(Math.cos(phase)) * r);
            const alpha = 0.10 + Math.abs(Math.sin(phase)) * 0.08 + sttActivity * 0.04;
            ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha})`;
            ctx.beginPath();
            ctx.ellipse(0, 0, width, r, 0, 0, Math.PI * 2);
            ctx.stroke();
        }

        const corePulse = 0.5 + Math.sin(t * 2.2) * 0.5;
        const centerGlow = ctx.createRadialGradient(0, 0, 0, 0, 0, r * 0.25);
        centerGlow.addColorStop(0, `rgba(${cr}, ${cg}, ${cb}, ${0.18 + corePulse * 0.06 + sttActivity * 0.08})`);
        centerGlow.addColorStop(0.55, `rgba(${cr}, ${cg}, ${cb}, 0.08)`);
        centerGlow.addColorStop(1, `rgba(${cr}, ${cg}, ${cb}, 0)`);

        ctx.fillStyle = centerGlow;
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.25, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = `rgba(${cr}, ${cg}, ${cb}, ${0.16 + corePulse * 0.10 + sttActivity * 0.08})`;
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.055, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();

        ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${0.46 + idlePulse * 0.10 + sttActivity * 0.18})`;
        ctx.lineWidth = 1.4 + sttActivity * 0.8;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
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
    if (isTtsInterruptPhrase(text) && shouldTreatAsTtsControlNow()) {
        stopTtsPlayback();
        showResponse('Stopping...');
        return;
    }

    showResponse('Processing: ' + text);
    addToHistory(text, 'Processing...');
    activateTtsFastPoll();

    try {
        const res = await fetch(`${CONFIG.apiBase}/command`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ query: text })
        });

        const data = await res.json();

        if (data.success) {
            const response = applyResponseEnvelope(data);
            addToHistory(text, response);
            loadArtifacts();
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

function envelopeDisplayText(data) {
    return data?.display || data?.response || data?.text || '';
}

function applyResponseEnvelope(data) {
    const text = envelopeDisplayText(data);
    showResponse(text);
    renderPendingChoices(data);
    if (Array.isArray(data?.artifacts) && data.artifacts.length > 0) {
        renderArtifacts(data.artifacts);
    }
    return text;
}

function noteBackendSpeechForEchoSuppression(data = {}) {
    const spokenText = data.speech || '';
    if (spokenText) {
        _accumulateTtsEchoText(spokenText);
    }
}

function renderPendingChoices(data = {}) {
    const container = document.getElementById('pendingChoices');
    if (!container) return;

    const pending = data.pending || null;
    const choices = data.choices || pending?.choices || [];
    if (!(data.requires_reply || pending) || choices.length === 0) {
        container.style.display = 'none';
        container.innerHTML = '';
        return;
    }

    container.innerHTML = choices.map((choice) => `
        <button class="choice-btn" type="button" data-choice="${escapeHtml(choice.label || choice.id || '')}">
            ${escapeHtml(choice.label || choice.id || 'Choose')}
        </button>
    `).join('');
    container.style.display = 'flex';
    container.querySelectorAll('.choice-btn').forEach((button) => {
        button.addEventListener('click', () => {
            const choiceText = button.getAttribute('data-choice') || button.textContent || '';
            processCommand(choiceText.trim());
        });
    });
}

function addToHistory(query, response) {
    let history = JSON.parse(localStorage.getItem('friday_history') || '[]');
    history.unshift({ query, response, time: Date.now() });
    history = history.slice(0, CONFIG.maxHistoryItems);
    localStorage.setItem('friday_history', JSON.stringify(history));
    renderHistory();
}

async function loadHistory() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/history?limit=${CONFIG.maxHistoryItems}`);
        const data = await res.json();
        if (data.success && Array.isArray(data.history)) {
            renderHistory(data.history.map((item) => ({
                query: item.user || item.query || '',
                response: item.assistant || item.response || '',
                time: item.timestamp ? Date.parse(item.timestamp) : Date.now()
            })).reverse());
            return;
        }
    } catch (err) {
        console.warn('[History] Falling back to local history:', err);
    }
    renderHistory();
}

function clearHistory() {
    if (!confirm('Clear all command history?')) return;
    localStorage.removeItem('friday_history');
    renderHistory();
}

function renderHistory(history = null) {
    if (!history) {
        history = JSON.parse(localStorage.getItem('friday_history') || '[]');
    }
    const container = document.getElementById('historyList');
    if (!container) return;

    if (!history.length) {
        container.innerHTML = '<p class="empty-history">No commands yet</p>';
        return;
    }

    container.innerHTML = history.map(item => `
        <div class="history-item">
            <div class="history-query">${escapeHtml(item.query)}</div>
            <div class="history-response">${escapeHtml(item.response)}</div>
        </div>
    `).join('');
}

async function loadArtifacts() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/artifacts`);
        const data = await res.json();
        if (data.success) {
            renderArtifacts(data.artifacts || []);
        }
    } catch (err) {
        console.warn('[Artifacts] Load error:', err);
    }
}

function renderArtifacts(artifacts = []) {
    const container = document.getElementById('artifactsList');
    if (!container) return;
    if (!artifacts.length) {
        container.innerHTML = '<p class="empty-artifacts">No artifacts yet</p>';
        return;
    }

    container.innerHTML = artifacts.slice(0, 8).map((artifact) => {
        const data = artifact.data || {};
        const label = artifact.label || data.path || data.query || data.url || artifact.kind || 'artifact';
        const meta = data.path || data.query || data.count ? [
            data.path ? `Path: ${data.path}` : '',
            data.query ? `Query: ${data.query}` : '',
            data.count ? `${data.count} result${data.count === 1 ? '' : 's'}` : ''
        ].filter(Boolean).join(' | ') : '';
        return `
            <div class="artifact-item">
                <div class="artifact-kind">${escapeHtml(artifact.kind || 'item')}</div>
                <div class="artifact-label">${escapeHtml(label)}</div>
                ${meta ? `<div class="artifact-meta">${escapeHtml(meta)}</div>` : ''}
            </div>
        `;
    }).join('');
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
            headers: apiJsonHeaders(),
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
            headers: apiJsonHeaders(),
            body: JSON.stringify({ level: parseInt(level) })
        });
    } catch (err) {
        console.error('Brightness error:', err);
    }
}

// ==================== Utilities ====================
function debounce(func, wait) {
    let timeout;
    return function (...args) {
        clearTimeout(timeout);
        setTimeout(() => func.apply(this, args), wait);
    };
}

// ==================== Health / Diagnostics ====================
async function loadHealthStatus() {
    const pill = document.getElementById('healthSummary');
    try {
        const res = await fetch(`${CONFIG.apiBase}/health`);
        const data = await res.json();
        if (!data.success) throw new Error(data.error || 'health check failed');

        const llmOk = data.llm?.reachable;
        const ttsOk = data.tts?.available;
        const ocrOk = data.tesseract?.available;

        const parts = [
            `LLM ${llmOk ? '✓' : '✗'}`,
            `TTS ${ttsOk ? '✓' : '✗'}`,
            `OCR ${ocrOk ? '✓' : '–'}`,
        ];
        if (pill) {
            pill.textContent = parts.join(' · ');
            pill.classList.toggle('health-ok', llmOk && ttsOk);
            pill.classList.toggle('health-warn', !llmOk || !ttsOk);
        }

        renderDiagnosticsPanel(data);
    } catch (err) {
        if (pill) {
            pill.textContent = 'Health check failed';
            pill.classList.add('health-warn');
        }
        console.warn('[Health] Error:', err);
    }
}

function renderDiagnosticsPanel(data) {
    const panel = document.getElementById('diagPanel');
    if (!panel) return;

    const llm = data.llm || {};
    const tts = data.tts || {};
    const ocr = data.tesseract || {};
    const duck = data.audio_ducking || {};
    const voiceState = data.voice_state || 'unknown';

    const ok = (v) => v
        ? '<span class="diag-badge diag-ok">OK</span>'
        : '<span class="diag-badge diag-err">FAIL</span>';
    const na = '<span class="diag-badge diag-na">N/A</span>';

    panel.innerHTML = `
        <div class="diag-grid">
            <div class="diag-card">
                <div class="diag-title">LLM</div>
                <div class="diag-row"><span>Status</span>${ok(llm.reachable)}</div>
                <div class="diag-row"><span>Provider</span><span>${escapeHtml(llm.provider || '—')}</span></div>
                <div class="diag-row"><span>Model</span><span class="diag-mono">${escapeHtml(llm.model || '—')}</span></div>
                <div class="diag-row"><span>Endpoint</span><span class="diag-mono diag-clip">${escapeHtml(llm.endpoint || '—')}</span></div>
                ${llm.error ? `<div class="diag-error">${escapeHtml(llm.error)}</div>` : ''}
            </div>
            <div class="diag-card">
                <div class="diag-title">TTS</div>
                <div class="diag-row"><span>Status</span>${ok(tts.available)}</div>
                <div class="diag-row"><span>Voices</span><span>${Array.isArray(tts.voices) ? tts.voices.length : '—'}</span></div>
                ${tts.error ? `<div class="diag-error">${escapeHtml(tts.error)}</div>` : ''}
            </div>
            <div class="diag-card">
                <div class="diag-title">OCR (Tesseract)</div>
                <div class="diag-row"><span>Status</span>${ocr.available ? ok(true) : na}</div>
                <div class="diag-row"><span>Path</span><span class="diag-mono diag-clip">${escapeHtml(ocr.detected_path || '—')}</span></div>
            </div>
            <div class="diag-card">
                <div class="diag-title">Audio Ducking</div>
                <div class="diag-row"><span>Status</span>${
                    duck.available
                        ? ok(true)
                        : (duck.error ? `<span class="diag-badge diag-err">ERR</span>` : na)
                }</div>
                ${duck.method ? `<div class="diag-row"><span>Method</span><span>${escapeHtml(duck.method)}</span></div>` : ''}
            </div>
            <div class="diag-card">
                <div class="diag-title">Voice State</div>
                <div class="diag-row"><span>State</span><span class="diag-mono">${escapeHtml(voiceState)}</span></div>
            </div>
        </div>
        <div class="diag-refresh-note">Auto-refreshes every 30 s · <button class="diag-refresh-btn" onclick="loadHealthStatus()">Refresh now</button></div>
    `;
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

        grid.innerHTML = screenshotItems.map(s => {
            const index = Number.parseInt(s.index, 10);
            const safeName = escapeHtml(s.name || 'Screenshot');
            const safeThumbnail = s.thumbnail ? escapeHtml(s.thumbnail) : '';
            return `
            <div class="screenshot-item" data-index="${index}">
                <span class="screenshot-index">#${index}</span>
                <div class="screenshot-thumb">
                    ${safeThumbnail
                ? `<img src="${safeThumbnail}" alt="${safeName}">`
                : '<span class="thumb-placeholder">📷</span>'}
                </div>
                <div class="screenshot-name">${safeName}</div>
                <div class="screenshot-actions">
                    <button class="open-btn" type="button" data-screenshot-action="open" data-index="${index}">Open</button>
                    <button class="delete-btn" type="button" data-screenshot-action="delete" data-index="${index}">Delete</button>
                </div>
            </div>
        `;
        }).join('');
        attachScreenshotActionHandlers(grid);
    } catch (err) {
        console.error('[Screenshots] Load error:', err);
        const grid = document.getElementById('screenshotsGrid');
        if (grid) grid.innerHTML = '<p class="empty-screenshots">Error loading screenshots</p>';
    }
}

function attachScreenshotActionHandlers(grid) {
    if (!grid || grid.dataset.handlersAttached === 'true') return;
    grid.dataset.handlersAttached = 'true';
    grid.addEventListener('click', (event) => {
        if (!(event.target instanceof Element)) return;
        const button = event.target.closest('[data-screenshot-action]');
        if (!button || !grid.contains(button)) return;
        const index = Number.parseInt(button.dataset.index || '', 10);
        if (!Number.isFinite(index) || index <= 0) return;
        if (button.dataset.screenshotAction === 'open') {
            openScreenshot(index);
        } else if (button.dataset.screenshotAction === 'delete') {
            deleteScreenshot(index);
        }
    });
}

async function openScreenshot(index) {
    try {
        await fetch(`/api/screenshots/${index}/open`, { method: 'POST', headers: apiWriteHeaders() });
    } catch (err) {
        console.error('Open screenshot error:', err);
    }
}

async function deleteScreenshot(index) {
    if (!confirm('Delete this screenshot?')) return;
    try {
        await fetch(`/api/screenshots/${index}/delete`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ confirmed: true })
        });
        loadScreenshots();
    } catch (err) {
        console.error('Delete screenshot error:', err);
    }
}

async function deleteAllScreenshots() {
    if (!confirm('Delete all screenshots?')) return;
    try {
        await fetch('/api/screenshots/delete_all', {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ confirmed: true })
        });
        loadScreenshots();
    } catch (err) {
        console.error('Delete all screenshots error:', err);
    }
}

// Screenshot button handlers (loadScreenshots already called in main DOMContentLoaded)
document.addEventListener('DOMContentLoaded', () => {
    const refreshBtn = document.getElementById('refreshScreenshots');
    if (refreshBtn) refreshBtn.addEventListener('click', loadScreenshots);

    const deleteAllBtn = document.getElementById('deleteAllScreenshots');
    if (deleteAllBtn) deleteAllBtn.addEventListener('click', deleteAllScreenshots);
});
