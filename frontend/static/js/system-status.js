/**
 * FRIDAY dashboard system status polling and slider controls.
 */

function startSystemPolling() {
    updateSystemStatus();
    setInterval(updateSystemStatus, CONFIG.refreshInterval);
}

function updateSystemStatus() {
    fetch('/api/system')
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                document.getElementById('volumeSlider').value = data.volume;
                document.getElementById('volumeValue').textContent = data.volume + '%';
                document.getElementById('brightnessSlider').value = data.brightness;
                document.getElementById('brightnessValue').textContent = data.brightness + '%';
                document.getElementById('cpuBar').style.width = data.cpu + '%';
                document.getElementById('cpuValue').textContent = Math.round(data.cpu) + '%';
                document.getElementById('ramBar').style.width = data.ram + '%';
                document.getElementById('ramValue').textContent = Math.round(data.ram) + '%';
                document.getElementById('batteryBar').style.width = data.battery + '%';
                document.getElementById('batteryValue').textContent = data.battery + '%';
            }
        })
        .catch(err => console.error('System status error:', err));
}

async function setVolume(level, persist = false) {
    try {
        await fetch(`${CONFIG.apiBase}/volume`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ level: parseInt(level) })
        });
    } catch (err) {
        console.error('Volume error:', err);
    }
}

async function setBrightness(level, persist = false) {
    try {
        await fetch(`${CONFIG.apiBase}/brightness`, {
            method: 'POST',
            headers: apiJsonHeaders(),
            body: JSON.stringify({ level: parseInt(level) })
        });
    } catch (err) {
        console.error('Brightness error:', err);
    }
}

function debounce(func, wait) {
    let timeout;
    return function (...args) {
        clearTimeout(timeout);
        setTimeout(() => func.apply(this, args), wait);
    };
}
