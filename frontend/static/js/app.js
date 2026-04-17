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

const TTS_INTERRUPT_PHRASES = new Set([
    'stop',
    'stop now',
    'stop right now',
    'stop it',
    'stop talking',
    'stop speaking',
    'quiet',
    'quit',
    'quite',
    'be quiet',
    'shut up',
    'silence',
    'pause',
    'shh',
    'enough',
    'thats enough',
    'that is enough'
]);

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
        // Get the latest result only
        const result = event.results[event.results.length - 1];
        const transcript = result[0].transcript.trim();
        
        console.log('--- onresult --- isFinal:', result.isFinal, '| transcript:', transcript, '| listeningForCommand:', state.listeningForCommand);
        
        if (!result.isFinal) {
            if (isTtsInterruptPhrase(transcript)) {
                await stopTtsPlayback();
                flashVoiceStatus('Stopping speech...');
                return;
            }
            if (state.listeningForCommand && transcript.length > 0 && !state.ignoreNextResult) {
                flashVoiceStatus('Heard: ' + transcript + '...');
            }
            return;
        }

        const mode = state.listeningForCommand ? 'command' : 'wake';
        const normalized = await normalizeVoiceText(transcript, mode);
        if (!normalized.success) {
            console.error('[JS] Normalize error:', normalized.error);
            return;
        }

        if (normalized.interrupt_detected) {
            console.log('>>> TTS INTERRUPT DETECTED <<<');
            await stopTtsPlayback();
            flashVoiceStatus('Stopping speech...');
            return;
        }

        if (state.ignoreNextResult) {
            return;
        }

        if (!state.listeningForCommand && normalized.wake_word_detected) {
            console.log('>>> WAKE WORD DETECTED <<<');
            state.listeningForCommand = true;
            state.ignoreNextResult = true;

            flashVoiceStatus('Wake word detected!');
            speakText("I'm back, Boss.");

            setTimeout(() => {
                state.ignoreNextResult = false;
                flashVoiceStatus('Listening for command...');
                console.log('Ready for command - speak now!');
            }, 2200);
            return;
        }

        if (state.listeningForCommand && !normalized.should_ignore && normalized.normalized_text.length > 2 && !state.ignoreNextResult) {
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
        state.listeningForCommand = false;
        state.ignoreNextResult = false;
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
        if (isTtsInterruptPhrase(text)) {
            await stopTtsPlayback();
            showResponse('Stopping speech...');
            flashVoiceStatus('Speech stopped.');
            return;
        }
        showResponse('Processing: ' + text);
        addToHistory(text, 'Processing...');
        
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

function speakText(text) {
    console.log('Speaking:', text.substring(0, 50));
    
    // Get selected voice from dropdown
    const voiceSelect = document.getElementById('voiceSelect');
    const voiceId = voiceSelect ? voiceSelect.value : 'friday';
    console.log('[TTS] Using voice:', voiceId);
    
    // Set ignore flag to prevent FRIDAY from hearing her own voice
    state.ignoreNextResult = true;
    
    // Reset after estimated TTS duration (approx 100ms per character + buffer)
    const estimatedDuration = Math.max(1500, text.length * 80 + 1000);
    setTimeout(() => {
        state.ignoreNextResult = false;
        console.log('[TTS] Ignore flag cleared');
    }, estimatedDuration);
    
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

function isTtsInterruptPhrase(text) {
    const normalized = normalizeInterruptCandidate(text);
    if (!normalized) return false;

    let candidate = normalized
        .replace(/^(hey\s+)?friday\s+/, '')
        .replace(/^(ok|okay|please)\s+/, '')
        .replace(/\s+(please|friday|now|right now)$/, '')
        .trim();

    if (!candidate) return false;
    return TTS_INTERRUPT_PHRASES.has(candidate);
}

async function stopTtsPlayback() {
    state.ignoreNextResult = false;
    try {
        await fetch(`${CONFIG.apiBase}/tts/stop`, { method: 'POST' });
        console.log('[TTS] Stopped');
    } catch (e) {
        console.error('[TTS] Stop error:', e);
    }
}

async function normalizeVoiceText(text, mode) {
    try {
        const res = await fetch(`${CONFIG.apiBase}/voice/normalize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text,
                mode,
                sensitivity: CONFIG.voiceSensitivity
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
    if (isTtsInterruptPhrase(text)) {
        await stopTtsPlayback();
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
