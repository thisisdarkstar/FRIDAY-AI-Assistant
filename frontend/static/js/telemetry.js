const telemetry = (() => {
    const API = `${CONFIG.apiBase}/telemetry`;
    const queue = [];
    let flushing = false;

    function send(payload) {
        try {
            fetch(API, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload),
                keepalive: true,
            }).catch(() => {});
        } catch (_) {}
    }

    function flush() {
        if (flushing || queue.length === 0) return;
        flushing = true;
        const batch = queue.splice(0);
        send({batch: batch.map(p => p.meta ? p : {...p, meta: {}})});
        flushing = false;
    }

    function enqueue(category, label, duration_ms, meta) {
        queue.push({category, label, duration_ms, ...(meta || {})});
        if (queue.length >= 10) flush();
    }

    setInterval(flush, 5000);

    return {
        record(category, label, duration_ms, meta) {
            enqueue(category, label, duration_ms, meta);
        },
        recordNow(category, label, meta) {
            enqueue(category, label, 0, meta);
        },
        flush,
    };
})();
