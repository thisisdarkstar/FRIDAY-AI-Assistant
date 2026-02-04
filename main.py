import logging
import sys
import threading
from backend.SpeechToText import SpeechToText
from backend.TextToSpeech import speak
from backend.Chatbot import FridayBot

# Configure Logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    print("Initializing Friday AI Assistant...")
    
    # 1. Initialize Components
    try:
        # Chatbot
        bot = FridayBot()
        print(f"Chatbot initialized: {bot.config['model_name']}")
        
        # Speech to Text
        stt = SpeechToText(model_size="small", device="cuda") 
        # Note: 'small' is good balance. 'base' is faster.
        print("SpeechToText initialized.")
        
        # Text to Speech (Test)
        speak("System online. Ready for your command.", gender="female")
        
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        return

    # 2. Define Interaction Callback
    from backend.TextToSpeech import stop as stop_tts

    # 2. Define Interaction Callback
    def process_response(text):
        """Threaded function to handle Chatbot + TTS to avoid blocking STT loop"""
        print("\nFriday thinking... ", end="", flush=True)
        try:
            response = bot.chat(text, stream=False)
            print(f"\rFriday: {response}")
            speak(response, gender="female") 
        except Exception as e:
            logger.error(f"Error during interaction: {e}")
            speak("I'm sorry, I encountered an error.", gender="female")

    def on_user_speech(text):
        """
        Callback function when speech is detected and transcribed.
        """
        if not text:
            return
            
        print(f"\nUser said: {text}")

        # STOP COMMAND HANDLING
        # Clean punctuation to catch "Stop." or "Shut up!"
        import string
        text_clean = text.lower().translate(str.maketrans('', '', string.punctuation)).strip()
        stop_words = ["stop", "quiet", "silence", "shut up", "pause", "exit", "shh", "enough"]
        
        # Check if the user is JUST saying stop (or starts with it forcefully)
        # We check for exact match OR if the sentence starts with a stop word followed by a space
        is_stop = any(text_clean == w for w in stop_words) or \
                  any(text_clean.startswith(w + " ") for w in stop_words)

        if is_stop:
            print("(!) Stop command received. Stopping audio.")
            stop_tts()
            return

        # If not stopping, process response in a separate thread so we keep listening
        # This allows us to hear "Stop" while the bot is speaking
        t = threading.Thread(target=process_response, args=(text,))
        t.start()

    # 3. Start Listening Loop
    print("\nListening... (Press Ctrl+C to stop)")
    try:
        stt.start_listening(callback=on_user_speech)
    except KeyboardInterrupt:
        print("\nStopping...")
        stt.stop()
    except Exception as e:
        logger.error(f"Runtime error: {e}")
        stt.stop()

if __name__ == "__main__":
    main()
