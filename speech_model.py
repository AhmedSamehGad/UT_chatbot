# voice_functions.py
import json
import subprocess
import time
from vosk import Model, KaldiRecognizer
import sounddevice as sd

# Initialize speech recognition once
model = Model(r"C:\vosk-model-small-en-us-0.15")
rec = KaldiRecognizer(model, 16000)

def text_to_speech(text):
    """
    Convert text to speech using pyttsx3.
    
    Args:
        text: String to speak
        
    Returns:
        bool: True if successful, False if failed
    """
    try:
        import pyttsx3
        
        # Initialize engine
        engine = pyttsx3.init()
        
        # Optional settings
        engine.setProperty('rate', 180)  # Speed (words per minute)
        
        # Get available voices
        voices = engine.getProperty('voices')
        if voices:
            # Use first available voice
            engine.setProperty('voice', voices[0].id)
        
        # Speak the text
        engine.say(text)
        engine.runAndWait()
        
        # Clean up
        engine.stop()
        
        print(f"Spoke: '{text}'")
        return True
        
    except Exception as e:
        print(f"TTS Error: {e}")
        return False

def speech_to_text(timeout=5):
    """
    Listen for speech and return recognized text.
    
    Args:
        timeout: Maximum seconds to listen
        
    Returns:
        str: Recognized text or empty string
    """
    recognized_text = ""
    
    def audio_callback(indata, frames, time_info, status):
        nonlocal recognized_text
        
        if rec.AcceptWaveform(bytes(indata)):
            result = json.loads(rec.Result())
            text = result.get("text", "").strip()
            if text:
                recognized_text = text
                print(f"Heard: '{text}'")
    
    try:
        print(f"Listening... ({timeout}s)")
        
        with sd.RawInputStream(samplerate=16000, 
                              blocksize=4000,
                              dtype='int16', 
                              channels=1, 
                              callback=audio_callback):
            start_time = time.time()
            
            while time.time() - start_time < timeout and not recognized_text:
                time.sleep(0.1)
    
    except Exception as e:
        print(f"STT Error: {e}")
    
    return recognized_text



# Example usage
if __name__ == "__main__":
    # Test TTS
    text_to_speech("Hello, this is a test")
    
    # Wait a moment
    time.sleep(1)
    
    # Test STT
    print("\nSpeak something now...")
    text = speech_to_text(timeout=5)
    
    if text:
        print(f"You said: {text}")
        # Speak it back
        text_to_speech(f"You said: {text}")
    else:
        print("No speech detected") 