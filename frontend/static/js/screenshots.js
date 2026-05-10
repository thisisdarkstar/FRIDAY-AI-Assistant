/**
 * FRIDAY screenshots gallery.
 * Kept as a classic script so it can reuse dashboard globals from app.js.
 */

async function loadScreenshots() {
    try {
        console.log('[Screenshots] Fetching...');
        const res = await fetch('/api/screenshots');
        const data = await res.json();
        console.log('[Screenshots] Response:', data);

        const grid = document.getElementById('screenshotsGrid');

        if (!data.success || !data.files || data.files.length === 0) {
            grid.innerHTML = '<p class="empty-screenshots">No screenshots yet</p>';
            return;
        }

        const screenshotItems = await Promise.all(data.files.map(async (s) => {
            try {
                const thumbRes = await fetch(`/api/screenshots/${s.index}/thumbnail`);
                const thumbData = await thumbRes.json();
                return { ...s, thumbnail: thumbData.success ? thumbData.data : null };
            } catch {
                return { ...s, thumbnail: null };
            }
        }));

        grid.innerHTML = screenshotItems.map(s => {
            const index = Number.parseInt(s.index, 10);
            const safeName = escapeHtml(s.name || 'Screenshot');
            const safeThumbnail = s.thumbnail ? escapeHtml(s.thumbnail) : '';
            return `
            <div class="screenshot-item" data-index="${index}">
                <span class="screenshot-index">#${index}</span>
                <div class="screenshot-thumb">
                    ${safeThumbnail
                ? `<img src="${safeThumbnail}" alt="${safeName}">`
                : '<span class="thumb-placeholder">📷</span>'}
                </div>
                <div class="screenshot-name">${safeName}</div>
                <div class="screenshot-actions">
                    <button class="open-btn" type="button" data-screenshot-action="open" data-index="${index}">Open</button>
                    <button class="delete-btn" type="button" data-screenshot-action="delete" data-index="${index}">Delete</button>
                </div>
            </div>
        `;
        }).join('');
        attachScreenshotActionHandlers(grid);
    } catch (err) {
        console.error('[Screenshots] Load error:', err);
        const grid = document.getElementById('screenshotsGrid');
        if (grid) grid.innerHTML = '<p class="empty-screenshots">Error loading screenshots</p>';
    }
}

function attachScreenshotActionHandlers(grid) {
    if (!grid || grid.dataset.handlersAttached === 'true') return;
    grid.dataset.handlersAttached = 'true';
    grid.addEventListener('click', (event) => {
        if (!(event.target instanceof Element)) return;
        const button = event.target.closest('[data-screenshot-action]');
        if (!button || !grid.contains(button)) return;
        const index = Number.parseInt(button.dataset.index || '', 10);
        if (!Number.isFinite(index) || index <= 0) return;
        if (button.dataset.screenshotAction === 'open') {
            openScreenshot(index);
        } else if (button.dataset.screenshotAction === 'delete') {
            deleteScreenshot(index);
        }
    });
}

async function openScreenshot(index) {
    try {
        await fetch(`/api/screenshots/${index}/open`, { method: 'POST', headers: apiWriteHeaders() });
    } catch (err) {
        console.error('Open screenshot error:', err);
    }
}

async function deleteScreenshot(index) {
    const ok = await showConfirm({
        title: 'Delete screenshot?',
        desc: `Screenshot #${index} will be permanently deleted and cannot be recovered.`,
        confirmLabel: 'Delete',
        danger: true,
    });
    if (!ok) return;
    try {
        await fetch(`/api/screenshots/${index}/delete`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ confirmed: true })
        });
        loadScreenshots();
        showToast(`Screenshot #${index} deleted.`, 'success', 'Deleted');
    } catch (err) {
        console.error('Delete screenshot error:', err);
        showToast('Could not delete screenshot.', 'error', 'Error');
    }
}

async function deleteAllScreenshots() {
    const ok = await showConfirm({
        title: 'Delete all screenshots?',
        desc: 'Every screenshot in the gallery will be permanently removed. This action cannot be undone.',
        confirmLabel: 'Delete all',
        danger: true,
    });
    if (!ok) return;
    try {
        await fetch('/api/screenshots/delete_all', {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ confirmed: true })
        });
        loadScreenshots();
        showToast('All screenshots deleted.', 'success', 'Cleared');
    } catch (err) {
        console.error('Delete all screenshots error:', err);
        showToast('Could not delete screenshots.', 'error', 'Error');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const refreshBtn = document.getElementById('refreshScreenshots');
    if (refreshBtn) refreshBtn.addEventListener('click', loadScreenshots);

    const deleteAllBtn = document.getElementById('deleteAllScreenshots');
    if (deleteAllBtn) deleteAllBtn.addEventListener('click', deleteAllScreenshots);
});
