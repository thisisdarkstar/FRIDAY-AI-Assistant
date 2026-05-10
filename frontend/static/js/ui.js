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

/**
 * Custom confirm dialog - replaces window.confirm().
 * @param {object} opts
 * @param {string}  opts.title       - Bold heading
 * @param {string}  opts.desc        - Supporting text
 * @param {string} [opts.confirmLabel] - OK button label (default "Delete")
 * @param {boolean}[opts.danger]     - Red styling (default true)
 * @returns {Promise<boolean>}
 */
function showConfirm({ title = '', desc = '', confirmLabel = 'Delete', danger = true } = {}) {
    return new Promise((resolve) => {
        const dialog   = document.getElementById('confirmDialog');
        const titleEl  = document.getElementById('confirmDialogTitle');
        const descEl   = document.getElementById('confirmDialogDesc');
        const okBtn    = document.getElementById('confirmOk');
        const cancelBtn = document.getElementById('confirmCancel');
        const iconWrap = document.getElementById('confirmIconWrap');

        if (!dialog || !okBtn || !cancelBtn) { resolve(false); return; }

        titleEl.textContent = title;
        descEl.textContent  = desc;
        okBtn.textContent   = confirmLabel;

        if (danger) {
            iconWrap.classList.remove('accent');
            okBtn.classList.remove('accent');
        } else {
            iconWrap.classList.add('accent');
            okBtn.classList.add('accent');
        }

        dialog.classList.add('active');
        cancelBtn.focus();

        function cleanup(result) {
            dialog.classList.remove('active');
            okBtn.removeEventListener('click', onOk);
            cancelBtn.removeEventListener('click', onCancel);
            document.removeEventListener('keydown', onKey);
            resolve(result);
        }

        function onOk()     { cleanup(true);  }
        function onCancel() { cleanup(false); }
        function onKey(e) {
            if (e.key === 'Escape') { e.preventDefault(); cleanup(false); }
            if (e.key === 'Enter' && document.activeElement === okBtn) { e.preventDefault(); cleanup(true); }
        }

        okBtn.addEventListener('click', onOk);
        cancelBtn.addEventListener('click', onCancel);
        document.addEventListener('keydown', onKey);

        // Click outside the box cancels
        dialog.addEventListener('click', function outsideClick(e) {
            if (e.target === dialog) {
                dialog.removeEventListener('click', outsideClick);
                cleanup(false);
            }
        });
    });
}

/**
 * Show a toast notification.
 * @param {string} message
 * @param {'success'|'error'|'info'} [type]
 * @param {string} [title]
 * @param {number} [durationMs]
 */
function showToast(message, type = 'success', title = '', durationMs = 3200) {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const icons = {
        success: '<svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"></polyline></svg>',
        error:   '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>',
        info:    '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>',
    };
    const defaultTitles = { success: 'Done', error: 'Error', info: 'Notice' };

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${icons[type] || icons.info}</span>
        <div class="toast-body">
            <div class="toast-title">${escapeHtml(title || defaultTitles[type] || 'Notice')}</div>
            <div class="toast-msg">${escapeHtml(message)}</div>
        </div>
    `;
    container.appendChild(toast);

    function dismiss() {
        toast.classList.add('toast-leaving');
        toast.addEventListener('animationend', () => toast.remove(), { once: true });
    }

    const timer = setTimeout(dismiss, durationMs);
    toast.addEventListener('click', () => { clearTimeout(timer); dismiss(); });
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
