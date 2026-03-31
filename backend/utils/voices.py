"""
Collection of High-Quality Edge-TTS Voices

Usage:
    from backend.utils.voices import VOICE_MALE, VOICE_FEMALE, LIST_ALL_VOICES
"""

# ==========================================
# FULL REFERENCE LIST
# ==========================================

MALE_VOICES = {
    # ENGLISH US - Most natural
    "guy": "en-US-GuyNeural",             # Natural, conversational (BEST)
    "christopher": "en-US-ChristopherNeural", # Calm, professional
    "eric": "en-US-EricNeural",           # Energetic, helpful
    "stefan": "en-US-SteffanNeural",      # Warm, trustworthy
    "jason": "en-US-JasonNeural",         # Deep, clear
    "derick": "en-US-DerrickNeural",      # Friendly
    
    # ENGLISH UK
    "ryan": "en-GB-RyanNeural",
    "thomas": "en-GB-ThomasNeural",
}

FEMALE_VOICES = {
    # ENGLISH US - Most natural for AI assistant
    "aria": "en-US-AriaNeural",           # Professional, clear (BEST)
    "jenny": "en-US-JennyNeural",         # Standard Assistant
    "ava": "en-US-AvaNeural",             # Creative, natural
    "michelle": "en-US-MichelleNeural",   # Warm
    "emma": "en-US-EmmaNeural",           # Educational
    "ana": "en-US-AnaNeural",             # Soft, younger
    
    # ENGLISH UK
    "sonia": "en-GB-SoniaNeural",
    "libby": "en-GB-LibbyNeural",
}

# ==========================================
# SELECTED DEFAULTS
# ==========================================

# Select by Key!
# Change the string key to switch voices easily.
# More natural voices: guy, christopher, eric (male) | jenny, aria, ava (female)
MALE_SELECTION_KEY = "christopher" 

# Female voices - aria is most natural for assistant
FEMALE_SELECTION_KEY = "aria"


# Validation & Assignment
VOICE_MALE = MALE_VOICES.get(MALE_SELECTION_KEY, "en-US-EricNeural")
VOICE_FEMALE = FEMALE_VOICES.get(FEMALE_SELECTION_KEY, "en-US-MichelleNeural")

def list_all_voices():
    print("--- MALE VOICES ---")
    for name, id in MALE_VOICES.items():
        print(f"{name}: {id}")
    
    print("\n--- FEMALE VOICES ---")
    for name, id in FEMALE_VOICES.items():
        print(f"{name}: {id}")

if __name__ == "__main__":
    list_all_voices()
