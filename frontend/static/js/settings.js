/**
 * FRIDAY settings, model catalog, and voice catalog controls.
 * Loaded after app.js so it can reuse CONFIG, apiJsonHeaders, and speakText.
 */

// ── Gemini Nano availability ──────────────────────────────────────────────────

async function refreshGeminiNanoStatus() {
    const badge = document.getElementById('geminiNanoBadge');
    const statusEl = document.getElementById('geminiNanoStatus');

    if (!badge) return;

    badge.hidden = false;
    badge.textContent = 'Checking…';
    badge.className = 'client-llm-badge';

    if (typeof checkGeminiNanoAvailability !== 'function') {
        badge.textContent = 'N/A';
        badge.className = 'client-llm-badge unavailable';
        return;
    }

    try {
        const result = await checkGeminiNanoAvailability();
        if (result.available) {
            badge.textContent = 'Ready';
            badge.className = 'client-llm-badge available';
            if (statusEl) statusEl.hidden = true;
        } else {
            badge.textContent = 'Unavailable';
            badge.className = 'client-llm-badge unavailable';
            if (statusEl) {
                statusEl.hidden = false;
                statusEl.textContent = result.reason || 'Gemini Nano is not available in this browser.';
            }
        }
    } catch (err) {
        badge.textContent = 'Error';
        badge.className = 'client-llm-badge unavailable';
        if (statusEl) {
            statusEl.hidden = false;
            statusEl.textContent = err.message || 'Could not check Gemini Nano availability.';
        }
    }
}

// ── Load settings ─────────────────────────────────────────────────────────────

