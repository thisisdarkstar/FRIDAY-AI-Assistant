import React, { useState, useRef, useEffect } from 'react';
import { Volume2, ChevronDown, Check, Sparkles, Mic, Globe } from 'lucide-react';
import { apiPost } from '../api';

export interface VoiceOption {
  id: string;
  name: string;
  gender: string;
  locale: string;
  category: string;
  description?: string;
}

interface VoiceSelectorProps {
  currentVoice?: string;
  onSelectVoice?: (voiceId: string) => void;
  defaultOpen?: boolean;
  placement?: 'down' | 'up';
  hideTrigger?: boolean;
  onClose?: () => void;
}

const getApiBase = (): string => {
  if (typeof window === 'undefined' || !window.location) return 'http://127.0.0.1:9999';
  const origin = window.location.origin;
  if (!origin || origin === 'null' || origin.startsWith('file:') || window.location.protocol === 'file:' || window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return origin;
};

export const VoiceSelector: React.FC<VoiceSelectorProps> = ({
  currentVoice,
  onSelectVoice,
  defaultOpen = false,
  placement = 'down',
  hideTrigger = false,
  onClose,
}) => {
  const [isOpen, setIsOpen] = useState(defaultOpen);
  const [voices, setVoices] = useState<VoiceOption[]>([]);
  const [activeVoice, setActiveVoice] = useState<string>(
    () => currentVoice || localStorage.getItem('friday_selected_voice') || 'en-US-AriaNeural'
  );
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (currentVoice) {
      setActiveVoice(currentVoice);
    }
  }, [currentVoice]);

  useEffect(() => {
    const apiBase = getApiBase();
    fetch(`${apiBase}/api/tts/voices`)
      .then((res) => res.json())
      .then((data) => {
        if (data.voices) {
          setVoices(data.voices);
        }
        if (data.current_voice) {
          setActiveVoice(data.current_voice);
          localStorage.setItem('friday_selected_voice', data.current_voice);
        }
      })
      .catch(() => {});
  }, []);

  // Close dropdown on click outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
        onClose?.();
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [onClose]);

  const handleVoiceSwitch = async (voiceId: string) => {
    try {
      setActiveVoice(voiceId);
      localStorage.setItem('friday_selected_voice', voiceId);
      if (onSelectVoice) {
        onSelectVoice(voiceId);
      }
      await apiPost('/api/tts/voice/switch', { voice_id: voiceId });
      setIsOpen(false);
      onClose?.();
    } catch (err) {
      console.error('Error switching voice:', err);
    }
  };

  const currentOption = voices.find((v) => v.id === activeVoice) || {
    id: activeVoice,
    name: activeVoice.replace('Neural', '').replace('en-', '').replace('US-', '').replace('IN-', ''),
    locale: 'en',
    category: 'General',
  };

  const filteredVoices = voices.filter(
    (v) => selectedCategory === 'all' || v.category.toLowerCase().includes(selectedCategory.toLowerCase())
  );

  return (
    <div className="relative font-mono select-none" ref={dropdownRef}>
      {/* Trigger Button */}
      {!hideTrigger && (
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-1.5 rounded-full glass-panel border border-emerald-500/40 text-[11px] shadow-xl backdrop-blur-lg hover:border-emerald-400 hover:bg-slate-900/60 transition-all group"
      >
        <Volume2 className="w-3.5 h-3.5 text-emerald-400 group-hover:scale-110 transition-transform" />
        <span className="font-semibold text-slate-100 max-w-[120px] truncate">
          {currentOption.name}
        </span>
        <span className="text-[9px] px-1.5 py-0.5 rounded border border-emerald-500/40 bg-emerald-950/80 text-emerald-300 uppercase tracking-wider font-bold">
          {currentOption.locale || 'TTS'}
        </span>
        <ChevronDown
          className={`w-3 h-3 text-slate-400 transition-transform duration-200 ${
            isOpen ? 'rotate-180 text-emerald-400' : ''
          }`}
        />
      </button>
      )}

      {/* Floating Dropdown Menu */}
      {isOpen && (
        <div
          className={`absolute right-0 ${
            placement === 'up' ? 'bottom-full mb-2' : 'mt-2'
          } w-80 rounded-2xl bg-slate-950/95 border border-emerald-500/30 shadow-2xl backdrop-blur-2xl p-2.5 z-50 animate-in fade-in zoom-in-95 duration-150 text-xs`}
        >
          {/* Header */}
          <div className="px-2 py-1 text-[10px] font-bold tracking-widest text-slate-400 uppercase border-b border-slate-800/80 mb-2 flex items-center justify-between">
            <div className="flex items-center gap-1.5">
              <Sparkles className="w-3 h-3 text-emerald-400" />
              <span>Select Voice Persona</span>
            </div>
            <span className="text-[9px] text-emerald-400/70 font-mono">
              {voices.length} voices
            </span>
          </div>

          {/* Category Tabs */}
          <div className="flex items-center gap-1 mb-2 px-1">
            <button
              onClick={() => setSelectedCategory('all')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${
                selectedCategory === 'all'
                  ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              ALL
            </button>
            <button
              onClick={() => setSelectedCategory('indian')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${
                selectedCategory === 'indian'
                  ? 'bg-orange-500/20 text-orange-300 border border-orange-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              INDIAN (EN-IN)
            </button>
            <button
              onClick={() => setSelectedCategory('us')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${
                selectedCategory === 'us'
                  ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              US
            </button>
            <button
              onClick={() => setSelectedCategory('british')}
              className={`px-2 py-0.5 rounded-lg text-[9px] font-bold uppercase transition-all ${
                selectedCategory === 'british'
                  ? 'bg-purple-500/20 text-purple-300 border border-purple-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              UK
            </button>
          </div>

          {/* Voice List */}
          <div className="max-h-60 overflow-y-auto space-y-1 pr-1 custom-scrollbar">
            {filteredVoices.map((v) => {
              const isActive = v.id === activeVoice;
              const isIndian = v.locale === 'en-IN';
              return (
                <button
                  key={v.id}
                  onClick={() => handleVoiceSwitch(v.id)}
                  className={`w-full text-left px-2.5 py-1.5 rounded-xl flex items-center justify-between transition-all ${
                    isActive
                      ? 'bg-emerald-950/80 border border-emerald-500/60 text-emerald-200 shadow-md shadow-emerald-950/50'
                      : 'hover:bg-slate-900/80 text-slate-300 hover:text-white border border-transparent'
                  }`}
                >
                  <div className="flex flex-col truncate pr-2">
                    <div className="flex items-center gap-1.5">
                      <span className="font-semibold truncate text-[11px]">{v.name}</span>
                      <span
                        className={`text-[8px] px-1 rounded border ${
                          isIndian
                            ? 'bg-orange-950/80 border-orange-500/40 text-orange-300'
                            : 'bg-slate-900 border-slate-700 text-slate-400'
                        }`}
                      >
                        {v.locale} • {v.gender}
                      </span>
                    </div>
                    {v.description && (
                      <span className="text-[10px] text-slate-400 truncate">{v.description}</span>
                    )}
                  </div>
                  {isActive && <Check className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0" />}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
export default VoiceSelector;
