import React from 'react';
import { AlertTriangle, X, Check } from 'lucide-react';

export interface PendingConfirmation {
  tool: string;
  arguments?: Record<string, unknown>;
  prompt: string;
}

interface ConfirmActionModalProps {
  pending: PendingConfirmation | null;
  onConfirm: () => void;
  onCancel: () => void;
}

/**
 * Modal shown when the backend returns a pending action that needs explicit user
 * confirmation (destructive/irreversible operations: delete, shutdown, kill process, etc.).
 */
export const ConfirmActionModal: React.FC<ConfirmActionModalProps> = ({ pending, onConfirm, onCancel }) => {
  if (!pending) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="confirm-title"
    >
      <div className="w-full max-w-md mx-4 rounded-2xl border border-amber-500/40 bg-slate-900/95 shadow-2xl p-6">
        <div className="flex items-start gap-3">
          <div className="p-2 rounded-full bg-amber-500/15 border border-amber-500/40">
            <AlertTriangle className="w-5 h-5 text-amber-400" />
          </div>
          <div className="flex-1">
            <h2 id="confirm-title" className="text-sm font-bold text-amber-200 tracking-wide">
              Confirm action
            </h2>
            <p className="mt-2 text-xs text-slate-300 leading-relaxed">{pending.prompt}</p>
            <p className="mt-2 text-[11px] font-mono text-slate-500 break-words">
              {pending.tool}
              {pending.arguments && Object.keys(pending.arguments).length > 0
                ? `(${JSON.stringify(pending.arguments)})`
                : '()'}
            </p>
          </div>
        </div>

        <div className="mt-5 flex items-center justify-end gap-2">
          <button
            onClick={onCancel}
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-700 text-xs font-mono text-slate-300 hover:bg-slate-800 transition-all"
          >
            <X className="w-3.5 h-3.5" />
            Cancel
          </button>
          <button
            onClick={onConfirm}
            autoFocus
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-amber-500/90 hover:bg-amber-400 text-slate-950 text-xs font-bold transition-all"
          >
            <Check className="w-3.5 h-3.5" />
            Confirm
          </button>
        </div>
      </div>
    </div>
  );
};
