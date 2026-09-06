import { useState, useEffect, useCallback, useRef } from 'react';

export interface ActiveTimer {
  id: string;
  message: string;
  total_seconds: number;
  remaining_seconds: number;
  run_at: string;
  created_at?: string;
  timer_type: 'timer' | 'alarm';
  is_expired?: boolean;
  is_paused?: boolean;
}

const getApiBase = () => {
  if (window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return window.location.origin || 'http://127.0.0.1:9999';
};

// Play holographic alert chime using Web Audio API (zero external assets needed)
export const playTimerChime = () => {
  try {
    const AudioContextClass = window.AudioContext || (window as any).webkitAudioContext;
    if (!AudioContextClass) return;
    const ctx = new AudioContextClass();
    const now = ctx.currentTime;

    // Harmonic beep 1 (1046.50 Hz - High C)
    const osc1 = ctx.createOscillator();
    const gain1 = ctx.createGain();
    osc1.type = 'sine';
    osc1.frequency.setValueAtTime(1046.5, now);
    osc1.frequency.exponentialRampToValueAtTime(1318.5, now + 0.15); // E6
    gain1.gain.setValueAtTime(0.25, now);
    gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.35);
    osc1.connect(gain1);
    gain1.connect(ctx.destination);
    osc1.start(now);
    osc1.stop(now + 0.35);

    // Harmonic beep 2 (1567.98 Hz - G6)
    const osc2 = ctx.createOscillator();
    const gain2 = ctx.createGain();
    osc2.type = 'sine';
    osc2.frequency.setValueAtTime(1567.98, now + 0.18);
    osc2.frequency.exponentialRampToValueAtTime(2093.0, now + 0.35); // C7
    gain2.gain.setValueAtTime(0.25, now + 0.18);
    gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.7);
    osc2.connect(gain2);
    gain2.connect(ctx.destination);
    osc2.start(now + 0.18);
    osc2.stop(now + 0.7);
  } catch {
    // AudioContext blocked or not supported in environment
  }
};

