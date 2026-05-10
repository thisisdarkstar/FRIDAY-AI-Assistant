/**
 * FRIDAY health and diagnostics panel.
 * Loaded after app.js so it can reuse CONFIG and escaping helpers.
 */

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
    const runtime = data.runtime || {};
    const tools = data.tools || {};
    const reminders = data.reminders || {};
    const voiceState = data.voice_state || 'unknown';
    const lastIgnored = data.voice?.last_ignored || null;
    const ttsRuntime = tts.runtime || {};
    const lastIgnoredText = lastIgnored
        ? `${lastIgnored.reason || 'ignored'}: ${lastIgnored.normalized_text || lastIgnored.raw_text || ''}`.trim()
        : '';

    const ok = (v) => v
        ? '<span class="diag-badge diag-ok">OK</span>'
        : '<span class="diag-badge diag-err">FAIL</span>';
    const na = '<span class="diag-badge diag-na">N/A</span>';

    panel.innerHTML = `
        <div class="diag-grid">
            <div class="diag-card">
                <div class="diag-title">LLM</div>
                <div class="diag-row"><span>Status</span>${ok(llm.reachable)}</div>
                <div class="diag-row"><span>Provider</span><span>${escapeHtml(llm.provider || '-')}</span></div>
                <div class="diag-row"><span>Model</span><span class="diag-mono">${escapeHtml(llm.model || '-')}</span></div>
                <div class="diag-row"><span>Endpoint</span><span class="diag-mono diag-clip">${escapeHtml(llm.endpoint || '-')}</span></div>
                ${llm.error ? `<div class="diag-error">${escapeHtml(llm.error)}</div>` : ''}
            </div>
            <div class="diag-card">
                <div class="diag-title">TTS</div>
                <div class="diag-row"><span>Status</span>${ok(tts.available)}</div>
                <div class="diag-row"><span>Voices</span><span>${Array.isArray(tts.voices) ? tts.voices.length : '-'}</span></div>
                <div class="diag-row"><span>Playing</span><span>${ttsRuntime.playing ? 'yes' : 'no'}</span></div>
                <div class="diag-row"><span>Queued</span><span>${ttsRuntime.queued ?? '-'}</span></div>
                <div class="diag-row"><span>Voice</span><span class="diag-mono">${escapeHtml(ttsRuntime.current_voice_id || '-')}</span></div>
                ${tts.error ? `<div class="diag-error">${escapeHtml(tts.error)}</div>` : ''}
            </div>
            <div class="diag-card">
                <div class="diag-title">OCR (Tesseract)</div>
                <div class="diag-row"><span>Status</span>${ocr.available ? ok(true) : na}</div>
                <div class="diag-row"><span>Path</span><span class="diag-mono diag-clip">${escapeHtml(ocr.detected_path || '-')}</span></div>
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
                <div class="diag-row"><span>Last Ignored</span><span class="diag-mono diag-clip">${escapeHtml(lastIgnoredText || '-')}</span></div>
            </div>
            <div class="diag-card">
                <div class="diag-title">Tools</div>
                <div class="diag-row"><span>Registered</span><span>${tools.total ?? '-'}</span></div>
                <div class="diag-row"><span>Schema Coverage</span><span>${
                    typeof tools.schema_coverage === 'number'
                        ? `${Math.round(tools.schema_coverage * 100)}%`
                        : '-'
                }</span></div>
                <div class="diag-row"><span>Confirmations</span><span>${Array.isArray(tools.confirmation_required) ? tools.confirmation_required.length : '-'}</span></div>
                ${Array.isArray(tools.missing_schemas) && tools.missing_schemas.length
                    ? `<div class="diag-error">Missing schemas: ${escapeHtml(tools.missing_schemas.join(', '))}</div>`
                    : ''}
            </div>
            <div class="diag-card">
                <div class="diag-title">Reminders</div>
                <div class="diag-row"><span>Pending</span><span>${reminders.pending_count ?? '-'}</span></div>
                <div class="diag-row"><span>Fired</span><span>${reminders.fired_count ?? '-'}</span></div>
                <div class="diag-row"><span>Next Due</span><span class="diag-mono diag-clip">${escapeHtml(reminders.next_due || '-')}</span></div>
            </div>
            <div class="diag-card">
                <div class="diag-title">Runtime</div>
                <div class="diag-row"><span>Python</span><span>${escapeHtml(runtime.python || '-')}</span></div>
                <div class="diag-row"><span>Env File</span><span>${runtime.env_exists ? ok(true) : na}</span></div>
                <div class="diag-row"><span>CWD</span><span class="diag-mono diag-clip">${escapeHtml(runtime.cwd || '-')}</span></div>
            </div>
        </div>
        <div class="diag-refresh-note">Auto-refreshes every 30 s · <button class="diag-refresh-btn" onclick="loadHealthStatus()">Refresh now</button></div>
    `;
}
