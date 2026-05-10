/**
 * FRIDAY settings, model catalog, and voice catalog controls.
 * Loaded after app.js so it can reuse CONFIG, apiJsonHeaders, and speakText.
 */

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

        await loadModels();

        if (modelSelect && data.model_name) modelSelect.value = data.model_name;
        if (codingModelSelect && data.coding_model) codingModelSelect.value = data.coding_model;

        console.log('[JS] Settings loaded:', data);
    } catch (e) {
        console.error('[JS] Load settings error:', e);
    }
}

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
            const msg = data.runtime_reloaded ? 'Settings saved and applied to runtime.' : 'Settings saved successfully.';
            showToast(msg, 'success', 'Saved');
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
