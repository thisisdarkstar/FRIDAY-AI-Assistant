import React, { useEffect } from 'react';
import { AlertCircle, X } from 'lucide-react';

interface ErrorToastProps {
  message: string | null;
  onDismiss: () => void;
  autoHideMs?: number;
}

/** Small transient error surface so failures are visible instead of only in the console. */
export const ErrorToast: React.FC<ErrorToastProps> = ({ message, onDismiss, autoHideMs = 6000 }) => {
  useEffect(() => {
    if (!message) return;
    const t = setTimeout(onDismiss, autoHideMs);
    return () => clearTimeout(t);
  }, [message, autoHideMs, onDismiss]);

  if (!message) return null;

  return (
    <div className="fixed bottom-4 right-4 z-50 max-w-sm" role="alert">
      <div className="flex items-start gap-2.5 rounded-xl border border-rose-500/50 bg-rose-950/90 px-4 py-3 shadow-2xl backdrop-blur-md">
        <AlertCircle className="w-4 h-4 text-rose-400 mt-0.5 flex-shrink-0" />
        <span className="flex-1 text-xs text-rose-100 leading-relaxed">{message}</span>
        <button onClick={onDismiss} className="text-rose-300 hover:text-white transition-colors" aria-label="Dismiss error">
          <X className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
};
