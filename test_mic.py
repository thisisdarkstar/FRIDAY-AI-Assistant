"""
Simple microphone testing script.
Usage: python test_mic.py --mic 2 --speaker 4 --duration 3
"""
import sounddevice as sd
import numpy as np
import wave
import os
import sys
import argparse

def list_mics():
    print("\n=== Microphones ===")
    devices = sd.query_devices()
    if isinstance(devices, dict):
        print(f"  [{devices['default_input_device']}] {devices['name']} (default)")
    else:
        for i, dev in enumerate(devices):
            if dev['max_input_channels'] > 0:
                marker = " (default)" if i == dev.get('default_input_device') else ""
                print(f"  [{i}] {dev['name']}{marker}")

def list_speakers():
    print("\n=== Speakers ===")
    devices = sd.query_devices()
    if isinstance(devices, dict):
        print(f"  [{devices['default_output_device']}] {devices['name']} (default)")
    else:
        for i, dev in enumerate(devices):
            if dev['max_output_channels'] > 0:
                marker = " (default)" if i == dev.get('default_output_device') else ""
                print(f"  [{i}] {dev['name']}{marker}")

def test_mic(mic_index, speaker_index, duration=3):
    print(f"\n--- Testing mic {mic_index} with speaker {speaker_index} ---")
    print(f"Recording for {duration} seconds... Speak now!")
    
    try:
        # Record
        recording = sd.rec(duration * 16000, samplerate=16000, channels=1, device=int(mic_index))
        sd.wait()
        print("Recording done.")
        
        # Playback
        print("Playing back...")
        sd.play(recording, samplerate=16000, device=int(speaker_index))
        sd.wait()
        print("Playback done.")
        
        # Save
        filename = f"mic_{mic_index}_test.wav"
        with wave.open(filename, 'wb') as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(16000)
            f.writeframes(recording.astype(np.int16).tobytes())
        print(f"Saved to {os.path.abspath(filename)}")
            
    except Exception as e:
        print(f"Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Test microphone")
    parser.add_argument("--mic", type=int, default=2, help="Microphone index")
    parser.add_argument("--speaker", type=int, default=4, help="Speaker index")
    parser.add_argument("--duration", type=int, default=3, help="Recording duration in seconds")
    parser.add_argument("--list", action="store_true", help="List all devices and exit")
    args = parser.parse_args()
    
    if args.list:
        list_mics()
        list_speakers()
        return
    
    test_mic(args.mic, args.speaker, args.duration)

if __name__ == "__main__":
    main()
