/**
 * FRIDAY dashboard shared configuration and runtime state.
 */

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
    listeningForCommand: false,
    pendingCommandTranscript: null,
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

const WAKE_ACK_REFERENCE_TEXT = "Yeah, Boss?";
const WAKE_ACK_PHRASES = [
    "Yeah, Boss?",
    "What's up, Boss?",
    "Right here.",
    "Talk to me.",
    "Go ahead.",
    "I'm listening.",
    "What do you need?",
    "Ready when you are.",
    "Say the word.",
    "Here, Boss.",
    "What can I do for you?"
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