async function loadSettings() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`);
        const data = await res.json();

        // Optional client-side chat fallback
        const clientLlmEnabled = document.getElementById('clientLlmEnabled');
        if (clientLlmEnabled) clientLlmEnabled.checked = !!data.client_llm_enabled;

        // LM Studio connection
        const endpointInput = document.getElementById('apiEndpoint');
        const apiKeyInput   = document.getElementById('apiKey');
        if (endpointInput && data.api_endpoint) endpointInput.value = data.api_endpoint;

        // Models (populated after loadModels)
        const modelSelect        = document.getElementById('modelSelect');
        const codingModelSelect  = document.getElementById('codingModelSelect');
        const visionModelSelect  = document.getElementById('visionModelSelect');
        const currentModelDiv    = document.getElementById('currentModel');
        const currentCodingDiv   = document.getElementById('currentCodingModel');
        const currentVisionDiv   = document.getElementById('currentVisionModel');

        if (currentModelDiv && data.model_name)
            currentModelDiv.textContent = `Current: ${data.model_name}`;
        if (currentCodingDiv && data.coding_model)
            currentCodingDiv.textContent = `Current: ${data.coding_model}`;
        if (currentVisionDiv && data.vision_model)
            currentVisionDiv.textContent = `Current: ${data.vision_model}`;

        await loadModels();

        if (modelSelect && data.model_name)        modelSelect.value = data.model_name;
        if (codingModelSelect && data.coding_model) codingModelSelect.value = data.coding_model;
        if (visionModelSelect && data.vision_model) visionModelSelect.value = data.vision_model;

        // Generation
        const tempSlider = document.getElementById('temperatureSlider');
        const tempValue  = document.getElementById('temperatureValue');
        if (tempSlider && data.temperature != null) {
            tempSlider.value = data.temperature;
            if (tempValue) tempValue.textContent = parseFloat(data.temperature).toFixed(2);
        }
        const maxTokInput = document.getElementById('maxTokensInput');
        if (maxTokInput && data.max_tokens != null) maxTokInput.value = data.max_tokens;
        const timeoutInput = document.getElementById('timeoutInput');
        if (timeoutInput && data.timeout != null) timeoutInput.value = data.timeout;

        // Language
        const languageSelect = document.getElementById('languageSelect');
        if (languageSelect && data.language) languageSelect.value = data.language;

        // Run Gemini Nano check silently in background
        refreshGeminiNanoStatus();

        console.log('[Settings] loaded:', data);
    } catch (e) {
        console.error('[Settings] load error:', e);
    }
}

// ── Load models from endpoint ─────────────────────────────────────────────────

async function loadModels() {
    const endpointInput     = document.getElementById('apiEndpoint');
    const apiKeyInput       = document.getElementById('apiKey');
    const modelSelect       = document.getElementById('modelSelect');
    const codingModelSelect = document.getElementById('codingModelSelect');
    const visionModelSelect = document.getElementById('visionModelSelect');

    if (!endpointInput || !modelSelect || !codingModelSelect || !visionModelSelect) return;

    const loadingOption = '<option value="">Fetching models...</option>';
    modelSelect.innerHTML = loadingOption;
    codingModelSelect.innerHTML = loadingOption;
    visionModelSelect.innerHTML = loadingOption;

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 12000);

    try {
        const baseUrl = endpointInput.value.replace(/\/$/, '');
        const headers = {};
        if (apiKeyInput?.value) headers['X-LLM-API-Key'] = apiKeyInput.value;

        const modelsRes  = await fetch(`${CONFIG.apiBase}/models?url=${encodeURIComponent(baseUrl)}`, {
            headers,
            signal: controller.signal,
        });
        clearTimeout(timeoutId);
        const modelsData = await modelsRes.json();
        const models     = (modelsData.data && modelsData.data.length > 0) ? modelsData.data : [];

        if (models.length === 0) {
            modelSelect.innerHTML       = '<option value="">No models found</option>';
            codingModelSelect.innerHTML = '<option value="">No models found</option>';
            visionModelSelect.innerHTML = '<option value="">No models found</option>';
            return;
        }

        modelSelect.innerHTML = '';
        codingModelSelect.innerHTML = '';
        visionModelSelect.innerHTML = '';
        models.forEach((m) => {
            const makeOpt = () => {
                const opt = document.createElement('option');
                opt.value = m.id;
                opt.textContent = m.id;
                return opt;
            };
            modelSelect.appendChild(makeOpt());
            codingModelSelect.appendChild(makeOpt());
            visionModelSelect.appendChild(makeOpt());
        });
    } catch (e) {
        clearTimeout(timeoutId);
        const isTimeout = e.name === 'AbortError';
        console.log('[Settings] Could not fetch models:', e);
        const errMsg = isTimeout ? 'Endpoint timed out — check URL and click refresh' : 'Enter URL and click refresh';
        const errOpt = `<option value="">${errMsg}</option>`;
        modelSelect.innerHTML       = errOpt;
        codingModelSelect.innerHTML = errOpt;
        visionModelSelect.innerHTML = errOpt;
    }
}

// ── Save settings ─────────────────────────────────────────────────────────────

async function saveSettings() {
    const clientLlmEnabled = document.getElementById('clientLlmEnabled')?.checked || false;

    // Block enabling Gemini Nano if it is unavailable. LM Studio remains active.
    if (clientLlmEnabled && typeof checkGeminiNanoAvailability === 'function') {
        const check = await checkGeminiNanoAvailability();
        if (!check.available) {
            showToast(
                check.reason || 'Gemini Nano is not available in this browser.',
                'error',
                'Unavailable',
            );
            return;
        }
    }

    const endpointInput     = document.getElementById('apiEndpoint');
    const apiKeyInput       = document.getElementById('apiKey');
    const modelSelect        = document.getElementById('modelSelect');
    const codingModelSelect  = document.getElementById('codingModelSelect');
    const visionModelSelect  = document.getElementById('visionModelSelect');
    const currentModelDiv    = document.getElementById('currentModel');
    const currentCodingDiv   = document.getElementById('currentCodingModel');
    const currentVisionDiv   = document.getElementById('currentVisionModel');
    const tempSlider        = document.getElementById('temperatureSlider');
    const maxTokInput       = document.getElementById('maxTokensInput');
    const timeoutInput      = document.getElementById('timeoutInput');

    // Client-side validation
    const tempVal = tempSlider ? parseFloat(tempSlider.value) : NaN;
    if (tempSlider && (isNaN(tempVal) || tempVal < 0 || tempVal > 2)) {
        showToast('Temperature must be between 0 and 2.', 'error', 'Validation');
        return;
    }
    const maxTokVal = maxTokInput ? parseInt(maxTokInput.value, 10) : NaN;
    if (maxTokInput && maxTokInput.value && (isNaN(maxTokVal) || maxTokVal < 1 || maxTokVal > 32768)) {
        showToast('Max tokens must be between 1 and 32768.', 'error', 'Validation');
        return;
    }
    const timeoutVal = timeoutInput ? parseFloat(timeoutInput.value) : NaN;
    if (timeoutInput && timeoutInput.value && (isNaN(timeoutVal) || timeoutVal < 1 || timeoutVal > 300)) {
        showToast('Timeout must be between 1 and 300 seconds.', 'error', 'Validation');
        return;
    }
    const endpointVal = endpointInput?.value?.trim() || '';
    if (endpointVal && !/^https?:\/\/.+/.test(endpointVal)) {
        showToast('Endpoint must start with http:// or https://', 'error', 'Validation');
        return;
    }

    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({
                client_llm_enabled: clientLlmEnabled,
                client_llm_provider: 'chrome-gemini-nano',
                api_endpoint:  endpointInput?.value  || '',
                api_key:       apiKeyInput?.value    || '',
                clear_api_key: document.getElementById('clearApiKey')?.checked || false,
                model_name:    modelSelect?.value    || '',
                coding_model:  codingModelSelect?.value || '',
                vision_model:  visionModelSelect?.value || '',
                temperature:   tempSlider  ? parseFloat(tempSlider.value)  : undefined,
                max_tokens:    maxTokInput ? parseInt(maxTokInput.value, 10) : undefined,
                timeout:       timeoutInput ? parseFloat(timeoutInput.value) : undefined,
                language:      document.getElementById('languageSelect')?.value || 'en',
            }),
        });

        const data = await res.json();
        if (data.success) {
            if (currentModelDiv && modelSelect?.value)
                currentModelDiv.textContent = `Current: ${modelSelect.value}`;
            if (currentCodingDiv && codingModelSelect?.value)
                currentCodingDiv.textContent = `Current: ${codingModelSelect.value}`;
            if (currentVisionDiv && visionModelSelect?.value)
                currentVisionDiv.textContent = `Current: ${visionModelSelect.value}`;

            const msg = data.runtime_reloaded
                ? 'Settings saved and applied to runtime.'
                : 'Settings saved successfully.';
            showToast(msg, 'success', 'Saved');
        } else {
            showToast(data.error || 'Save failed.', 'error', 'Error');
        }
    } catch (e) {
        console.error('[Settings] save error:', e);
        showToast('Could not save settings.', 'error', 'Error');
    }
}

// ── Temperature slider live update ───────────────────────────────────────────

function initTemperatureSlider() {
    const slider = document.getElementById('temperatureSlider');
    const label  = document.getElementById('temperatureValue');
    if (!slider || !label) return;
    slider.addEventListener('input', () => {
        label.textContent = parseFloat(slider.value).toFixed(2);
    });
}

// ── Voice catalog ────────────────────────────────────────────────────────────

async function loadVoiceCatalog() {
    const voiceSelect = document.getElementById('voiceSelect');
    if (!voiceSelect) return;

    try {
        const res  = await fetch(`${CONFIG.apiBase}/voices`);
        const data = await res.json();
        if (!data.success || !Array.isArray(data.voices)) {
            throw new Error(data.error || 'No voices available');
        }
        applyVoicePhrasePolicy(data.voice_phrase_policy);

        voiceSelect.innerHTML = '';
        data.voices.forEach((voice, index) => {
            const option     = document.createElement('option');
            option.value     = voice.voice_id;
            option.textContent = voice.label;
            if (index === 0) option.selected = true;
            voiceSelect.appendChild(option);
        });

        voiceSelect.addEventListener('change', () => {
            localStorage.setItem('friday_voice', voiceSelect.value);
        });

        const testVoiceBtn = document.getElementById('testVoiceBtn');
        if (testVoiceBtn) {
            testVoiceBtn.addEventListener('click', () => {
                speakText('Hello, this is a test of the selected voice.');
            });
        }

        const savedVoice = localStorage.getItem('friday_voice');
        if (savedVoice && data.voices.some((v) => v.voice_id === savedVoice)) {
            voiceSelect.value = savedVoice;
        }
    } catch (error) {
        console.error('[Settings] Voice catalog error:', error);
        voiceSelect.innerHTML = '<option value="friday">FRIDAY Local</option>';
    }
}

function applyVoicePhrasePolicy(policy = null) {
    if (!policy || typeof policy !== 'object') return;
    if (Array.isArray(policy.tts_interrupt_phrases))
        voicePhrasePolicy.ttsInterruptPhrases = new Set(policy.tts_interrupt_phrases);
    if (Array.isArray(policy.interrupt_stop_objects))
        voicePhrasePolicy.interruptStopObjects = new Set(policy.interrupt_stop_objects);
    if (Array.isArray(policy.interrupt_action_prefixes))
        voicePhrasePolicy.interruptActionPrefixes = policy.interrupt_action_prefixes.slice();
    if (Array.isArray(policy.probable_interrupt_stems))
        voicePhrasePolicy.probableInterruptStems = policy.probable_interrupt_stems.slice();
}

function getSelectedVoiceId() {
    const voiceSelect = document.getElementById('voiceSelect');
    return voiceSelect?.value || localStorage.getItem('friday_voice') || 'friday';
}

// ── Init (called by bootstrap.js DOMContentLoaded) ───────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    initTemperatureSlider();
}, { once: true });
