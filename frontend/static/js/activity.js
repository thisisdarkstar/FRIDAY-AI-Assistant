/**
 * FRIDAY command activity, history, artifacts, and shared HTML escaping.
 * Loaded after app.js so it can call the voice/TTS helpers defined there.
 */

async function sendCommand() {
    const input = document.getElementById('commandInput');
    const text = input?.value.trim();
    if (!text) return;

    input.value = '';
    await processCommand(text);
}

async function processCommand(text) {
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
    renderPendingChoices(data);
    if (Array.isArray(data?.artifacts) && data.artifacts.length > 0) {
        renderArtifacts(data.artifacts);
    }

    // Optional client-side chat fallback. Backend routing/safety remains
    // authoritative; this is only used for safe conversational responses.
    if (data.client_llm?.provider === 'chrome-gemini-nano' && typeof streamGeminiNano === 'function') {
        showResponse('Thinking…');
        let accumulated = '';
        streamGeminiNano(
            data.client_llm,
            (chunk) => {
                accumulated += chunk;
                showResponse(accumulated);
            },
            (fullText) => {
                showResponse(fullText);
                if (typeof speakText === 'function' && fullText) speakText(fullText);
                syncClientLlmResult(data, fullText, 'completed');
            },
            (errMsg) => {
                showResponse(`Gemini Nano error: ${errMsg}`);
                syncClientLlmResult(data, errMsg, 'failed');
            },
        );
        return 'Thinking…';
    }

    showResponse(text);
    return text;
}

async function syncClientLlmResult(data, response, status = 'completed') {
    const context = data?.client_llm || {};
    try {
        await fetch(`${CONFIG.apiBase}/client-llm/result`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({
                request_id: data?.request_id || '',
                provider: context.provider || 'chrome-gemini-nano',
                query: context.query || data?.query || '',
                response: response || '',
                status,
                source: 'client_llm',
            }),
        });
    } catch (err) {
        console.error('[Client LLM] result sync failed:', err);
    }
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

async function clearHistory() {
    const ok = await showConfirm({
        title: 'Clear command history?',
        desc: 'All recorded commands and responses will be permanently removed. This cannot be undone.',
        confirmLabel: 'Clear all',
        danger: true,
    });
    if (!ok) return;
    localStorage.removeItem('friday_history');
    renderHistory();
    showToast('Command history cleared.', 'success', 'Cleared');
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
