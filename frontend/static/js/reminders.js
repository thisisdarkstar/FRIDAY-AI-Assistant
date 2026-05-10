/**
 * FRIDAY reminders panel — live countdown, cancel support, auto-refresh.
 */

let _reminderCountdownInterval = null;
let _reminderData = [];

function _formatCountdown(seconds) {
    if (seconds == null) return '—';
    if (seconds <= 0)    return 'Firing...';
    const d = Math.floor(seconds / 86400);
    const h = Math.floor((seconds % 86400) / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    if (d > 0) return `${d}d ${h}h`;
    if (h > 0) return `${h}h ${m}m`;
    if (m > 0) return `${m}m ${s}s`;
    return `${s}s`;
}

function _urgencyClass(seconds) {
    if (seconds == null || seconds > 300) return '';
    if (seconds <= 60)  return 'reminder-urgent';
    return 'reminder-soon';
}

function _renderReminders() {
    const list = document.getElementById('remindersList');
    const badge = document.getElementById('remindersBadge');
    if (!list) return;

    const now = Math.floor(Date.now() / 1000);

    if (!_reminderData.length) {
        list.innerHTML = '<p class="empty-reminders">No active reminders</p>';
        if (badge) { badge.textContent = ''; badge.hidden = true; }
        return;
    }

    if (badge) { badge.textContent = _reminderData.length; badge.hidden = false; }

    list.innerHTML = _reminderData.map(r => {
        const sec = r._localSeconds != null ? Math.max(0, r._localSeconds) : r.seconds_left;
        const urgency = _urgencyClass(sec);
        const timeStr = r.fire_at
            ? new Date(r.fire_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            : '';
        return `
        <div class="reminder-item ${urgency}" data-id="${escapeHtml(r.id)}">
            <div class="reminder-body">
                <div class="reminder-message">${escapeHtml(r.message)}</div>
                <div class="reminder-meta">
                    ${timeStr ? `<span class="reminder-time">${timeStr}</span>` : ''}
                    <span class="reminder-countdown" data-id="${escapeHtml(r.id)}">${_formatCountdown(sec)}</span>
                </div>
            </div>
            <button class="reminder-cancel-btn icon-btn danger" type="button"
                    data-reminder-id="${escapeHtml(r.id)}" title="Cancel reminder" aria-label="Cancel reminder">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
            </button>
        </div>`;
    }).join('');

    list.querySelectorAll('.reminder-cancel-btn').forEach(btn => {
        btn.addEventListener('click', () => cancelReminder(btn.dataset.reminderId));
    });
}

function _tickCountdowns() {
    _reminderData.forEach(r => {
        if (r._localSeconds != null) r._localSeconds = Math.max(0, r._localSeconds - 1);
    });
    const badges = document.querySelectorAll('.reminder-countdown');
    badges.forEach(el => {
        const r = _reminderData.find(x => x.id === el.dataset.id);
        if (!r) return;
        const sec = r._localSeconds != null ? r._localSeconds : r.seconds_left;
        el.textContent = _formatCountdown(sec);
        const item = el.closest('.reminder-item');
        if (item) {
            item.classList.toggle('reminder-urgent', sec != null && sec <= 60);
            item.classList.toggle('reminder-soon',   sec != null && sec > 60 && sec <= 300);
        }
    });
}

async function loadReminders() {
    try {
        const res = await fetch('/api/reminders');
        const data = await res.json();
        if (!data.success) throw new Error(data.error || 'Failed');
        _reminderData = (data.reminders || []).map(r => ({
            ...r,
            _localSeconds: r.seconds_left,
        }));
        _renderReminders();
    } catch (err) {
        console.warn('[Reminders] Load error:', err);
        const list = document.getElementById('remindersList');
        if (list) list.innerHTML = '<p class="empty-reminders">Could not load reminders</p>';
    }
}

async function cancelReminder(id) {
    const ok = await showConfirm({
        title: 'Cancel reminder?',
        desc: 'This reminder will be permanently removed.',
        confirmLabel: 'Cancel reminder',
        danger: true,
    });
    if (!ok) return;
    try {
        await fetch(`/api/reminders/${encodeURIComponent(id)}/cancel`, {
            method: 'POST',
            headers: apiJsonHeaders(),
        });
        showToast('Reminder cancelled.', 'success', 'Cancelled');
        await loadReminders();
    } catch (err) {
        console.error('[Reminders] Cancel error:', err);
        showToast('Could not cancel reminder.', 'error', 'Error');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // Start countdown ticker
    _reminderCountdownInterval = setInterval(_tickCountdowns, 1000);

    // Auto-refresh data every 30s
    setInterval(loadReminders, 30_000);

    // Load when tab is clicked
    document.querySelectorAll('[data-activity-tab="reminders"]').forEach(tab => {
        tab.addEventListener('click', loadReminders);
    });

    document.getElementById('refreshReminders')?.addEventListener('click', loadReminders);

    // Initial load to populate badge count even before tab is opened
    loadReminders();
});
