"""
Tests for zero-latency TTS audio caching:
- Cache write on initial synthesis
- Instant cache hit on repeated utterance
- Cache stats and cache clearing
"""

import pytest
import numpy as np
from unittest.mock import patch, AsyncMock
from backend.voice.kokoro_tts import KokoroTTSEngine, TTS_CACHE_DIR


@pytest.mark.asyncio
async def test_tts_caching_and_hit():
    engine = KokoroTTSEngine()
    engine.clear_cache()

    test_text = "Opening Notepad for test"

    # 1. First synthesis: generates and writes to disk cache
    samples1, rate1 = await engine.synthesize(test_text)
    assert samples1 is not None
    assert rate1 > 0

    # Check that cache file exists on disk
    stats = engine.get_cache_stats()
    assert stats["cached_files"] >= 1

    # 2. Second synthesis: should hit disk cache and never call edge_tts or any backend!
    with patch("edge_tts.Communicate", side_effect=RuntimeError("Network called on cache hit!")):
        samples2, rate2 = await engine.synthesize(test_text)
        assert rate2 == rate1
        assert np.array_equal(samples2, samples1)


@pytest.mark.asyncio
async def test_tts_cache_clear():
    engine = KokoroTTSEngine()
    cleared = engine.clear_cache()
    stats = engine.get_cache_stats()
    assert stats["cached_files"] == 0
