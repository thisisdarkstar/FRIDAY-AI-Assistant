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
    ignoreNextResult: false,
    listeningForCommand: false  // Track command listening mode
};

let recognition = null;
let isFridayWakeWord = false;

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
    console.log('[JS] DOM loaded, initializing...');
    initUI();
    initEventListeners();
    startSystemPolling();
    loadHistory();
    initVoiceSelector();
    loadSettings();  // Load LLM settings
    console.log('[JS] Initialization complete');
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

// Initialize voice selector on page load
function initVoiceSelector() {
    console.log('[JS] initVoiceSelector called');
    const voiceSelect = document.getElementById('voiceSelect');
    if (!voiceSelect) {
        console.log('[JS] voiceSelect not found in DOM');
        return;
    }
    
    // Edge-tts female voices - English & Indian
    const edgeVoices = [
        // English US Female
        { name: 'aria', label: 'Aria (US)' },
        { name: 'jenny', label: 'Jenny (US)' },
        { name: 'ava', label: 'Ava (US)' },
        { name: 'sophia', label: 'Sophia (US)' },
        { name: 'michelle', label: 'Michelle (US)' },
        { name: 'emma', label: 'Emma (US)' },
        { name: 'ana', label: 'Ana (US)' },
        // English UK Female
        { name: 'sonia', label: 'Sonia (UK)' },
        { name: 'libby', label: 'Libby (UK)' },
        // Indian Female (Hindi)
        { name: 'aishi', label: 'Aishi (Hindi)' },
        { name: 'swara', label: 'Swara (Hindi)' },
    ];
    
    voiceSelect.innerHTML = '';
    edgeVoices.forEach(v => {
        const option = document.createElement('option');
        option.value = v.name;
        option.textContent = v.label;
        if (v.name === 'aria') option.selected = true;
        voiceSelect.appendChild(option);
    });
    console.log('[JS] Voice selector initialized with', edgeVoices.length, 'voices');
}

function populateVoiceSelector() {
    console.log('[JS] populateVoiceSelector called');
    const voiceSelect = document.getElementById('voiceSelect');
    if (!voiceSelect) {
        console.log('[JS] voiceSelect not found');
        return;
    }
    
    const voices = speechSynthesis.getVoices();
    console.log('[JS] Found', voices.length, 'voices');
    
    // Filter English and Hindi only
    const allowedVoices = voices.filter(v => 
        v.lang.startsWith('en') || v.lang.startsWith('hi')
    );
    
    console.log('[JS] Filtered to', allowedVoices.length, 'voices');
    
    voiceSelect.innerHTML = '';
    allowedVoices.forEach(v => {
        const option = document.createElement('option');
        option.value = v.name;
        option.textContent = v.name;
        if (v.name.includes('Zira') || v.name.includes('Heera')) {
            option.selected = true;
        }
        voiceSelect.appendChild(option);
    });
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
        if (val) val.textContent = e.target.value;
    });
    const commandInput = document.getElementById('commandInput');
    commandInput?.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendCommand();
    });
    
    // Send button
    document.getElementById('sendBtn')?.addEventListener('click', sendCommand);
    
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
    
