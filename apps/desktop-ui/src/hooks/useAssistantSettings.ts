import { useState, useEffect, useCallback } from 'react';

const getApiBase = () => {
  if (window.location.port === '5173' || window.location.port === '5174') {
    return 'http://127.0.0.1:9999';
  }
  return window.location.origin || 'http://127.0.0.1:9999';
};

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

export function useAssistantSettings() {
  const [currentModel, setCurrentModel] = useState<string>(
    () => localStorage.getItem('friday_selected_model') || 'qwen2.5:1.5b'
  );
  const [currentVoice, setCurrentVoice] = useState<string>(
    () => localStorage.getItem('friday_selected_voice') || 'en-US-AriaNeural'
  );
  const [availableModels, setAvailableModels] = useState<ModelOption[]>([]);
  const [availableVoices, setAvailableVoices] = useState<any[]>([]);

  const refreshModels = useCallback(async () => {
    const apiBase = getApiBase();
    try {
      const r = await fetch(`${apiBase}/api/models`);
      const data = await r.json();
      if (data.available_models) {
        setAvailableModels(data.available_models);
      }
      if (data.current?.model) {
        setCurrentModel(data.current.model);
        localStorage.setItem('friday_selected_model', data.current.model);
      }
      if (data.current?.provider) {
        localStorage.setItem('friday_selected_provider', data.current.provider);
      }
    } catch (e) {
      console.error('Failed to refresh models:', e);
    }
  }, []);

  useEffect(() => {
    let isMounted = true;
    const apiBase = getApiBase();

    // Fetch models
    fetch(`${apiBase}/api/models`)
      .then((r) => r.json())
      .then((data) => {
        if (!isMounted) return;
        if (data.available_models) {
          setAvailableModels(data.available_models);
        }
        if (data.current?.model) {
          setCurrentModel(data.current.model);
          localStorage.setItem('friday_selected_model', data.current.model);
        }
        if (data.current?.provider) {
          localStorage.setItem('friday_selected_provider', data.current.provider);
        }
      })
      .catch(() => {});

    // Fetch voices
    fetch(`${apiBase}/api/tts/voices`)
      .then((r) => r.json())
      .then((data) => {
        if (!isMounted) return;
        if (data.voices) {
          setAvailableVoices(data.voices);
        }
        if (data.current_voice) {
          setCurrentVoice(data.current_voice);
          localStorage.setItem('friday_selected_voice', data.current_voice);
        }
      })
      .catch(() => {});

    return () => {
      isMounted = false;
    };
  }, []);

  const selectModel = useCallback(async (modelId: string, provider: string) => {
    setCurrentModel(modelId);
    localStorage.setItem('friday_selected_model', modelId);
    localStorage.setItem('friday_selected_provider', provider);

    try {
      const apiBase = getApiBase();
      await fetch(`${apiBase}/api/settings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: modelId, provider }),
      });
      await refreshModels();
    } catch (e) {
      console.error('Failed to persist model switch:', e);
    }
  }, [refreshModels]);

  const selectVoice = useCallback(async (voiceId: string) => {
    setCurrentVoice(voiceId);
    localStorage.setItem('friday_selected_voice', voiceId);

    try {
      const apiBase = getApiBase();
      await fetch(`${apiBase}/api/tts/voice/switch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ voice: voiceId }),
      });
    } catch (e) {
      console.error('Failed to persist voice switch:', e);
    }
  }, []);

  return {
    currentModel,
    currentVoice,
    availableModels,
    availableVoices,
    setCurrentModel,
    setCurrentVoice,
    selectModel,
    selectVoice,
    refreshModels,
  };
}
