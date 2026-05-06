/**
 * FRIDAY voice status and globe visualizer.
 */

function _updateHeaderStatus() {
    const dot = document.getElementById('agentStatusDot');
    const text = document.getElementById('agentStatusText');
    if (!dot || !text) return;

    let label, cls;
    if (isTtsPlaybackActive()) {
        label = 'Speaking'; cls = 'speaking';
    } else if (state.listeningForCommand) {
        label = 'Awaiting command'; cls = 'command';
    } else if (state.fridayListening) {
        label = 'Listening'; cls = 'listening';
    } else {
        label = 'Idle'; cls = '';
    }

    text.textContent = label;
    dot.className = 'status-dot' + (cls ? ' ' + cls : '');
}

function flashVoiceStatus(text) {
    const voiceStatus = document.getElementById('voiceStatus');
    const statusText = voiceStatus?.querySelector('.status-text');
    if (statusText) statusText.textContent = text;
    _updateHeaderStatus();
}

const VOICE_COLOR_PALETTE = [
    [85, 216, 206],
    [155, 89, 182],
    [52, 152, 219],
    [80, 210, 130],
    [230, 150, 50],
    [233, 80, 155],
    [231, 100, 80],
    [200, 170, 40],
];

function voiceIdToColorIndex(voiceId) {
    let h = 0;
    for (let i = 0; i < voiceId.length; i++) {
        h = (h * 31 + voiceId.charCodeAt(i)) >>> 0;
    }
    return (h % (VOICE_COLOR_PALETTE.length - 1)) + 1;
}

function drawIdleVoiceWave() {
    const canvas = document.getElementById('voiceCanvas');
    const ctx = canvas?.getContext('2d');
    if (!ctx || !canvas) return;

    if (state.animationId) cancelAnimationFrame(state.animationId);

    const pulseRings = [];
    let lastPulseAt = 0;

    function animate() {
        if (!state.fridayListening) return;

        const dpr = window.devicePixelRatio || 1;
        const w = canvas.clientWidth || canvas.width / dpr;
        const h = canvas.clientHeight || canvas.height / dpr;
        const now = Date.now();
        const t = now / 1000;
        const cx = w / 2;
        const cy = h / 2;
        const r = Math.max(48, Math.min(w, h) * 0.32);
        const sttActivity = getSttVisualActivity();
        const idlePulse = (Math.sin(t * 1.5) + 1) / 2;

        const ttsActive = isTtsPlaybackActive();
        const colorIdx = ttsActive ? voiceIdToColorIndex(getSelectedVoiceId()) : 0;
        const [cr, cg, cb] = VOICE_COLOR_PALETTE[colorIdx];

        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.fillStyle = '#090f14';
        ctx.fillRect(0, 0, w, h);

        const glowA = (ttsActive ? 0.12 : 0.08) + idlePulse * 0.025 + sttActivity * 0.08;
        const glow = ctx.createRadialGradient(cx, cy, r * 0.2, cx, cy, r * 1.45);
        glow.addColorStop(0, `rgba(${cr}, ${cg}, ${cb}, ${glowA})`);
        glow.addColorStop(0.55, `rgba(${cr}, ${cg}, ${cb}, ${glowA * 0.35})`);
        glow.addColorStop(1, `rgba(${cr}, ${cg}, ${cb}, 0)`);
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(cx, cy, r * 1.65, 0, Math.PI * 2);
        ctx.fill();

        const pulseActive = ttsActive || state.ttsState.bargeInActive || sttActivity > 0.16;
        const pulseInterval = ttsActive ? 560 : 760;
        const pulseLife = ttsActive ? 1050 : 950;

        if (pulseActive && now - lastPulseAt > pulseInterval) {
            pulseRings.push({
                at: now,
                intensity: Math.max(0.45, sttActivity)
            });
            lastPulseAt = now;
        }

        for (let i = pulseRings.length - 1; i >= 0; i--) {
            const ring = pulseRings[i];
            const age = (now - ring.at) / pulseLife;

            if (age >= 1) {
                pulseRings.splice(i, 1);
                continue;
            }

            const alpha = (1 - age) * (0.22 + ring.intensity * 0.24);
            const pulseRadius = r * (1.03 + age * 0.42);

            ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha})`;
            ctx.lineWidth = 1.15 + (1 - age) * 0.55;
            ctx.beginPath();
            ctx.arc(cx, cy, pulseRadius, 0, Math.PI * 2);
            ctx.stroke();
        }

        ctx.save();
        ctx.translate(cx, cy);

        const rotation = t * 0.25;

        ctx.lineWidth = 1.1;
        [-0.55, 0, 0.55].forEach((lat) => {
            const ly = Math.sin(lat) * r * 0.72;
            const lxr = Math.cos(lat) * r;
            ctx.strokeStyle = `rgba(173, 186, 199, ${0.12 + idlePulse * 0.04})`;
            ctx.beginPath();
            ctx.ellipse(0, ly, lxr, r * 0.13, 0, 0, Math.PI * 2);
            ctx.stroke();
        });

        for (let i = 0; i < 5; i += 1) {
            const phase = rotation + (i * Math.PI) / 5;
            const width = Math.max(r * 0.12, Math.abs(Math.cos(phase)) * r);
            const alpha = 0.10 + Math.abs(Math.sin(phase)) * 0.08 + sttActivity * 0.04;
            ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha})`;
            ctx.beginPath();
            ctx.ellipse(0, 0, width, r, 0, 0, Math.PI * 2);
            ctx.stroke();
        }

        const corePulse = 0.5 + Math.sin(t * 2.2) * 0.5;
        const centerGlow = ctx.createRadialGradient(0, 0, 0, 0, 0, r * 0.25);
        centerGlow.addColorStop(0, `rgba(${cr}, ${cg}, ${cb}, ${0.18 + corePulse * 0.06 + sttActivity * 0.08})`);
        centerGlow.addColorStop(0.55, `rgba(${cr}, ${cg}, ${cb}, 0.08)`);
        centerGlow.addColorStop(1, `rgba(${cr}, ${cg}, ${cb}, 0)`);

        ctx.fillStyle = centerGlow;
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.25, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = `rgba(${cr}, ${cg}, ${cb}, ${0.16 + corePulse * 0.10 + sttActivity * 0.08})`;
        ctx.beginPath();
        ctx.arc(0, 0, r * 0.055, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();

        ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${0.46 + idlePulse * 0.10 + sttActivity * 0.18})`;
        ctx.lineWidth = 1.4 + sttActivity * 0.8;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.stroke();

        state.animationId = requestAnimationFrame(animate);
    }

    animate();
}
