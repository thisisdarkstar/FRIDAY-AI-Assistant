/**
 * FRIDAY dashboard startup orchestration.
 */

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
    console.log('[JS] Initialization complete');
});

window.addEventListener('load', () => {
    loadScreenshots();
});