export function useActiveTimers() {
  const [timers, setTimers] = useState<ActiveTimer[]>([]);
  const expiredSetRef = useRef<Set<string>>(new Set());

  // 1. Initial Load & Background Sync
  const fetchActiveTimers = useCallback(async () => {
    try {
      const apiBase = getApiBase();
      const res = await fetch(`${apiBase}/api/timers`);
      const data = await res.json();
      if (data.success && Array.isArray(data.timers)) {
        const now = Date.now();
        const mapped: ActiveTimer[] = data.timers.map((t: any) => {
          const runTime = t.run_at ? new Date(t.run_at).getTime() : now;
          const rem =
            t.is_paused && typeof t.remaining_seconds === 'number'
              ? t.remaining_seconds
              : Math.max(0, Math.round((runTime - now) / 1000));
          return {
            id: t.id,
            message: t.message || 'Timer',
            total_seconds: t.total_seconds || rem || 60,
            remaining_seconds: rem,
            run_at: t.run_at || new Date(now + rem * 1000).toISOString(),
            created_at: t.created_at,
            timer_type: t.timer_type || 'timer',
            is_expired: rem === 0,
            is_paused: !!t.is_paused,
          };
        });
        setTimers(mapped);
      }
    } catch (err) {
      console.error('[useActiveTimers] Failed to load timers:', err);
    }
  }, []);

  useEffect(() => {
    fetchActiveTimers();
  }, [fetchActiveTimers]);

  // 2. Real-Time WebSocket Events Listener
  useEffect(() => {
    const handleTimerEvent = (e: any) => {
      const detail = e.detail;
      if (!detail) return;
      const { type, data } = detail;

      if (type === 'timer_created') {
        const now = Date.now();
        const runTime = data.run_at ? new Date(data.run_at).getTime() : now + (data.total_seconds || 60) * 1000;
        const rem = Math.max(0, Math.round((runTime - now) / 1000));
        const newTimer: ActiveTimer = {
          id: data.id,
          message: data.message || 'Timer',
          total_seconds: data.total_seconds || rem || 60,
          remaining_seconds: rem,
          run_at: data.run_at || new Date(runTime).toISOString(),
          created_at: data.created_at,
          timer_type: data.timer_type || 'timer',
          is_expired: false,
          is_paused: false,
        };

        setTimers((prev) => {
          const filtered = prev.filter((t) => t.id !== newTimer.id);
          return [...filtered, newTimer];
        });
      } else if (type === 'timer_paused') {
        if (data.id) {
          setTimers((prev) =>
            prev.map((t) =>
              t.id === data.id
                ? {
                    ...t,
                    is_paused: true,
                    remaining_seconds:
                      typeof data.remaining_seconds === 'number'
                        ? data.remaining_seconds
                        : t.remaining_seconds,
                  }
                : t
            )
          );
        }
      } else if (type === 'timer_resumed') {
        if (data.id) {
          setTimers((prev) =>
            prev.map((t) =>
              t.id === data.id
                ? {
                    ...t,
                    is_paused: false,
                    remaining_seconds:
                      typeof data.remaining_seconds === 'number'
                        ? data.remaining_seconds
                        : t.remaining_seconds,
                    run_at:
                      data.run_at ||
                      new Date(
                        Date.now() + (data.remaining_seconds || t.remaining_seconds) * 1000
                      ).toISOString(),
                  }
                : t
            )
          );
        }
      } else if (type === 'timer_cancelled') {
        if (data.id) {
          setTimers((prev) => prev.filter((t) => t.id !== data.id));
          expiredSetRef.current.delete(data.id);
        } else if (data.target === 'all') {
          setTimers([]);
          expiredSetRef.current.clear();
        }
      } else if (type === 'timer_expired' || type === 'reminder_alert') {
        const expiredId = data.id;
        if (expiredId && !expiredSetRef.current.has(expiredId)) {
          expiredSetRef.current.add(expiredId);
          playTimerChime();
        }

        setTimers((prev) =>
          prev.map((t) => {
            if (t.id === expiredId || (data.message && t.message === data.message)) {
              return { ...t, remaining_seconds: 0, is_expired: true, is_paused: false };
            }
            return t;
          })
        );
      }
    };

    window.addEventListener('friday_timer_event', handleTimerEvent);
    return () => {
      window.removeEventListener('friday_timer_event', handleTimerEvent);
    };
  }, []);

  // 3. High-Precision 1-Second Ticker (Absolute Delta against target timestamp)
  useEffect(() => {
    if (timers.length === 0) return;

    const interval = setInterval(() => {
      const now = Date.now();
      let hasStateChanges = false;

      setTimers((prev) =>
        prev.map((t) => {
          if (t.is_expired || t.is_paused) return t;

          const target = new Date(t.run_at).getTime();
          const rem = Math.max(0, Math.round((target - now) / 1000));

          if (rem === 0 && !t.is_expired) {
            hasStateChanges = true;
            if (!expiredSetRef.current.has(t.id)) {
              expiredSetRef.current.add(t.id);
              playTimerChime();
            }
            return { ...t, remaining_seconds: 0, is_expired: true };
          }

          if (rem !== t.remaining_seconds) {
            hasStateChanges = true;
            return { ...t, remaining_seconds: rem };
          }

          return t;
        })
      );
    }, 1000);

    return () => clearInterval(interval);
  }, [timers.length]);

  // 4. User Actions: Cancel, Pause, Resume, Dismiss, Extend (+1m)
  const cancelTimer = useCallback(async (id: string) => {
    setTimers((prev) => prev.filter((t) => t.id !== id));
    expiredSetRef.current.delete(id);
    try {
      const apiBase = getApiBase();
      await fetch(`${apiBase}/api/timers/${id}`, { method: 'DELETE' });
    } catch (e) {
      console.error('[useActiveTimers] Failed to delete timer on backend:', e);
    }
  }, []);

  const pauseTimer = useCallback(async (id: string) => {
    setTimers((prev) =>
      prev.map((t) => (t.id === id ? { ...t, is_paused: true } : t))
    );
    try {
      const apiBase = getApiBase();
      await fetch(`${apiBase}/api/timers/pause`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_id: id }),
      });
    } catch (e) {
      console.error('[useActiveTimers] Failed to pause timer on backend:', e);
    }
  }, []);

  const resumeTimer = useCallback(async (id: string) => {
    setTimers((prev) =>
      prev.map((t) => {
        if (t.id === id) {
          const newRunAt = new Date(Date.now() + t.remaining_seconds * 1000).toISOString();
          return { ...t, is_paused: false, run_at: newRunAt };
        }
        return t;
      })
    );
    try {
      const apiBase = getApiBase();
      await fetch(`${apiBase}/api/timers/resume`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_id: id }),
      });
    } catch (e) {
      console.error('[useActiveTimers] Failed to resume timer on backend:', e);
    }
  }, []);

  const dismissTimer = useCallback((id: string) => {
    setTimers((prev) => prev.filter((t) => t.id !== id));
    expiredSetRef.current.delete(id);
    const apiBase = getApiBase();
    fetch(`${apiBase}/api/timers/${id}`, { method: 'DELETE' }).catch(() => {});
  }, []);

  const addOneMinute = useCallback(
    async (id: string) => {
      const timer = timers.find((t) => t.id === id);
      if (!timer) return;

      const newRemaining = timer.remaining_seconds + 60;
      const newTotal = timer.total_seconds + 60;
      const newRunAt = new Date(Date.now() + newRemaining * 1000).toISOString();

      setTimers((prev) =>
        prev.map((t) =>
          t.id === id
            ? {
                ...t,
                remaining_seconds: newRemaining,
                total_seconds: newTotal,
                run_at: newRunAt,
                is_expired: false,
              }
            : t
        )
      );
      expiredSetRef.current.delete(id);

      // Re-schedule on backend
      try {
        const apiBase = getApiBase();
        await fetch(`${apiBase}/api/timers/${id}`, { method: 'DELETE' });
        await fetch(`${apiBase}/api/timers`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: timer.message, seconds: newRemaining }),
        });
      } catch (e) {
        console.error('[useActiveTimers] Failed to extend timer:', e);
      }
    },
    [timers]
  );

  return {
    timers,
    cancelTimer,
    pauseTimer,
    resumeTimer,
    dismissTimer,
    addOneMinute,
    fetchActiveTimers,
  };
}
