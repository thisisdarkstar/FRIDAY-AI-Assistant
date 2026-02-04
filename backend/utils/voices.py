"""
Collection of High-Quality Edge-TTS Voices

Usage:
    from backend.utils.voices import VOICE_MALE, VOICE_FEMALE, LIST_ALL_VOICES
"""

# ==========================================
# SELECTED DEFAULTS (Change these to switch)
# ==========================================

# Current Male Selection: Guy (Conversational, Stable)
VOICE_MALE = "en-US-EricNeural"

# Current Female Selection: Jenny (Friendly, Stable)
VOICE_FEMALE = "en-US-MichelleNeural"


# ==========================================
# FULL REFERENCE LIST
# ==========================================

MALE_VOICES = {
    # TOP PICKS
    "Guy": "en-US-GuyNeural",             # Very natural, conversational, casual
    "Christopher": "en-US-ChristopherNeural", # Calm, professional, slightly deeper
    "Eric": "en-US-EricNeural",           # Energetic, helpful, friendly
    "Stefen": "en-US-StefenNeural",       # Warm, trustworthy, high quality
    
    # ACCENTS & OTHERS
    "Roger": "en-US-RogerNeural",         # Distinctive, possibly older
    "Brian": "en-US-BrianNeural",         # (Actually this might be UK in some lists, but Edge has us variants) - *Check availability*
    "Andrew": "en-US-AndrewNeural",       # Soft, articulate
    
    # UK ACCENTS (Often very distinguished)
    "Ryan (UK)": "en-GB-RyanNeural",      # British, professional, very clear
    "Thomas (UK)": "en-GB-ThomasNeural",  # British, slightly more formal
}

FEMALE_VOICES = {
    # TOP PICKS
    "Jenny": "en-US-JennyNeural",         # The gold standard for AI assistants (Cortana-ish)
    "Aria": "en-US-AriaNeural",           # Professional, helpful, clear
    "Michelle": "en-US-MichelleNeural",   # Warm, dense, very realistic
    "Ana": "en-US-AnaNeural",             # Slightly younger tone, soft
    
    # ACCENTS & OTHERS
    "Ava": "en-US-AvaNeural",             # Creating, engaging
    "Emma": "en-US-EmmaNeural",           # Educational, clear
    
    # UK ACCENTS
    "Sonia (UK)": "en-GB-SoniaNeural",    # British, Very professional
    "Libby (UK)": "en-GB-LibbyNeural",    # British, Friendly
}

def list_all_voices():
    print("--- MALE VOICES ---")
    for name, id in MALE_VOICES.items():
        print(f"{name}: {id}")
    
    print("\n--- FEMALE VOICES ---")
    for name, id in FEMALE_VOICES.items():
        print(f"{name}: {id}")

if __name__ == "__main__":
    list_all_voices()
