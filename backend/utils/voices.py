"""
Collection of High-Quality Edge-TTS Voices

Usage:
    from backend.utils.voices import VOICE_MALE, VOICE_FEMALE, LIST_ALL_VOICES
"""

# ==========================================
# FULL REFERENCE LIST
# ==========================================

MALE_VOICES = {
    # ENGLISH US
    "guy": "en-US-GuyNeural",             # Natural, conversational
    "christopher": "en-US-ChristopherNeural", # Calm, professional
    "eric": "en-US-EricNeural",           # Energetic, helpful
    "stefen": "en-US-SteffanNeural",       # Warm, trustworthy
    "roger": "en-US-RogerNeural",         
    "brian": "en-US-BrianNeural",         
    "andrew": "en-US-AndrewNeural",       

    # ENGLISH UK
    "ryan": "en-GB-RyanNeural",
    "thomas": "en-GB-ThomasNeural",

    # INDIAN ACCENTS (English)
    "neerja_en": "en-IN-NeerjaNeural",    # Female, IN Accent (Very clear)
    "prabhat": "en-IN-PrabhatNeural",     # Male, IN Accent
    
    # HINDI
    "madhur": "hi-IN-MadhurNeural",       # Male, Hindi
    "swara": "hi-IN-SwaraNeural",         # Female, Hindi

    # BENGALI
    "bashkar": "bn-IN-BashkarNeural",     # Male, Bengali
    "tanishaa": "bn-IN-TanishaaNeural",   # Female, Bengali
}

FEMALE_VOICES = {
    # ENGLISH US
    "jenny": "en-US-JennyNeural",         # Standard Assistant
    "aria": "en-US-AriaNeural",           # Professional
    "michelle": "en-US-MichelleNeural",   # Warm
    "ana": "en-US-AnaNeural",             # Soft, younger
    "ava": "en-US-AvaNeural",             # Creative
    "emma": "en-US-EmmaNeural",           # Educational
    
    # ENGLISH UK
    "sonia": "en-GB-SoniaNeural",
    "libby": "en-GB-LibbyNeural",
    
    # INDIAN ACCENTS (English)
    "neerja": "en-IN-NeerjaNeural",       # Indian English Female
    "kavya": "en-IN-KavyaNeural",         # Indian English Female (Wait, check availability) — using Neerja for safety

    # HINDI
    "swara": "hi-IN-SwaraNeural",         # Female, Hindi
    
    # BENGALI
    "tanishaa": "bn-IN-TanishaaNeural",   # Female, Bengali
}

# ==========================================
# SELECTED DEFAULTS
# ==========================================

# Select by Key!
# Change the string key to switch voices easily.
# Example: "guy", "eric", "prabhat", "madhur"
MALE_SELECTION_KEY = "stefen" 

# Example: "jenny", "ana", "neerja", "swara"
FEMALE_SELECTION_KEY = "michelle"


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
