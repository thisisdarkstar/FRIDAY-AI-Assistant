import React, { useState, useRef, useEffect, useMemo } from 'react';
import { Cpu, ChevronDown, ChevronRight, Check, Sparkles, Server, Zap, Globe, Search, Plus } from 'lucide-react';
import { CustomProviderModal } from './CustomProviderModal';

export interface ModelOption {
  id?: string;
  name: string;
  provider: string;
  provider_name?: string;
  description?: string;
  base_url?: string;
  custom_id?: string;
  is_primary?: boolean;
}

interface ModelSelectorProps {
  currentModel: string;
  availableModels: ModelOption[];
  onSelectModel: (model: string, provider: string) => void;
  onRefreshModels?: () => void;
  compact?: boolean;
}

export const ModelSelector: React.FC<ModelSelectorProps> = ({
  currentModel,
  availableModels,
  onSelectModel,
  onRefreshModels,
  compact = false,
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [isCustomModalOpen, setIsCustomModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedProviderTab, setSelectedProviderTab] = useState<'all' | 'custom' | 'openrouter' | 'ollama' | 'groq'>('all');
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown on click outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const activeOption = availableModels.find((m) => (m.id && m.id === currentModel) || m.name === currentModel) || {
    id: currentModel,
    name: currentModel,
    provider: currentModel.includes('/') && !currentModel.startsWith('openai/') ? 'openrouter' : 'ollama',
  };

  const handleSelect = (model: ModelOption) => {
    onSelectModel(model.id || model.name, model.provider);
    setIsOpen(false);
  };

  // Filter models based on search query and provider tab
  const filteredModels = availableModels.filter((m) => {
    const matchesSearch =
      m.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (m.description && m.description.toLowerCase().includes(searchQuery.toLowerCase())) ||
      m.provider.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesProvider =
      selectedProviderTab === 'all' ||
      (selectedProviderTab === 'custom'
        ? m.provider.toLowerCase().startsWith('custom')
        : m.provider.toLowerCase() === selectedProviderTab);

    return matchesSearch && matchesProvider;
  });

  // Group filtered models by provider
  const customModels = filteredModels.filter((m) => m.provider.toLowerCase().startsWith('custom'));
  const openRouterModels = filteredModels.filter((m) => m.provider.toLowerCase() === 'openrouter');
  const localModels = filteredModels.filter((m) => m.provider.toLowerCase() === 'ollama');
  const groqModels = filteredModels.filter((m) => m.provider.toLowerCase() === 'groq');

  // Group custom models by provider for Provider > Model collapsible tree
  interface CustomProviderGroup {
    id: string;
    name: string;
    baseUrl?: string;
    models: ModelOption[];
  }

  const customProviderGroups = useMemo(() => {
    const groups: Record<string, CustomProviderGroup> = {};
    for (const m of customModels) {
      const key = m.custom_id || m.provider;
      if (!groups[key]) {
        let provName = m.provider_name;
        if (!provName) {
          const match = m.name.match(/^(.+?)\s*\(/);
          provName = match ? match[1] : 'Custom Endpoint';
        }
        groups[key] = {
          id: key,
          name: provName,
          baseUrl: m.base_url,
          models: [],
        };
      }
      groups[key].models.push(m);
    }
    return Object.values(groups);
  }, [customModels]);

  const [expandedProviders, setExpandedProviders] = useState<Record<string, boolean>>({});

  const isProviderExpanded = (providerId: string) => {
    if (searchQuery.trim().length > 0) return true;
    if (expandedProviders[providerId] !== undefined) {
      return expandedProviders[providerId];
    }
    const group = customProviderGroups.find((g) => g.id === providerId);
    if (!group) return true;
    const hasActive = group.models.some(
      (m) => (m.id && m.id === currentModel) || m.name === currentModel
    );
    if (hasActive) return true;
    return customProviderGroups.length <= 1;
  };

  const toggleProviderExpand = (providerId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setExpandedProviders((prev) => {
      const current = isProviderExpanded(providerId);
      return {
        ...prev,
        [providerId]: !current,
      };
    });
  };

  const getProviderBadgeColor = (provider: string) => {
    const provLower = provider.toLowerCase();
    if (provLower.startsWith('custom')) {
      return 'bg-emerald-950/80 border-emerald-500/40 text-emerald-300';
    }
    switch (provLower) {
      case 'openrouter':
        return 'bg-purple-950/80 border-purple-500/40 text-purple-300';
      case 'groq':
        return 'bg-amber-950/80 border-amber-500/40 text-amber-300';
      case 'ollama':
      default:
        return 'bg-cyan-950/80 border-cyan-500/40 text-cyan-300';
    }
  };

  const getProviderIcon = (provider: string) => {
    const provLower = provider.toLowerCase();
    if (provLower.startsWith('custom')) {
      return <Server className="w-3 h-3 text-emerald-400" />;
    }
    switch (provLower) {
      case 'openrouter':
        return <Globe className="w-3 h-3 text-purple-400" />;
      case 'groq':
        return <Zap className="w-3 h-3 text-amber-400" />;
      case 'ollama':
      default:
        return <Server className="w-3 h-3 text-cyan-400" />;
    }
  };

  return (
    <div className="relative font-mono select-none" ref={dropdownRef}>
      {/* Compact Trigger Button */}
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-cyan-500/40 text-[11px] shadow-xl backdrop-blur-lg hover:border-cyan-400 hover:bg-slate-900/60 transition-all group"
      >
        <Cpu className="w-3.5 h-3.5 text-cyan-400 group-hover:scale-110 transition-transform" />
        <span className="font-semibold text-slate-100 max-w-[130px] truncate">
          {activeOption.name}
        </span>
        <span
          className={`text-[9px] px-1.5 py-0.5 rounded border uppercase tracking-wider font-bold ${getProviderBadgeColor(
            activeOption.provider
          )}`}
        >
          {activeOption.provider}
        </span>
        <ChevronDown
          className={`w-3 h-3 text-slate-400 transition-transform duration-200 ${
            isOpen ? 'rotate-180 text-cyan-400' : ''
          }`}
        />
      </button>

      {/* Futuristic Floating Dropdown Menu */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-2xl bg-slate-950/95 border border-cyan-500/30 shadow-2xl backdrop-blur-2xl p-2.5 z-50 animate-in fade-in zoom-in-95 duration-150 text-xs">
          {/* Header */}
          <div className="px-2 py-1 text-[10px] font-bold tracking-widest text-slate-400 uppercase border-b border-slate-800/80 mb-2 flex items-center justify-between">
            <div className="flex items-center gap-1.5">
              <Sparkles className="w-3 h-3 text-cyan-400" />
              <span>Select Neural Engine</span>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  setIsCustomModalOpen(true);
                  setIsOpen(false);
                }}
                className="px-2 py-0.5 rounded-lg border border-emerald-500/40 bg-emerald-950/70 hover:bg-emerald-900/90 text-emerald-300 text-[9px] font-bold flex items-center gap-1 transition-all shadow-sm hover:border-emerald-400"
                title="Configure custom OpenAI-compatible endpoints"
              >
                <Plus className="w-2.5 h-2.5 text-emerald-400" />
                <span>+ CUSTOM</span>
              </button>
              <span className="text-[9px] text-cyan-400/70 font-mono">
                {availableModels.length}
              </span>
            </div>
          </div>

          {/* Search Input */}
          <div className="relative mb-2">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-500" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by name, provider..."
              className="w-full bg-slate-900/90 border border-slate-800 rounded-xl pl-8 pr-2.5 py-1 text-[11px] text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50"
            />
          </div>

          {/* Quick Action: Add / Configure Custom Endpoints (Pinned to Top) */}
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              setIsCustomModalOpen(true);
              setIsOpen(false);
            }}
            className="w-full mb-2 py-1.5 px-3 rounded-xl border border-emerald-500/40 bg-emerald-950/40 hover:bg-emerald-900/60 text-emerald-300 text-[11px] font-bold flex items-center justify-between transition-all shadow-md shadow-emerald-950/30 group"
          >
            <span className="flex items-center gap-1.5">
              <Server className="w-3.5 h-3.5 text-emerald-400" />
              <span>Configure Custom Endpoints</span>
            </span>
            <span className="flex items-center gap-1 text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-200 border border-emerald-500/30 group-hover:bg-emerald-500/40">
              <Plus className="w-2.5 h-2.5" />
              <span>Add / Manage</span>
            </span>
          </button>

          {/* Provider Filter Tabs */}
          <div className="flex items-center gap-1 mb-2 px-1 overflow-x-auto">
            <button
              onClick={() => setSelectedProviderTab('all')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${
                selectedProviderTab === 'all'
                  ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              ALL
            </button>
            <button
              onClick={() => setSelectedProviderTab('custom')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${
                selectedProviderTab === 'custom'
                  ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Server className="w-2.5 h-2.5 text-emerald-400" />
              CUSTOM
            </button>
            <button
              onClick={() => setSelectedProviderTab('openrouter')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${
                selectedProviderTab === 'openrouter'
                  ? 'bg-purple-500/20 text-purple-300 border border-purple-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Globe className="w-2.5 h-2.5" />
              OPENROUTER
            </button>
            <button
              onClick={() => setSelectedProviderTab('ollama')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${
                selectedProviderTab === 'ollama'
                  ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Server className="w-2.5 h-2.5" />
              OLLAMA
            </button>
            <button
              onClick={() => setSelectedProviderTab('groq')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase flex items-center gap-1 transition-all ${
                selectedProviderTab === 'groq'
                  ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Zap className="w-2.5 h-2.5" />
              GROQ
            </button>
          </div>

          <div className="max-h-72 overflow-y-auto space-y-2 pr-1 custom-scrollbar">
            {/* Custom OpenAI Endpoints Section (Collapsible Provider > Model) */}
            {customProviderGroups.length > 0 && (
              <div>
                <div className="px-2.5 py-1 text-[9px] font-bold tracking-wider text-emerald-400 uppercase flex items-center justify-between">
                  <span className="flex items-center gap-1">
                    <Server className="w-3 h-3 text-emerald-400" />
                    <span>Custom OpenAI Endpoints</span>
                  </span>
                  <span className="text-[8px] px-1 py-0.2 rounded bg-emerald-950/80 border border-emerald-500/40 text-emerald-300 font-mono">
                    {customModels.length} {customModels.length === 1 ? 'MODEL' : 'MODELS'}
                  </span>
                </div>
                <div className="space-y-1.5 mt-1">
                  {customProviderGroups.map((group) => {
                    const isExpanded = isProviderExpanded(group.id);
                    const hasActiveModel = group.models.some(
                      (m) => (m.id && m.id === currentModel) || m.name === currentModel
                    );

                    return (
                      <div
                        key={group.id}
                        className="rounded-xl border border-emerald-500/25 bg-slate-900/40 overflow-hidden transition-all"
                      >
                        {/* Provider Header (Collapsible Accordion Item) */}
                        <div
                          onClick={(e) => toggleProviderExpand(group.id, e)}
                          className={`w-full px-2.5 py-1.5 flex items-center justify-between cursor-pointer transition-all select-none ${
                            hasActiveModel
                              ? 'bg-emerald-950/60 hover:bg-emerald-950/80 text-emerald-200'
                              : 'hover:bg-slate-800/60 text-slate-300'
                          }`}
                        >
                          <div className="flex items-center gap-1.5 min-w-0 truncate">
                            <ChevronRight
                              className={`w-3.5 h-3.5 text-emerald-400 transition-transform duration-200 flex-shrink-0 ${
                                isExpanded ? 'rotate-90' : ''
                              }`}
                            />
                            <Server className="w-3 h-3 text-emerald-400 flex-shrink-0" />
                            <span className="font-semibold text-[11px] truncate text-slate-200">
                              {group.name}
                            </span>
                            <span className="text-[9px] px-1.5 py-0.2 rounded-full bg-emerald-950/80 border border-emerald-500/30 text-emerald-300 font-mono flex-shrink-0">
                              {group.models.length}
                            </span>
                          </div>

                          <div className="flex items-center gap-1 flex-shrink-0">
                            {hasActiveModel && (
                              <span className="text-[8px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-bold">
                                ACTIVE
                              </span>
                            )}
                          </div>
                        </div>

                        {/* Collapsible Model Items */}
                        {isExpanded && (
                          <div className="p-1 space-y-0.5 bg-slate-950/60 border-t border-emerald-500/15 animate-in fade-in duration-150">
                            {group.models.map((m) => {
                              const isActive =
                                (m.id && m.id === currentModel) || m.name === currentModel;
                              const modelDisplayName = m.id || m.name;

                              return (
                                <button
                                  key={m.id || m.name}
                                  onClick={() => handleSelect(m)}
                                  className={`w-full text-left pl-6 pr-2.5 py-1 rounded-lg flex items-center justify-between transition-all ${
                                    isActive
                                      ? 'bg-emerald-950/90 border border-emerald-500/60 text-emerald-200 shadow-sm shadow-emerald-950/40'
                                      : 'hover:bg-slate-900 text-slate-300 hover:text-white border border-transparent'
                                  }`}
                                >
                                  <div className="flex items-center gap-1.5 truncate">
                                    <span className="text-emerald-400/50 text-[10px]">•</span>
                                    <span className="font-mono text-[11px] truncate">
                                      {modelDisplayName}
                                    </span>
                                    {m.is_primary && (
                                      <span className="text-[8px] px-1 rounded bg-emerald-950 border border-emerald-500/30 text-emerald-400">
                                        default
                                      </span>
                                    )}
                                  </div>
                                  {isActive && (
                                    <Check className="w-3 h-3 text-emerald-400 flex-shrink-0" />
                                  )}
                                </button>
                              );
                            })}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* OpenRouter Free Models Section */}
            {openRouterModels.length > 0 && (
              <div>
                <div className="px-2.5 py-1 text-[9px] font-bold tracking-wider text-purple-400 uppercase flex items-center justify-between">
                  <span className="flex items-center gap-1">
                    <Globe className="w-3 h-3 text-purple-400" />
                    <span>OpenRouter Cloud (Free Models)</span>
                  </span>
                  <span className="text-[8px] px-1 py-0.2 rounded bg-purple-950/80 border border-purple-500/40 text-purple-300 font-mono">
                    API LIVE
                  </span>
                </div>
                <div className="space-y-1 mt-0.5">
                  {openRouterModels.map((m) => {
                    const isActive = (m.id && m.id === currentModel) || m.name === currentModel;
                    return (
                      <button
                        key={m.id || m.name}
                        onClick={() => handleSelect(m)}
                        className={`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${
                          isActive
                            ? 'bg-purple-950/80 border border-purple-500/60 text-purple-200 shadow-md shadow-purple-950/50'
                            : 'hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent'
                        }`}
                      >
                        <div className="flex flex-col truncate pr-2">
                          <div className="flex items-center gap-1.5">
                            <span className="font-semibold truncate text-[11px]">{m.name}</span>
                            <span className="text-[8px] px-1 rounded bg-purple-900/60 text-purple-300 border border-purple-500/30">
                              OPENROUTER
                            </span>
                          </div>
                          {m.description && (
                            <span className="text-[10px] text-slate-400 truncate">
                              {m.description}
                            </span>
                          )}
                        </div>
                        {isActive && <Check className="w-3.5 h-3.5 text-purple-400 flex-shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Local Ollama Models Section */}
            {localModels.length > 0 && (
              <div className="pt-1">
                <div className="px-2.5 py-1 text-[9px] font-bold tracking-wider text-cyan-400 uppercase flex items-center justify-between">
                  <span className="flex items-center gap-1">
                    <Server className="w-3 h-3 text-cyan-400" />
                    <span>Local Models (Ollama)</span>
                  </span>
                  <span className="text-[8px] px-1 py-0.2 rounded bg-cyan-950/80 border border-cyan-500/40 text-cyan-300 font-mono">
                    OFFLINE
                  </span>
                </div>
                <div className="space-y-1 mt-0.5">
                  {localModels.map((m) => {
                    const isActive = (m.id && m.id === currentModel) || m.name === currentModel;
                    return (
                      <button
                        key={m.id || m.name}
                        onClick={() => handleSelect(m)}
                        className={`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${
                          isActive
                            ? 'bg-cyan-950/80 border border-cyan-500/60 text-cyan-200 shadow-md shadow-cyan-950/50'
                            : 'hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent'
                        }`}
                      >
                        <div className="flex flex-col truncate pr-2">
                          <div className="flex items-center gap-1.5">
                            <span className="font-semibold truncate text-[11px]">{m.name}</span>
                            <span className="text-[8px] px-1 rounded bg-cyan-900/60 text-cyan-300 border border-cyan-500/30">
                              OLLAMA
                            </span>
                          </div>
                          {m.description && (
                            <span className="text-[10px] text-slate-400 truncate">
                              {m.description}
                            </span>
                          )}
                        </div>
                        {isActive && <Check className="w-3.5 h-3.5 text-cyan-400 flex-shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Groq Cloud Section */}
            {groqModels.length > 0 && (
              <div className="pt-1">
                <div className="px-2.5 py-1 text-[9px] font-bold tracking-wider text-amber-400 uppercase flex items-center justify-between">
                  <span className="flex items-center gap-1">
                    <Zap className="w-3 h-3 text-amber-400" />
                    <span>Cloud Ultra-Fast (Groq)</span>
                  </span>
                  <span className="text-[8px] px-1 py-0.2 rounded bg-amber-950/80 border border-amber-500/40 text-amber-300 font-mono">
                    CLOUD
                  </span>
                </div>
                <div className="space-y-1 mt-0.5">
                  {groqModels.map((m) => {
                    const isActive = (m.id && m.id === currentModel) || m.name === currentModel;
                    return (
                      <button
                        key={m.id || m.name}
                        onClick={() => handleSelect(m)}
                        className={`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${
                          isActive
                            ? 'bg-amber-950/60 border border-amber-500/50 text-amber-200 shadow-md shadow-amber-950/50'
                            : 'hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent'
                        }`}
                      >
                        <div className="flex flex-col truncate pr-2">
                          <div className="flex items-center gap-1.5">
                            <span className="font-semibold truncate text-[11px]">{m.name}</span>
                            <span className="text-[8px] px-1 rounded bg-amber-900/60 text-amber-300 border border-amber-500/30">
                              GROQ
                            </span>
                          </div>
                          {m.description && (
                            <span className="text-[10px] text-slate-400 truncate">
                              {m.description}
                            </span>
                          )}
                        </div>
                        {isActive && <Check className="w-3.5 h-3.5 text-amber-400 flex-shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {filteredModels.length === 0 && (
              <div className="text-center py-6 text-slate-500 text-[11px]">
                No models found matching your search.
              </div>
            )}
          </div>
        </div>
      )}

      {/* Custom Provider Configuration Modal */}
      <CustomProviderModal
        isOpen={isCustomModalOpen}
        onClose={() => setIsCustomModalOpen(false)}
        onProviderSaved={onRefreshModels}
        onActivateProvider={(mid, prov) => onSelectModel(mid, prov)}
        currentProvider={activeOption.provider}
      />
    </div>
  );
};
export default ModelSelector;
