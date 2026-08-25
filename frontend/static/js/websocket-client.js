/**
 * FRIDAY Real-time WebSocket Client
 * Connects to ws://{host}:{port}/ws for bi-directional live telemetry, tool events, and voice states.
 */

class FridayWebSocketClient {
    constructor() {
        this.ws = null;
        this.reconnectInterval = 3000;
        this.reconnectTimer = null;
        this.isConnecting = false;
        this.listeners = new Map();
    }

    connect() {
        if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
            return;
        }

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host || '127.0.0.1:9999';
        const wsUrl = `${protocol}//${host}/ws`;

        console.log(`[FridayWS] Connecting to ${wsUrl}...`);
        this.isConnecting = true;

        try {
            this.ws = new WebSocket(wsUrl);

            this.ws.onopen = () => {
                console.log('[FridayWS] Connected successfully.');
                this.isConnecting = false;
                if (this.reconnectTimer) {
                    clearTimeout(this.reconnectTimer);
                    this.reconnectTimer = null;
                }
                this._emit('connected', {});
            };

            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this._handleMessage(data);
                } catch (e) {
                    console.debug('[FridayWS] Non-JSON payload:', event.data);
                }
            };

            this.ws.onclose = () => {
                console.warn('[FridayWS] Disconnected. Reconnecting in 3s...');
                this.isConnecting = false;
                this._emit('disconnected', {});
                this._scheduleReconnect();
            };

            this.ws.onerror = (err) => {
                console.error('[FridayWS] WebSocket error:', err);
                this.ws?.close();
            };

        } catch (err) {
            console.error('[FridayWS] Connection exception:', err);
            this._scheduleReconnect();
        }
    }

    _scheduleReconnect() {
        if (this.reconnectTimer) return;
        this.reconnectTimer = setTimeout(() => {
            this.reconnectTimer = null;
            this.connect();
        }, this.reconnectInterval);
    }

    _handleMessage(data) {
        const type = data.type || data.event || 'message';
        const payload = data.data || data.payload || data;

        // Visual Tool Execution Indicator
        if (type === 'tool_call') {
            const toolName = payload.tool || payload.name || 'system tool';
            showToast(`Executing tool: ${toolName}...`, 'info', '⚡ Action Running', 2000);
            const statusEl = document.getElementById('responseText');
            if (statusEl) statusEl.textContent = `⚡ Executing tool: ${toolName}...`;
        } else if (type === 'tool_result') {
            const toolName = payload.tool || payload.name || 'system tool';
            console.log(`[FridayWS] Tool completed: ${toolName}`);
        } else if (type === 'voice_state') {
            if (payload.state === 'speaking' && typeof startVoiceWaveform === 'function') {
                startVoiceWaveform();
            } else if (payload.state === 'idle' && typeof stopVoiceWaveform === 'function') {
                stopVoiceWaveform();
            }
        }

        this._emit(type, payload);
    }

    on(event, callback) {
        if (!this.listeners.has(event)) {
            this.listeners.set(event, []);
        }
        this.listeners.get(event).push(callback);
    }

    _emit(event, data) {
        const handlers = this.listeners.get(event) || [];
        for (const handler of handlers) {
            try {
                handler(data);
            } catch (e) {
                console.error(`[FridayWS] Error in listener for ${event}:`, e);
            }
        }
    }

    send(type, data = {}) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type, data }));
        } else {
            console.warn('[FridayWS] Cannot send message, WebSocket not connected.');
        }
    }
}

// Global instance
const fridayWS = new FridayWebSocketClient();

document.addEventListener('DOMContentLoaded', () => {
    fridayWS.connect();
});
