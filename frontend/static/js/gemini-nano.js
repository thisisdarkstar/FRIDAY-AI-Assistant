/**
 * Chrome Gemini Nano browser-side LLM integration.
 *
 * Uses Chrome's LanguageModel Prompt API when available, with legacy fallbacks
 * for older Canary/Dev builds.
 */

function _getLanguageModelApi() {
    return window.LanguageModel || (window.ai && window.ai.languageModel) || null;
}

const GEMINI_NANO_OPTIONS = {
    expectedInputs: [{ type: 'text', languages: ['en'] }],
    expectedOutputs: [{ type: 'text', languages: ['en'] }],
};

/**
 * Check whether Gemini Nano is available in this browser.
 * Returns { available: bool, reason: string|null }.
 */
async function checkGeminiNanoAvailability() {
    const lm = _getLanguageModelApi();
    const legacyAi = window.ai && window.ai.canCreateTextSession;

    if (!lm && !legacyAi) {
        return {
            available: false,
            reason: 'API not found. Enable "Prompt API for Gemini Nano" at chrome://flags and use Chrome Canary/Dev.',
        };
    }
    try {
        let status;
        if (lm) {
            if (lm.availability) {
                status = await lm.availability(GEMINI_NANO_OPTIONS);
            } else if (lm.capabilities) {
                const caps = await lm.capabilities();
                status = caps.available || caps;
            }
        } else {
            status = await window.ai.canCreateTextSession();
        }
        if (status === 'readily' || status === 'available') {
            return { available: true, reason: null };
        }
        if (status === 'downloadable' || status === 'downloading') {
            return {
                available: false,
                downloadable: true,
                reason: `Model is ${status}. Chrome may need a user-initiated download first.`,
            };
        }
        return { available: false, reason: `Status: ${status}` };
    } catch (err) {
        return { available: false, reason: err.message || String(err) };
    }
}

let _geminiSession = null;
let _geminiSessionSystemText = null;

/**
 * Get or create a Gemini Nano session. If system text changes a new session
 * is created so the model always has the freshest context (date/time, etc.).
 */
function _initialPrompts(systemText, messages = []) {
    const prompts = [];
    if (systemText) {
        prompts.push({ role: 'system', content: systemText });
    }
    for (const msg of messages || []) {
        if (msg?.role === 'user' || msg?.role === 'assistant') {
            prompts.push({ role: msg.role, content: String(msg.content || '').slice(0, 800) });
        }
    }
    return prompts;
}

async function _getOrCreateGeminiSession(systemText, messages = []) {
    if (_geminiSession && _geminiSessionSystemText === systemText) {
        return _geminiSession;
    }
    // Destroy stale session before creating a new one.
    if (_geminiSession && typeof _geminiSession.destroy === 'function') {
        try { _geminiSession.destroy(); } catch (_) {}
    }
    _geminiSession = null;
    _geminiSessionSystemText = null;

    const lm = _getLanguageModelApi();
    if (lm) {
        const opts = {
            ...GEMINI_NANO_OPTIONS,
            initialPrompts: _initialPrompts(systemText, messages),
        };
        _geminiSession = await lm.create(opts);
    } else if (window.ai && window.ai.canCreateTextSession) {
        // Legacy API — system prompts not supported; silently ignore.
        _geminiSession = await window.ai.createTextSession();
    } else {
        throw new Error('Gemini Nano API unavailable');
    }
    _geminiSessionSystemText = systemText || null;
    return _geminiSession;
}

/**
 * Build the current request. Session creation handles system/short history
 * through initialPrompts, so only request-local context belongs here.
 */
function _buildRequestPrompt(context) {
    const query = context.query || '';
    const metadata = context.metadata || {};
    const dateLine = metadata.date ? `Today is ${metadata.date}${metadata.time ? `, ${metadata.time}` : ''}.\n` : '';
    return `${dateLine}${query}`;
}

/**
 * Stream a Gemini Nano response for the given context.
 *
 * @param {object}   context   - { system, history, query } from the backend handoff
 * @param {function} onChunk   - called with each new delta string
 * @param {function} onDone    - called with the complete response text when done
 * @param {function} onError   - called with an error message string on failure
 */
async function streamGeminiNano(context, onChunk, onDone, onError) {
    try {
        const systemText = context.system || '';
        const messages = context.messages || [];

        const session = await _getOrCreateGeminiSession(systemText, messages);
        const promptText = _buildRequestPrompt(context);

        if (session.promptStreaming) {
            const stream = session.promptStreaming(promptText);
            let currentText = '';
            let fullText = '';
            for await (const chunk of stream) {
                // Chrome's streaming API returns cumulative text, so we emit only
                // the new delta on each iteration.
                let delta;
                if (currentText.length > 0 && chunk.startsWith(currentText)) {
                    delta = chunk.substring(currentText.length);
                    currentText = chunk;
                } else {
                    delta = chunk;
                    currentText += chunk;
                }
                fullText += delta;
                onChunk(delta);
            }
            onDone(fullText);
        } else {
            // Non-streaming fallback
            const response = await session.prompt(promptText);
            onChunk(response);
            onDone(response);
        }
    } catch (err) {
        // Session may be stale; reset so the next call creates a fresh one.
        _geminiSession = null;
        _geminiSessionSystemText = null;
        onError(err.message || String(err));
    }
}
