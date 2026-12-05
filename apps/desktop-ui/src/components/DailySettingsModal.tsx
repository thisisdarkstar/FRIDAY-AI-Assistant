import React, { useEffect, useState } from 'react';
import { X, FolderOpen, Trash2, Sparkles, Activity, CheckCircle2, AlertCircle, Plus, ClipboardCheck } from 'lucide-react';
import { getApiBase, apiPost, loadSessionToken } from '../api';

interface LearnedRule {
  id: string;
  rule: string;
  category: string;
  active: boolean;
}

interface DailyStatus {
  stt: { available: boolean; device: string; compute_type: string };
  model: { name: string; provider: string };
  second_brain: { configured: boolean; path: string };
  command_cache: { count: number; total_hits: number };
  undo_peek?: string;
  learned_rules_count?: number;
  clipboard_sentry_enabled?: boolean;
}

interface DailySettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  onRunBriefing: () => void;
}

export const DailySettingsModal: React.FC<DailySettingsModalProps> = ({
  isOpen,
  onClose,
  onRunBriefing,
}) => {
  const [status, setStatus] = useState<DailyStatus | null>(null);
  const [vaultPath, setVaultPath] = useState('');
  const [rules, setRules] = useState<LearnedRule[]>([]);
  const [newRule, setNewRule] = useState('');
  const [feedback, setFeedback] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const loadStatus = async () => {
    try {
      const [statusRes, rulesRes] = await Promise.all([
        fetch(`${getApiBase()}/api/daily/status`),
        fetch(`${getApiBase()}/api/daily/rules`),
      ]);
      const data = await statusRes.json();
      if (data.success) {
        setStatus(data);
        setVaultPath(data.second_brain?.path || '');
      }
      const rData = await rulesRes.json();
      if (rData.success && Array.isArray(rData.rules)) {
        setRules(rData.rules);
      }
    } catch {
      setFeedback('Could not load daily status.');
    }
  };

  useEffect(() => {
    if (isOpen) {
      setFeedback(null);
      loadStatus();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSaveVault = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setFeedback(null);
    try {
      const res = await apiPost('/api/daily/second-brain', {
        folder_path: vaultPath.trim(),
        create_structure: true,
      });
      const data = await res.json();
      if (data.success) {
        setFeedback(
          data.configured
            ? `Second Brain connected: ${data.path}`
            : 'Second Brain vault disconnected.'
        );
        await loadStatus();
      } else {
        setFeedback(data.error || 'Failed to configure Second Brain.');
      }
    } catch {
      setFeedback('Failed to update Second Brain vault.');
    } finally {
      setBusy(false);
    }
  };

  const handleClearCache = async () => {
    setBusy(true);
    setFeedback(null);
    try {
      const res = await apiPost('/api/daily/cache/clear', {});
      const data = await res.json();
      if (data.success) {
        setFeedback(`Cleared ${data.deleted ?? 0} cached instant commands.`);
        await loadStatus();
      }
    } catch {
      setFeedback('Failed to clear command cache.');
    } finally {
      setBusy(false);
    }
  };

  const handleToggleClipboard = async () => {
    const next = !status?.clipboard_sentry_enabled;
    setBusy(true);
    try {
      const res = await apiPost('/api/daily/clipboard-sentry', { enabled: next });
      const data = await res.json();
      if (data.success) {
        setFeedback(next ? 'Clipboard Sentry enabled.' : 'Clipboard Sentry disabled.');
        await loadStatus();
      }
    } catch {
      setFeedback('Failed to toggle Clipboard Sentry.');
    } finally {
      setBusy(false);
    }
  };

  const handleAddRule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newRule.trim()) return;
    setBusy(true);
    try {
      const res = await apiPost('/api/daily/rules', { rule: newRule.trim(), category: 'general' });
      const data = await res.json();
      if (data.success) {
        setNewRule('');
        await loadStatus();
      }
    } catch {
      setFeedback('Failed to add rule.');
    } finally {
      setBusy(false);
    }
  };

  const handleDeleteRule = async (id: string) => {
    setBusy(true);
    try {
      const token = await loadSessionToken();
      await fetch(`${getApiBase()}/api/daily/rules/${encodeURIComponent(id)}`, {
        method: 'DELETE',
        headers: token ? { 'X-Friday-Token': token } : {},
      });
      await loadStatus();
    } catch {
      setFeedback('Failed to delete rule.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 backdrop-blur-sm p-3">
      <div className="w-full max-w-md rounded-2xl border border-cyan-500/30 bg-slate-950/90 backdrop-blur-2xl shadow-2xl p-4 text-slate-100 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-800/80 pb-2.5">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-cyan-400" />
            <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-cyan-300">
              Daily Assistant &amp; Health
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/80"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Live Health Badges */}
        <div className="grid grid-cols-2 gap-2 text-[11px] font-mono">
          <div className="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800/80">
            <div className="text-slate-400 mb-1">Whisper STT</div>
            <div className="flex items-center gap-1.5 text-slate-100">
              {status?.stt.available ? (
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
              ) : (
                <AlertCircle className="w-3.5 h-3.5 text-amber-400 shrink-0" />
              )}
              <span className="truncate">
                {status ? `${status.stt.device} (${status.stt.compute_type})` : '...'}
              </span>
            </div>
          </div>

          <div className="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800/80">
            <div className="text-slate-400 mb-1">Active Router</div>
            <div className="truncate text-cyan-300">
              {status ? `${status.model.provider}:${status.model.name}` : '...'}
            </div>
          </div>
        </div>

        {/* Second Brain Vault */}
        <form onSubmit={handleSaveVault} className="space-y-2">
          <label className="flex items-center gap-1.5 text-[11px] font-mono text-slate-300">
            <FolderOpen className="w-3.5 h-3.5 text-cyan-400" />
            <span>Second Brain Markdown Vault</span>
          </label>
          <div className="flex items-center gap-2">
            <input
              type="text"
              value={vaultPath}
              onChange={(e) => setVaultPath(e.target.value)}
              placeholder="e.g. D:\Notes\SecondBrain"
              className="flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"
            />
            <button
              type="submit"
              disabled={busy}
              className="px-3 py-1.5 rounded-xl text-xs font-mono bg-cyan-500/20 border border-cyan-500/40 text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-50"
            >
              Save
            </button>
          </div>
        </form>

        {/* Learned Behavioral Rules */}
        <div className="space-y-2 pt-1 border-t border-slate-800/80">
          <div className="flex items-center justify-between text-[11px] font-mono text-slate-300">
            <span>Learned Rules ({rules.length})</span>
            <button
              type="button"
              onClick={handleToggleClipboard}
              disabled={busy}
              className={`flex items-center gap-1 px-2 py-0.5 rounded-lg border text-[10px] ${
                status?.clipboard_sentry_enabled
                  ? 'bg-emerald-500/20 border-emerald-500/40 text-emerald-200'
                  : 'bg-slate-900 border-slate-700 text-slate-400'
              }`}
              title="Monitor copied tracebacks/JSON/code for instant help"
            >
              <ClipboardCheck className="w-3 h-3" />
              Clipboard Sentry: {status?.clipboard_sentry_enabled ? 'ON' : 'OFF'}
            </button>
          </div>
          <form onSubmit={handleAddRule} className="flex items-center gap-2">
            <input
              type="text"
              value={newRule}
              onChange={(e) => setNewRule(e.target.value)}
              placeholder="e.g. Always keep answers under 2 sentences"
              className="flex-1 bg-slate-900/90 border border-slate-800 focus:border-cyan-500/60 rounded-xl px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"
            />
            <button
              type="submit"
              disabled={busy || !newRule.trim()}
              className="p-1.5 rounded-xl bg-cyan-500/20 border border-cyan-500/40 text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-40"
              title="Add Rule"
            >
              <Plus className="w-4 h-4" />
            </button>
          </form>
          {rules.length > 0 && (
            <div className="max-h-24 overflow-y-auto space-y-1 pr-1">
              {rules.map((r) => (
                <div key={r.id} className="flex items-center justify-between gap-2 px-2.5 py-1 rounded-lg bg-slate-900/70 border border-slate-800/80 text-[11px] text-slate-200">
                  <span className="truncate">{r.rule}</span>
                  <button
                    type="button"
                    onClick={() => handleDeleteRule(r.id)}
                    className="text-slate-400 hover:text-rose-300 shrink-0"
                    title="Remove rule"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Command Replay Cache & Daily Briefing */}
        <div className="flex items-center justify-between gap-2 pt-1 border-t border-slate-800/80">
          <div className="text-[11px] font-mono text-slate-400">
            Instant Cache: <span className="text-slate-200">{status?.command_cache.count ?? 0}</span> cmds (
            <span className="text-cyan-300">{status?.command_cache.total_hits ?? 0}</span> hits)
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleClearCache}
              disabled={busy}
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-xl text-[11px] font-mono bg-slate-900 border border-slate-700 text-slate-300 hover:text-rose-300 hover:border-rose-500/40"
            >
              <Trash2 className="w-3 h-3" />
              Clear
            </button>
            <button
              type="button"
              onClick={() => {
                onClose();
                onRunBriefing();
              }}
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-xl text-[11px] font-mono bg-cyan-500/20 border border-cyan-500/40 text-cyan-200 hover:bg-cyan-500/30"
            >
              <Sparkles className="w-3 h-3" />
              Briefing
            </button>
          </div>
        </div>

        {feedback && (
          <div className="text-[11px] font-mono px-3 py-2 rounded-xl bg-slate-900/90 border border-cyan-500/30 text-cyan-200">
            {feedback}
          </div>
        )}
      </div>
    </div>
  );
};
