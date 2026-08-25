/**
 * FRIDAY Settings, Model Catalog, Groq Cloud, and Voice Configuration.
 */

// ── Provider selection toggle ──────────────────────────────────────────────────

function initProviderToggle() {
    const providerSelect = document.getElementById('providerSelect');
    const groqSection = document.getElementById('groqSection');
    const localSection = document.getElementById('localLlmSection');

    if (!providerSelect) return;

    function updateVisibility() {
        const val = providerSelect.value;
        if (val === 'groq') {
            if (groqSection) groqSection.style.display = 'block';
            if (localSection) localSection.style.display = 'none';
        } else {
            if (groqSection) groqSection.style.display = 'none';
            if (localSection) localSection.style.display = 'block';
        }
    }

    providerSelect.addEventListener('change', updateVisibility);
    updateVisibility();
}

// ── Update Header Provider Badge ──────────────────────────────────────────────

function updateHeaderProviderBadge(provider, model) {
    const providerText = document.getElementById('providerText');
    const providerIcon = document.getElementById('providerIcon');
    const providerSummary = document.getElementById('providerSummary');

    if (!providerText || !providerIcon) return;

    if (provider === 'groq') {
        providerIcon.textContent = '⚡';
        providerText.textContent = `Groq (${model || 'gpt-oss-120b'})`;
        if (providerSummary) {
            providerSummary.style.background = 'rgba(245, 158, 11, 0.15)';
            providerSummary.style.color = '#f59e0b';
            providerSummary.style.borderColor = 'rgba(245, 158, 11, 0.3)';
        }
    } else {
        providerIcon.textContent = '🦙';
        providerText.textContent = `Ollama (${model || 'qwen2.5'})`;
        if (providerSummary) {
            providerSummary.style.background = 'rgba(57, 197, 187, 0.15)';
            providerSummary.style.color = '#39c5bb';
            providerSummary.style.borderColor = 'rgba(57, 197, 187, 0.3)';
        }
    }
}

// ── Load Settings ─────────────────────────────────────────────────────────────

