/**
 * FRIDAY dashboard startup orchestration.
 */

async function loadStartupBriefing() {
    try {
        const res = await fetch(`${CONFIG.apiBase}/briefing`);
        const data = await res.json();
        if (data.success && data.text) {
            showResponse(data.text);
            if (typeof speakText === 'function') {
                speakText(data.speech || data.text);
            }
        }
    } catch (err) {
        console.warn('[Briefing] Could not load startup briefing:', err);
    }
}

if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/static/sw.js')
        .then(() => console.log('[SW] Registered'))
        .catch((e) => console.warn('[SW] Registration failed:', e));
}

document.addEventListener('DOMContentLoaded', () => {
    console.log('[JS] DOM loaded, initializing...');
    initUI();
    initEventListeners();
    initActivityTabs();
    startSystemPolling();

    loadHistory();
    loadArtifacts();
    loadScreenshots();

    document.getElementById('clearHistory')?.addEventListener('click', clearHistory);
    document.getElementById('refreshArtifacts')?.addEventListener('click', loadArtifacts);

    loadVoiceCatalog();
    loadSettings();
    startTtsStatusPolling();
    startSttWatchdog();
    loadHealthStatus();
    setInterval(loadHealthStatus, 30000);

    // Show startup briefing in the response area after a short delay
    // so the UI has fully rendered first.
    setTimeout(loadStartupBriefing, 800);

    console.log('[JS] Initialization complete');
});

window.addEventListener('load', () => {
    loadScreenshots();
});