rec.onresult = (event) => {
        // Skip while TTS is playing
        if (state.ignoreNextResult) {
            return;
        }
        
        // Get the latest result only
        const result = event.results[event.results.length - 1];
        const transcript = result[0].transcript.trim();
        const transcriptLower = transcript.toLowerCase();
        
        console.log('--- onresult --- isFinal:', result.isFinal, '| transcript:', transcript, '| listeningForCommand:', state.listeningForCommand);
        
        // Wake word detection - only on final results
        if (result.isFinal && transcriptLower.includes('friday')) {
            // If we heard "friday" but already in command mode, ignore (repeat wake word)
            if (state.listeningForCommand) {
                console.log('Ignoring repeat wake word');
                return;
            }
            
            console.log('>>> WAKE WORD DETECTED <<<');
            state.listeningForCommand = true;
            state.ignoreNextResult = true;
            
            flashVoiceStatus('Wake word detected!');
            speakText("I'm back, Boss.");
            
            setTimeout(() => {
                state.ignoreNextResult = false;
                flashVoiceStatus('Listening for command...');
                console.log('Ready for command - speak now!');
            }, 2500);
            
            return;
        }
        
        // Command processing - only if in command mode AND result is final and not ignored
        if (state.listeningForCommand && result.isFinal && transcript.length > 3 && !state.ignoreNextResult) {
            console.log('>>> SENDING COMMAND:', transcript);
            flashVoiceStatus('Processing...');
            
            processVoiceCommand(transcript);
            
            // Stay in command mode for subsequent commands
            flashVoiceStatus('Say next command or say Friday to leave...');
            return;
        }
        
        // If in command mode but interim result - show what we heard
        if (state.listeningForCommand && !result.isFinal && transcript.length > 0) {
            flashVoiceStatus('Heard: ' + transcript + '...');
        }
    };
    
    rec.onend = () => {
        console.log('Recognition ended');
        
        // Auto-restart if still in FRIDAY listening mode OR command mode
        if (state.fridayListening || state.listeningForCommand) {
            console.log('Auto-restarting...');
            setTimeout(() => {
                try {
                    recognition?.start();
                } catch(e) {
                    console.log('Restart error:', e.message);
                }
            }, 300);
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
                }
            }, 300);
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
        isFridayWakeWord = false;
        
        if (recognition) {
            try {
                recognition.stop();
            } catch(e) {}
            recognition = null;
        }
        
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
        showResponse('Processing: ' + text);
        addToHistory(text, 'Processing...');
        
        const res = await fetch(`${CONFIG.apiBase}/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: text })
        });
        
        const data = await res.json();
        
        if (data.success) {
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
            
            speakText(data.response);
            flashVoiceStatus('Say "Friday" to activate...');
        } else {
            showResponse(data.error || 'Failed');
        }
        
    } catch (err) {
        console.error('Voice command error:', err);
        showResponse('Error: ' + err.message);
    }
}

function speakText(text) {
    console.log('Speaking:', text.substring(0, 50));
    
    // Get selected voice from dropdown
    const voiceSelect = document.getElementById('voiceSelect');
    const voiceKey = voiceSelect ? voiceSelect.value : 'aria';
    
    // Map dropdown keys to edge-tts voice IDs (female only)
    const voiceMap = {
        // English US Female
        'aria': 'en-US-AriaNeural',
        'jenny': 'en-US-JennyNeural', 
        'ava': 'en-US-AvaNeural',
        'sophia': 'en-US-SophiaNeural',
        'michelle': 'en-US-MichelleNeural',
        'emma': 'en-US-EmmaNeural',
        'ana': 'en-US-AnaNeural',
        // English UK Female
        'sonia': 'en-GB-SoniaNeural',
        'libby': 'en-GB-LibbyNeural',
        // Indian Female (Hindi)
        'aishi': 'en-IN-AishaNeural',
        'swara': 'en-IN-SwaraNeural',
    };
    
    // Use edge-tts API for better quality
    fetch(`${CONFIG.apiBase}/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: text, voice: voiceMap[voiceKey] || 'en-US-AriaNeural' })
    })
    .then(r => {
        if (!r.ok) throw new Error('TTS failed');
        console.log('[TTS] Playing via edge-tts');
    })
    .catch(e => {
        console.error('[TTS] Error:', e);
    });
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
async function updateSystemStatus() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/system`);
        const data = await res.json();
        
        if (data.success) {
            updateUI('volumeValue', data.volume + '%');
            updateUI('volumeSlider', data.volume);
            updateUI('brightnessValue', data.brightness + '%');
            updateUI('brightnessSlider', data.brightness);
            updateUI('cpuValue', data.cpu + '%');
            updateUI('cpuBar', data.cpu + '%');
            updateUI('ramValue', data.ram + '%');
            updateUI('ramBar', data.ram + '%');
            updateUI('batteryValue', data.battery + '%');
            updateUI('batteryBar', data.battery + '%');
        }
    } catch (err) {
        console.error('System status error:', err);
    }
}

function updateUI(id, value) {
    const el = document.getElementById(id);
    if (el) {
        if (el.tagName === 'INPUT') el.value = value;
        else if (el.style) el.style.width = value;
        else el.textContent = value;
    }
}

function startSystemPolling() {
    updateSystemStatus();
    setInterval(updateSystemStatus, CONFIG.refreshInterval);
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
    const textLower = text.toLowerCase().trim();
    const stopWords = ['stop', 'quit', 'exit', 'silence', 'be quiet', 'shut up', 'enough'];
    if (stopWords.some(w => textLower === w || textLower.startsWith(w + ' '))) {
        // Stop TTS
        fetch(`${CONFIG.apiBase}/tts/stop`, { method: 'POST' })
            .then(() => console.log('[TTS] Stopped'))
            .catch(e => console.error('[TTS] Stop error:', e));
        showResponse('Stopping...');
        return;
    }
    
    showResponse('Processing: ' + text);
    addToHistory(text, 'Processing...');
    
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
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}