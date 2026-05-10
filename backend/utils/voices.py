"""
Curated local-first TTS voice catalog.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
import os
from typing import Dict, List


@dataclass(frozen=True)
class VoiceProfile:
    voice_id: str
    label: str
    gender: str
    piper_model: str
    edge_voice: str
    locale: str = "en-US"


VOICE_PROFILES: Dict[str, VoiceProfile] = {
    # English US - Female
    "aria": VoiceProfile(
        voice_id="aria",
        label="Aria (US) - Professional",
        gender="female",
        piper_model="",
        edge_voice="en-US-AriaNeural",
    ),
    "jenny": VoiceProfile(
        voice_id="jenny",
        label="Jenny (US) - Standard Assistant",
        gender="female",
        piper_model="",
        edge_voice="en-US-JennyNeural",
    ),
    "ava": VoiceProfile(
        voice_id="ava",
        label="Ava (US) - Creative, Natural",
        gender="female",
        piper_model="",
        edge_voice="en-US-AvaNeural",
    ),
    "michelle": VoiceProfile(
        voice_id="michelle",
        label="Michelle (US) - Warm",
        gender="female",
        piper_model="",
        edge_voice="en-US-MichelleNeural",
    ),
    "emma": VoiceProfile(
        voice_id="emma",
        label="Emma (US) - Educational",
        gender="female",
        piper_model="",
        edge_voice="en-US-EmmaNeural",
    ),
    "ana": VoiceProfile(
        voice_id="ana",
        label="Ana (US) - Soft, Young",
        gender="female",
        piper_model="",
        edge_voice="en-US-AnaNeural",
    ),
    # English UK - Female
    "sonia": VoiceProfile(
        voice_id="sonia",
        label="Sonia (UK)",
        gender="female",
        piper_model="",
        edge_voice="en-GB-SoniaNeural",
    ),
    "libby": VoiceProfile(
        voice_id="libby",
        label="Libby (UK)",
        gender="female",
        piper_model="",
        edge_voice="en-GB-LibbyNeural",
    ),
    # English IN - Female
    "aisha": VoiceProfile(
        voice_id="aisha",
        label="Aisha (India)",
        gender="female",
        piper_model="",
        edge_voice="en-IN-AishaNeural",
    ),
    # Legacy (for backward compatibility)
    "friday": VoiceProfile(
        voice_id="friday",
        label="FRIDAY (Default)",
        gender="female",
        piper_model=os.getenv("PIPER_MODEL_FRIDAY", "en_US-lessac-medium"),
        edge_voice="en-US-AriaNeural",
    ),
    "amy": VoiceProfile(
        voice_id="amy",
        label="Amy (Local)",
        gender="female",
        piper_model=os.getenv("PIPER_MODEL_AMY", "en_US-amy-medium"),
        edge_voice="en-US-JennyNeural",
    ),
    "danny": VoiceProfile(
        voice_id="danny",
        label="Danny (Local - Female)",
        gender="female",
        piper_model=os.getenv("PIPER_MODEL_DANNY", "en_US-danny-low"),
        edge_voice="en-US-JennyNeural",
    ),
}

DEFAULT_VOICE_ID = os.getenv("TTS_DEFAULT_VOICE", "aria")


def get_voice_profile(voice_id: str | None = None) -> VoiceProfile:
    if voice_id and voice_id in VOICE_PROFILES:
        return VOICE_PROFILES[voice_id]
    # Read dynamically so runtime voice changes (settings reload) take effect immediately
    current_default = os.getenv("TTS_DEFAULT_VOICE", DEFAULT_VOICE_ID)
    return VOICE_PROFILES.get(current_default, VOICE_PROFILES.get(DEFAULT_VOICE_ID, VOICE_PROFILES["friday"]))


def list_voices() -> List[dict]:
    voices = []
    for profile in VOICE_PROFILES.values():
        item = asdict(profile)
        item["provider"] = "piper"
        voices.append(item)
    return voices


VOICE_DEFAULT = get_voice_profile(DEFAULT_VOICE_ID).edge_voice


if __name__ == "__main__":
    for voice in list_voices():
        print(f"{voice['voice_id']}: {voice['label']} ({voice['piper_model']})")
