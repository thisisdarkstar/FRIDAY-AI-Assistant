/**
 * FRIDAY dashboard UI wiring.
 */

function initUI() {
    const canvas = document.getElementById('voiceCanvas');
    if (canvas) {
        resizeCanvas(canvas);
        window.addEventListener('resize', () => resizeCanvas(canvas));
    }
}

function resizeCanvas(canvas) {
    const parent = canvas.parentElement;
    const rect = parent.getBoundingClientRect();
    const styles = window.getComputedStyle(parent);
    const paddingX = parseFloat(styles.paddingLeft || '0') + parseFloat(styles.paddingRight || '0');
    const paddingY = parseFloat(styles.paddingTop || '0') + parseFloat(styles.paddingBottom || '0');
    const width = Math.max(220, Math.floor(rect.width - paddingX));
    const height = Math.max(160, Math.floor(rect.height - paddingY));
    const dpr = window.devicePixelRatio || 1;

    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
}

function initEventListeners() {
    const stopTtsBtn = document.getElementById('stopTtsBtn');
    if (stopTtsBtn) {
        stopTtsBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            stopTtsPlayback();
            stopTtsBtn.style.display = 'none';
        });
    }

    const voiceSection = document.querySelector('.voice-section');
    if (voiceSection) {
        voiceSection.addEventListener('click', function () {
            console.log('Voice section clicked');
            toggleFridayVoice();
        });
    }

    document.getElementById('settingsBtn')?.addEventListener('click', () => {
        document.getElementById('settingsModal')?.classList.add('active');
    });

    document.getElementById('closeSettings')?.addEventListener('click', () => {
        document.getElementById('settingsModal')?.classList.remove('active');
    });

    document.getElementById('saveLlmSettings')?.addEventListener('click', saveSettings);

    document.getElementById('refreshModels')?.addEventListener('click', () => {
        loadModels();
    });

    document.getElementById('voiceSensitivity')?.addEventListener('input', (e) => {
        const val = document.getElementById('sensitivityValue');
        CONFIG.voiceSensitivity = parseInt(e.target.value, 10);
        if (val) val.textContent = e.target.value;
    });

    const commandInput = document.getElementById('commandInput');
    commandInput?.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendCommand();
    });

    document.getElementById('sendBtn')?.addEventListener('click', sendCommand);

    document.querySelectorAll('.action-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const action = btn.dataset.action;
            console.log('Quick action:', action);
            try {
                const res = await fetch(`/api/action/${action}`, {
                    method: 'POST',
                    headers: apiJsonHeaders(),
                    body: JSON.stringify({})
                });
                const data = await res.json();
                if (data.success) {
                    showResponse(data.response || `Action ${action} completed`);
                } else {
                    showResponse(`Action ${action} failed: ${data.error}`);
                }
            } catch (err) {
                console.error('Quick action error:', err);
            }
        });
    });

    const volumeSlider = document.getElementById('volumeSlider');
    volumeSlider?.addEventListener('input', debounce(() => setVolume(volumeSlider.value), 200));
    volumeSlider?.addEventListener('change', () => setVolume(volumeSlider.value, true));

    const brightnessSlider = document.getElementById('brightnessSlider');
    brightnessSlider?.addEventListener('input', debounce(() => setBrightness(brightnessSlider.value), 200));
    brightnessSlider?.addEventListener('change', () => setBrightness(brightnessSlider.value, true));
}

function initActivityTabs() {
    const tabs = Array.from(document.querySelectorAll('[data-activity-tab]'));
    const panels = Array.from(document.querySelectorAll('[data-activity-panel]'));

    if (!tabs.length || !panels.length) return;

    const activateTab = (target) => {
        tabs.forEach((tab) => {
            const active = tab.dataset.activityTab === target;
            tab.classList.toggle('active', active);
            tab.setAttribute('aria-selected', active ? 'true' : 'false');
        });

        panels.forEach((panel) => {
            const active = panel.dataset.activityPanel === target;
            panel.classList.toggle('active', active);
            panel.hidden = !active;
        });
    };

    tabs.forEach((tab) => {
        tab.addEventListener('click', () => activateTab(tab.dataset.activityTab));
    });
}
