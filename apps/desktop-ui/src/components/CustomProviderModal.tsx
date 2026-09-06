import React, { useState, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import {
  X,
  Server,
  Key,
  Globe,
  Cpu,
  Check,
  AlertCircle,
  Loader2,
  Trash2,
  Play,
  Eye,
  EyeOff,
  Sparkles,
  Pencil,
  RotateCw,
  Plus,
  Undo2,
  Tag,
  CheckCircle2,
  ChevronDown,
} from 'lucide-react';

const getApiBase = () => {
  if (window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return window.location.origin || 'http://127.0.0.1:9999';
};

export interface CustomProvider {
  id: string;
  name: string;
  base_url: string;
  model_name: string;
  models?: string[];
  has_api_key: boolean;
  masked_key?: string;
  created_at?: string;
  updated_at?: string;
}

interface CustomProviderModalProps {
  isOpen: boolean;
  onClose: () => void;
  onProviderSaved?: () => void;
  onActivateProvider?: (modelId: string, provider: string) => void;
  currentProvider?: string;
}

export const CustomProviderModal: React.FC<CustomProviderModalProps> = ({
  isOpen,
  onClose,
  onProviderSaved,
  onActivateProvider,
  currentProvider,
}) => {
  // Editing state
  const [editingProvider, setEditingProvider] = useState<CustomProvider | null>(null);

  // Form states
  const [name, setName] = useState('');
  const [baseUrl, setBaseUrl] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [modelName, setModelName] = useState('');
  const [models, setModels] = useState<string[]>([]);
  const [newModelInput, setNewModelInput] = useState('');
  const [showApiKey, setShowApiKey] = useState(false);

  // Test connection state
  const [isTesting, setIsTesting] = useState(false);
  const [testResult, setTestResult] = useState<{
    success: boolean;
    message?: string;
    error?: string;
    latency_ms?: number;
    models_found?: string[];
  } | null>(null);

  // Save / Refresh / Delete states
  const [isSaving, setIsSaving] = useState(false);
  const [savedProviders, setSavedProviders] = useState<CustomProvider[]>([]);
  const [loadingProviders, setLoadingProviders] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [refreshingId, setRefreshingId] = useState<string | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [expandedCardModels, setExpandedCardModels] = useState<Record<string, boolean>>({});

  const formRef = useRef<HTMLDivElement>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const fetchProviders = async () => {
    setLoadingProviders(true);
    try {
      const res = await fetch(`${getApiBase()}/api/custom-providers`);
      const data = await res.json();
      if (data.success && data.providers) {
        setSavedProviders(data.providers);
      }
    } catch (err) {
      console.error('Failed to load custom providers:', err);
    } finally {
      setLoadingProviders(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      fetchProviders();
      setTestResult(null);
    }
  }, [isOpen]);

  if (!isOpen || typeof document === 'undefined') return null;

  // Reset form to clean "New Provider" state
  const resetForm = () => {
    setEditingProvider(null);
    setName('');
    setBaseUrl('');
    setApiKey('');
    setModelName('');
    setModels([]);
    setNewModelInput('');
    setTestResult(null);
  };

  // Populate form with existing provider details for editing
  const handleStartEdit = (cp: CustomProvider) => {
    setEditingProvider(cp);
    setName(cp.name);
    setBaseUrl(cp.base_url);
    setModelName(cp.model_name);
    const existingModels = cp.models && cp.models.length > 0 ? [...cp.models] : [cp.model_name];
    setModels(existingModels);
    setApiKey(''); // Leave blank to retain existing key
    setTestResult(null);

    // Smooth scroll to top of modal to highlight form
    if (formRef.current) {
      formRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  // Test connection to endpoint
  const handleTestConnection = async () => {
    if (!baseUrl.trim()) {
      setTestResult({ success: false, error: 'Please enter a Base URL.' });
      return;
    }
    setIsTesting(true);
    setTestResult(null);

    try {
      const res = await fetch(`${getApiBase()}/api/custom-providers/test`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          base_url: baseUrl.trim(),
          api_key: apiKey.trim() || undefined,
          model_name: modelName.trim() || undefined,
        }),
      });
      const data = await res.json();
      setTestResult(data);

      // Auto-populate discovered models into the models list
      if (data.success && data.models_found && data.models_found.length > 0) {
        const detected = data.models_found as string[];
        // Merge with any existing user-specified models without duplicates
        const merged = Array.from(new Set([...models, ...detected]));
        setModels(merged);

        // If no default model is set yet, pick the first discovered model
        if (!modelName.trim()) {
          setModelName(detected[0]);
        }
      }
    } catch (err: any) {
      setTestResult({
        success: false,
        error: `Network error: ${err.message || err}`,
      });
    } finally {
      setIsTesting(false);
    }
  };

  // Add custom model ID manually
  const handleAddCustomModel = () => {
    const trimmed = newModelInput.trim();
    if (!trimmed) return;
    if (!models.includes(trimmed)) {
      setModels([...models, trimmed]);
      if (!modelName.trim()) {
        setModelName(trimmed);
      }
    }
    setNewModelInput('');
  };

  // Remove model from list
  const handleRemoveModel = (modToRemove: string) => {
    const updated = models.filter((m) => m !== modToRemove);
    setModels(updated);
    if (modelName === modToRemove) {
      setModelName(updated.length > 0 ? updated[0] : '');
    }
  };

  // Save or Update Provider
  const handleSave = async (activateNow: boolean = false) => {
    if (!name.trim()) {
      alert('Please provide a provider name (e.g. "LM Studio" or "Together AI").');
      return;
    }
    if (!baseUrl.trim()) {
      alert('Please provide an endpoint Base URL (e.g. "http://localhost:1234/v1").');
      return;
    }
    const finalModelName = modelName.trim() || (models.length > 0 ? models[0] : '');
    if (!finalModelName) {
      alert('Please provide or select at least one Model ID/Name.');
      return;
    }

    setIsSaving(true);
    try {
      const payload: any = {
        name: name.trim(),
        base_url: baseUrl.trim(),
        model_name: finalModelName,
        models: models.length > 0 ? models : [finalModelName],
      };

      // If editing, include the existing provider ID
      if (editingProvider) {
        payload.id = editingProvider.id;
        // If user entered a new key, pass it; otherwise pass sentinel to keep existing
        payload.api_key = apiKey.trim() ? apiKey.trim() : '__KEEP_EXISTING__';
      } else {
        payload.api_key = apiKey.trim() || undefined;
      }

      const res = await fetch(`${getApiBase()}/api/custom-providers`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (data.success) {
        showToast(
          editingProvider
            ? `Successfully updated "${name.trim()}"!`
            : `Successfully added "${name.trim()}"!`
        );
        await fetchProviders();
        if (onProviderSaved) onProviderSaved();

        if (activateNow && onActivateProvider) {
          onActivateProvider(finalModelName, `custom:${data.provider.id}`);
          onClose();
        } else {
          resetForm();
        }
      } else {
        alert(data.error || 'Failed to save provider.');
      }
    } catch (err: any) {
      alert(`Save error: ${err.message || err}`);
    } finally {
      setIsSaving(false);
    }
  };

  // Re-fetch / refresh models for an existing provider directly
  const handleRefreshModels = async (providerId: string, providerName: string) => {
    setRefreshingId(providerId);
    try {
      const res = await fetch(`${getApiBase()}/api/custom-providers/${providerId}/refresh-models`, {
        method: 'POST',
      });
      const data = await res.json();
      if (data.success) {
        showToast(`Refreshed ${data.models_found?.length || 0} models for ${providerName}!`);
        await fetchProviders();
        if (onProviderSaved) onProviderSaved();

        // If currently editing this provider, update form models list as well
        if (editingProvider && editingProvider.id === providerId) {
          setModels(data.models_found || []);
        }
      } else {
        alert(data.error || 'Failed to refresh models.');
      }
    } catch (err: any) {
      alert(`Refresh error: ${err.message || err}`);
    } finally {
      setRefreshingId(null);
    }
  };

  // Delete Provider
  const handleDelete = async (providerId: string, providerName: string) => {
    if (!confirm(`Delete custom provider "${providerName}"?`)) return;
    setDeletingId(providerId);
    try {
      const res = await fetch(`${getApiBase()}/api/custom-providers/${providerId}`, {
        method: 'DELETE',
      });
      const data = await res.json();
      if (data.success) {
        showToast(`Deleted "${providerName}".`);
        if (editingProvider && editingProvider.id === providerId) {
          resetForm();
        }
        await fetchProviders();
        if (onProviderSaved) onProviderSaved();
      } else {
        alert(data.error || 'Failed to delete provider.');
      }
    } catch (err: any) {
      alert(`Delete error: ${err.message || err}`);
    } finally {
      setDeletingId(null);
    }
  };

  const modalContent = (
    <div
      className="fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200 font-mono"
      style={{ zIndex: 99999 }}
      onClick={onClose}
    >
      <div
        className="relative w-full max-w-3xl max-h-[92vh] flex flex-col rounded-3xl bg-slate-950/95 border border-emerald-500/40 shadow-2xl shadow-emerald-950/50 text-slate-100 overflow-hidden"
        style={{ zIndex: 100000 }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Toast Notification Banner */}
        {toastMessage && (
          <div className="absolute top-3 left-1/2 -translate-x-1/2 z-50 px-4 py-1.5 rounded-full bg-emerald-500 text-slate-950 font-bold text-xs shadow-xl flex items-center gap-1.5 animate-in fade-in slide-in-from-top-2">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>{toastMessage}</span>
          </div>
        )}

        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-emerald-500/20 bg-slate-900/60 flex-shrink-0">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-emerald-950/80 border border-emerald-500/40 text-emerald-400 shadow-md shadow-emerald-950/40">
              <Server className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-white tracking-wide uppercase flex items-center gap-2">
                <span>Custom OpenAI Endpoints</span>
                <span className="text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                  OPENAI-COMPATIBLE
                </span>
              </h2>
              <p className="text-[11px] text-slate-400 font-sans">
                Connect LM Studio, vLLM, Ollama, Together AI, DeepSeek, or any OpenAI-compatible server.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {/* Add / Edit Form Card */}
          <div
            ref={formRef}
            className={`p-4 rounded-2xl transition-all duration-200 border ${
              editingProvider
                ? 'bg-emerald-950/20 border-emerald-500/60 shadow-lg shadow-emerald-950/30'
                : 'bg-slate-900/50 border-slate-800'
            } space-y-4`}
          >
            {/* Form Header */}
            <div className="flex items-center justify-between">
              <div className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-2">
                {editingProvider ? (
                  <>
                    <Pencil className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Edit Endpoint: <strong className="text-white">{editingProvider.name}</strong></span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
                    <span>Configure New Endpoint</span>
                  </>
                )}
              </div>
              {editingProvider && (
                <button
                  type="button"
                  onClick={resetForm}
                  className="px-2 py-0.5 rounded-lg text-[10px] text-slate-400 hover:text-white hover:bg-slate-800 flex items-center gap-1 border border-slate-700 transition-colors"
                >
                  <Undo2 className="w-3 h-3" />
                  <span>Cancel Edit</span>
                </button>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              {/* Provider Name */}
              <div>
                <label className="block text-[10px] text-slate-400 uppercase tracking-wider mb-1">
                  Provider Name *
                </label>
                <div className="relative">
                  <input
                    type="text"
                    placeholder="e.g. LM Studio, Together AI, vLLM"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"
                  />
                  <Server className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" />
                </div>
              </div>

              {/* Default Model ID */}
              <div>
                <label className="block text-[10px] text-slate-400 uppercase tracking-wider mb-1">
                  Primary / Default Model ID *
                </label>
                <div className="relative">
                  <input
                    type="text"
                    placeholder="e.g. local-model, llama-3.3-70b"
                    value={modelName}
                    onChange={(e) => {
                      setModelName(e.target.value);
                      if (e.target.value.trim() && !models.includes(e.target.value.trim())) {
                        setModels([e.target.value.trim(), ...models]);
                      }
                    }}
                    className="w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"
                  />
                  <Cpu className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" />
                </div>
              </div>

              {/* Base URL */}
              <div className="md:col-span-2">
                <label className="block text-[10px] text-slate-400 uppercase tracking-wider mb-1">
                  Base URL (OpenAI-compatible) *
                </label>
                <div className="relative">
                  <input
                    type="text"
                    placeholder="e.g. http://localhost:1234/v1 or https://api.together.xyz/v1"
                    value={baseUrl}
                    onChange={(e) => setBaseUrl(e.target.value)}
                    className="w-full pl-8 pr-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"
                  />
                  <Globe className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" />
                </div>
              </div>

              {/* API Key */}
              <div className="md:col-span-2">
                <div className="flex items-center justify-between mb-1">
                  <label className="block text-[10px] text-slate-400 uppercase tracking-wider">
                    API Key (Optional for local servers)
                  </label>
                  {editingProvider && editingProvider.has_api_key && (
                    <span className="text-[10px] text-emerald-400 flex items-center gap-1">
                      <Check className="w-3 h-3" />
                      <span>Existing API key stored: {editingProvider.masked_key || 'Configured'}</span>
                    </span>
                  )}
                </div>
                <div className="relative">
                  <input
                    type={showApiKey ? 'text' : 'password'}
                    placeholder={
                      editingProvider && editingProvider.has_api_key
                        ? 'Leave blank to keep existing key, or type new key to replace'
                        : 'sk-...'
                    }
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    className="w-full pl-8 pr-10 py-1.5 rounded-xl bg-slate-950 border border-slate-700/80 text-xs text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500 transition-colors"
                  />
                  <Key className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" />
                  <button
                    type="button"
                    onClick={() => setShowApiKey(!showApiKey)}
                    className="absolute right-2.5 top-2 text-slate-500 hover:text-slate-300"
                  >
                    {showApiKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>
            </div>

            {/* Test Connection Output */}
            {testResult && (
              <div
                className={`p-3 rounded-xl text-xs flex flex-col gap-1 border ${
                  testResult.success
                    ? 'bg-emerald-950/40 border-emerald-500/40 text-emerald-300'
                    : 'bg-rose-950/40 border-rose-500/40 text-rose-300'
                }`}
              >
                <div className="flex items-center gap-2 font-semibold">
                  {testResult.success ? (
                    <Check className="w-4 h-4 text-emerald-400" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-rose-400" />
                  )}
                  <span>{testResult.message || testResult.error}</span>
                </div>
                {testResult.models_found && testResult.models_found.length > 0 && (
                  <div className="mt-1 pt-1.5 border-t border-emerald-500/20 text-[10px]">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-slate-400 font-medium">
                        Discovered {testResult.models_found.length} model(s) on endpoint:
                      </span>
                      <button
                        type="button"
                        onClick={() => {
                          const merged = Array.from(new Set([...models, ...testResult.models_found!]));
                          setModels(merged);
                        }}
                        className="text-emerald-400 hover:text-emerald-300 underline font-semibold"
                      >
                        Add all to models list
                      </button>
                    </div>
                    <div className="flex flex-wrap gap-1 max-h-24 overflow-y-auto custom-scrollbar pt-1">
                      {testResult.models_found.map((mid) => (
                        <button
                          key={mid}
                          type="button"
                          onClick={() => {
                            setModelName(mid);
                            if (!models.includes(mid)) {
                              setModels([...models, mid]);
                            }
                          }}
                          className={`px-1.5 py-0.5 rounded text-[10px] border transition-colors flex items-center gap-1 ${
                            modelName === mid
                              ? 'bg-emerald-500 text-slate-950 border-emerald-400 font-bold'
                              : 'bg-emerald-900/60 hover:bg-emerald-800 text-emerald-200 border-emerald-500/30'
                          }`}
                        >
                          <span>{mid}</span>
                          {modelName === mid && <Check className="w-2.5 h-2.5" />}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Configured Models Management Section */}
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2">
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-bold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
                  <Tag className="w-3 h-3 text-cyan-400" />
                  <span>Models in Neural Engine Dropdown ({models.length})</span>
                </span>
                <span className="text-[10px] text-slate-500">Click model to set as default</span>
              </div>

              {/* Models Chips Container */}
              <div className="flex flex-wrap gap-1.5 min-h-8 p-1.5 rounded-lg bg-slate-900/80 border border-slate-800">
                {models.length === 0 && (
                  <span className="text-[10px] text-slate-500 italic p-1">
                    No models added yet. Run "Test Connection" or type model IDs below.
                  </span>
                )}
                {models.map((m) => {
                  const isDefault = modelName === m;
                  return (
                    <div
                      key={m}
                      className={`group flex items-center gap-1.5 pl-2 pr-1 py-0.5 rounded-lg text-[10px] border transition-all ${
                        isDefault
                          ? 'bg-emerald-950/90 border-emerald-500 text-emerald-200 font-semibold shadow-sm shadow-emerald-950'
                          : 'bg-slate-800/80 border-slate-700 text-slate-300 hover:border-slate-500'
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => setModelName(m)}
                        title="Click to set as primary/default model"
                        className="flex items-center gap-1 text-left"
                      >
                        <span>{m}</span>
                        {isDefault && (
                          <span className="text-[8px] px-1 rounded bg-emerald-500 text-slate-950 font-bold uppercase tracking-wider">
                            DEFAULT
                          </span>
                        )}
                      </button>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleRemoveModel(m);
                        }}
                        className="p-0.5 rounded text-slate-400 hover:text-rose-400 hover:bg-rose-950/40 transition-colors"
                        title="Remove model from dropdown"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </div>
                  );
                })}
              </div>

              {/* Add Custom Model Field */}
              <div className="flex items-center gap-2 pt-1">
                <input
                  type="text"
                  value={newModelInput}
                  onChange={(e) => setNewModelInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleAddCustomModel();
                    }
                  }}
                  placeholder="Add custom model ID (e.g. mistral-nemo, llama-3.1-8b)"
                  className="flex-1 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1 text-[11px] text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyan-500"
                />
                <button
                  type="button"
                  onClick={handleAddCustomModel}
                  disabled={!newModelInput.trim()}
                  className="px-2.5 py-1 rounded-lg border border-cyan-500/40 bg-cyan-950/60 hover:bg-cyan-900 text-cyan-300 text-[10px] font-semibold flex items-center gap-1 transition-all disabled:opacity-40"
                >
                  <Plus className="w-3 h-3" />
                  <span>Add Model</span>
                </button>
              </div>
            </div>

            {/* Actions Bar */}
            <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800">
              <button
                type="button"
                onClick={handleTestConnection}
                disabled={isTesting || !baseUrl.trim()}
                className="px-3.5 py-1.5 rounded-xl border border-cyan-500/40 bg-cyan-950/40 hover:bg-cyan-900/60 text-cyan-300 text-xs flex items-center gap-1.5 transition-all disabled:opacity-50"
              >
                {isTesting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Globe className="w-3.5 h-3.5" />}
                <span>{isTesting ? 'Pinging Endpoint...' : 'Test Connection'}</span>
              </button>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => handleSave(false)}
                  disabled={isSaving || !name.trim() || !baseUrl.trim() || (!modelName.trim() && models.length === 0)}
                  className="px-3.5 py-1.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs transition-all disabled:opacity-50"
                >
                  {isSaving ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : editingProvider ? 'Update Endpoint' : 'Save Endpoint'}
                </button>
                <button
                  type="button"
                  onClick={() => handleSave(true)}
                  disabled={isSaving || !name.trim() || !baseUrl.trim() || (!modelName.trim() && models.length === 0)}
                  className="px-4 py-1.5 rounded-xl border border-emerald-500/60 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs flex items-center gap-1.5 shadow-lg shadow-emerald-950/60 transition-all disabled:opacity-50"
                >
                  <Play className="w-3.5 h-3.5 fill-current" />
                  <span>{editingProvider ? 'Update & Activate' : 'Save & Activate'}</span>
                </button>
              </div>
            </div>
          </div>

          {/* Saved Providers Section */}
          <div className="space-y-3">
            <div className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center justify-between">
              <span>Configured Endpoints ({savedProviders.length})</span>
              {loadingProviders && <Loader2 className="w-3 h-3 animate-spin text-emerald-400" />}
            </div>

            {savedProviders.length === 0 && !loadingProviders && (
              <div className="text-center py-8 text-slate-500 text-xs rounded-2xl border border-dashed border-slate-800">
                No custom endpoints configured yet. Configure one above to expose its models in the Neural Engine menu.
              </div>
            )}

            <div className="space-y-2.5">
              {savedProviders.map((cp) => {
                const isActive =
                  currentProvider === `custom:${cp.id}` || currentProvider === cp.id;
                const isBeingEdited = editingProvider?.id === cp.id;
                const providerModels = cp.models && cp.models.length > 0 ? cp.models : [cp.model_name];

                return (
                  <div
                    key={cp.id}
                    className={`p-3.5 rounded-2xl border transition-all ${
                      isBeingEdited
                        ? 'bg-emerald-950/40 border-emerald-500 text-emerald-100 shadow-md shadow-emerald-950/40 ring-1 ring-emerald-500/50'
                        : isActive
                        ? 'bg-emerald-950/30 border-emerald-500/50 text-emerald-200'
                        : 'bg-slate-900/40 border-slate-800/80 text-slate-300 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1 min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="font-bold text-xs text-white">{cp.name}</span>
                          <span className="text-[9px] px-1.5 py-0.2 rounded bg-slate-800 text-slate-300 border border-slate-700">
                            {providerModels.length} model{providerModels.length === 1 ? '' : 's'}
                          </span>
                          {isActive && (
                            <span className="text-[9px] px-1.5 py-0.2 rounded bg-emerald-500 text-slate-950 font-bold">
                              ACTIVE
                            </span>
                          )}
                          {isBeingEdited && (
                            <span className="text-[9px] px-1.5 py-0.2 rounded bg-cyan-500/20 text-cyan-300 border border-cyan-500/40">
                              CURRENTLY EDITING
                            </span>
                          )}
                        </div>
                        <div className="text-[10px] text-slate-500 truncate mt-0.5">
                          {cp.base_url} • {cp.has_api_key ? 'API Key secured' : 'No Auth'}
                        </div>

                        {/* Models preview chips (Collapsible if > 4) */}
                        <div className="mt-2">
                          <div className="flex flex-wrap gap-1 items-center">
                            {(expandedCardModels[cp.id] || providerModels.length <= 4
                              ? providerModels
                              : providerModels.slice(0, 3)
                            ).map((m) => (
                              <span
                                key={m}
                                className={`text-[9px] px-1.5 py-0.5 rounded border font-mono ${
                                  m === cp.model_name
                                    ? 'bg-emerald-900/70 text-emerald-200 border-emerald-500/40 font-semibold'
                                    : 'bg-slate-950 text-slate-400 border-slate-800'
                                }`}
                              >
                                {m}
                                {m === cp.model_name && ' (default)'}
                              </span>
                            ))}

                            {providerModels.length > 4 && (
                              <button
                                type="button"
                                onClick={() =>
                                  setExpandedCardModels((prev) => ({
                                    ...prev,
                                    [cp.id]: !prev[cp.id],
                                  }))
                                }
                                className="text-[9px] px-2 py-0.5 rounded bg-slate-800/80 hover:bg-slate-700 text-emerald-300 border border-slate-700 hover:border-emerald-500/40 transition-colors font-mono flex items-center gap-1"
                              >
                                {expandedCardModels[cp.id] ? (
                                  <>
                                    <ChevronDown className="w-2.5 h-2.5 rotate-180" />
                                    <span>collapse</span>
                                  </>
                                ) : (
                                  <>
                                    <ChevronDown className="w-2.5 h-2.5" />
                                    <span>+{providerModels.length - 3} more</span>
                                  </>
                                )}
                              </button>
                            )}
                          </div>
                        </div>
                      </div>

                      {/* Action buttons */}
                      <div className="flex items-center gap-1.5 flex-shrink-0">
                        {/* Refresh Models Button */}
                        <button
                          type="button"
                          onClick={() => handleRefreshModels(cp.id, cp.name)}
                          disabled={refreshingId === cp.id}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-cyan-300 hover:bg-cyan-950/40 transition-colors border border-transparent hover:border-cyan-500/30"
                          title="Refresh models from endpoint"
                        >
                          <RotateCw
                            className={`w-3.5 h-3.5 ${refreshingId === cp.id ? 'animate-spin text-cyan-400' : ''}`}
                          />
                        </button>

                        {/* Edit Button */}
                        <button
                          type="button"
                          onClick={() => handleStartEdit(cp)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-emerald-300 hover:bg-emerald-950/40 transition-colors border border-transparent hover:border-emerald-500/30"
                          title="Edit endpoint parameters, models, or API key"
                        >
                          <Pencil className="w-3.5 h-3.5" />
                        </button>

                        {/* Activate Button */}
                        {!isActive && onActivateProvider && (
                          <button
                            type="button"
                            onClick={() => {
                              onActivateProvider(cp.model_name, `custom:${cp.id}`);
                              onClose();
                            }}
                            className="px-2.5 py-1 rounded-lg bg-emerald-950 border border-emerald-500/40 text-emerald-300 hover:bg-emerald-900 text-[10px] font-semibold transition-colors"
                          >
                            Activate
                          </button>
                        )}

                        {/* Delete Button */}
                        <button
                          type="button"
                          onClick={() => handleDelete(cp.id, cp.name)}
                          disabled={deletingId === cp.id}
                          className="p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-950/40 transition-colors border border-transparent hover:border-rose-500/30"
                          title="Delete endpoint"
                        >
                          {deletingId === cp.id ? (
                            <Loader2 className="w-3.5 h-3.5 animate-spin" />
                          ) : (
                            <Trash2 className="w-3.5 h-3.5" />
                          )}
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 border-t border-slate-800 bg-slate-900/40 flex items-center justify-between text-[11px] text-slate-400 font-sans flex-shrink-0">
          <span>All saved models automatically populate in the Neural Engine menu.</span>
          <button
            type="button"
            onClick={onClose}
            className="px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-mono transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );

  return createPortal(modalContent, document.body);
};