async function loadSettings() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`);
        const data = await res.json();

        const providerSelect = document.getElementById('providerSelect');
        const groqApiKey = document.getElementById('groqApiKey');
        const groqModelSelect = document.getElementById('groqModelSelect');
        const groqKeyStatus = document.getElementById('groqKeyStatus');
        const endpointInput = document.getElementById('apiEndpoint');
        const modelSelect = document.getElementById('modelSelect');

        if (providerSelect && data.active_provider) {
            providerSelect.value = data.active_provider;
        }

        if (groqModelSelect && data.groq_model) {
            groqModelSelect.value = data.groq_model;
        }

        if (groqKeyStatus) {
            if (data.has_groq_key) {
                groqKeyStatus.textContent = `Key configured: ${data.groq_api_key_preview || 'Active'}`;
                groqKeyStatus.style.color = '#39c5bb';
            } else {
                groqKeyStatus.textContent = 'No Groq API key set. Paste key above to activate.';
                groqKeyStatus.style.color = '#8a99ad';
            }
        }

        if (endpointInput && data.llm_endpoint) {
            endpointInput.value = data.llm_endpoint;
        }

        if (modelSelect && data.llm_model) {
            modelSelect.value = data.llm_model;
        }

        updateHeaderProviderBadge(data.active_provider, data.active_model);
        initProviderToggle();

        console.log('[Settings] Loaded:', data);
    } catch (e) {
        console.error('[Settings] Load error:', e);
    }
}

// ── Save Settings ─────────────────────────────────────────────────────────────

async function saveSettings() {
    const providerSelect = document.getElementById('providerSelect');
    const groqApiKey = document.getElementById('groqApiKey');
    const groqModelSelect = document.getElementById('groqModelSelect');
    const endpointInput = document.getElementById('apiEndpoint');
    const modelSelect = document.getElementById('modelSelect');
    const tempSlider = document.getElementById('temperatureSlider');
    const maxTokInput = document.getElementById('maxTokensInput');
    const languageSelect = document.getElementById('languageSelect');

    const provider = providerSelect?.value || 'ollama';

    const payload = {
        llm_provider: provider,
        groq_api_key: groqApiKey?.value?.trim() || '',
        groq_model: groqModelSelect?.value || 'openai/gpt-oss-120b',
        llm_endpoint: endpointInput?.value?.trim() || 'http://localhost:11434/v1',
        llm_model: modelSelect?.value || 'qwen2.5:1.5b',
        temperature: tempSlider ? parseFloat(tempSlider.value) : 0.7,
        max_tokens: maxTokInput ? parseInt(maxTokInput.value, 10) : 2048,
        language: languageSelect?.value || 'en',
    };

    try {
        const res = await fetch(`${CONFIG.apiBase}/settings`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify(payload),
        });

        const data = await res.json();
        if (data.success) {
            showToast(data.message || 'Settings saved successfully!', 'success', 'Saved');
            updateHeaderProviderBadge(data.active_provider, data.active_model);
            if (groqApiKey && groqApiKey.value) {
                groqApiKey.value = ''; // clear input after saving
            }
            await loadSettings();
        } else {
            showToast(data.error || 'Failed to save settings.', 'error', 'Error');
        }
    } catch (e) {
        console.error('[Settings] Save error:', e);
        showToast('Could not save settings.', 'error', 'Error');
    }
}

// ── Test LLM Connection ───────────────────────────────────────────────────────

async function initTestLlmConnection() {
    const btn = document.getElementById('testLlmBtn');
    const resultDiv = document.getElementById('llmTestResult');

    if (!btn || !resultDiv) return;

    btn.addEventListener('click', async () => {
        btn.disabled = true;
        btn.textContent = '⏳ Testing connection...';
        resultDiv.style.display = 'block';
        resultDiv.style.background = 'rgba(255, 255, 255, 0.05)';
        resultDiv.style.color = '#8a99ad';
        resultDiv.textContent = 'Sending test request to model...';

        try {
            const res = await fetch(`${CONFIG.apiBase}/test-llm`, { method: 'POST' });
            const data = await res.json();

            if (data.success) {
                resultDiv.style.background = 'rgba(57, 197, 187, 0.15)';
                resultDiv.style.color = '#39c5bb';
                resultDiv.innerHTML = `<strong>✅ Success!</strong> ${data.provider.toUpperCase()} (${data.model}) responded in <strong>${data.latency_ms}ms</strong>.<br/><em>"${data.response}"</em>`;
            } else {
                resultDiv.style.background = 'rgba(239, 68, 68, 0.15)';
                resultDiv.style.color = '#ef4444';
                resultDiv.innerHTML = `<strong>❌ Connection Failed:</strong> ${data.error || 'Could not connect.'}<br/><small>Make sure ${data.provider.toUpperCase()} is running or your API key is valid.</small>`;
            }
        } catch (e) {
            resultDiv.style.background = 'rgba(239, 68, 68, 0.15)';
            resultDiv.style.color = '#ef4444';
            resultDiv.textContent = `❌ Error: ${e.message}`;
        } finally {
            btn.disabled = false;
            btn.textContent = '⚡ Test Model Connection';
        }
    });
}

// ── Initialize Temperature Slider ─────────────────────────────────────────────

function initTemperatureSlider() {
    const slider = document.getElementById('temperatureSlider');
    const label = document.getElementById('temperatureValue');
    if (!slider || !label) return;
    slider.addEventListener('input', () => {
        label.textContent = parseFloat(slider.value).toFixed(2);
    });
}

// ── Voice Catalog ─────────────────────────────────────────────────────────────

async function loadVoiceCatalog() {
    const voiceSelect = document.getElementById('voiceSelect');
    if (!voiceSelect) return;

    try {
        const res = await fetch(`${CONFIG.apiBase}/voices`);
        const data = await res.json();
        if (data.success && Array.isArray(data.voices)) {
            voiceSelect.innerHTML = '';
            data.voices.forEach((v) => {
                const opt = document.createElement('option');
                opt.value = v.id;
                opt.textContent = v.name;
                voiceSelect.appendChild(opt);
            });
        }
    } catch (e) {
        console.error('[VoiceCatalog] Load error:', e);
    }
}

// ── Bootstrap Settings ────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    loadSettings();
    loadVoiceCatalog();
    initTemperatureSlider();
    initTestLlmConnection();

    const saveBtn = document.getElementById('saveLlmSettings');
    if (saveBtn) {
        saveBtn.addEventListener('click', saveSettings);
    }

    const settingsBtn = document.getElementById('settingsBtn');
    const settingsModal = document.getElementById('settingsModal');
    const closeSettings = document.getElementById('closeSettings');

    if (settingsBtn && settingsModal) {
        settingsBtn.addEventListener('click', () => {
            loadSettings();
            settingsModal.classList.add('active');
        });
    }

    if (closeSettings && settingsModal) {
        closeSettings.addEventListener('click', () => {
            settingsModal.classList.remove('active');
        });
    }
});
