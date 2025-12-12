# main.py - TWO SIMPLE FUNCTIONS VERSION
import json
from vosk import Model, KaldiRecognizer
import sounddevice as sd
import os
import threading
import queue
import time

# ==== ENSURE OUTPUT FOLDER EXISTS ====
os.makedirs("output", exist_ok=True)

# ==== CONFIGURE MODEL PATH ====
model_path = r"C:\vosk-model-small-en-us-0.15"
model = Model(model_path)
rec = KaldiRecognizer(model, 16000)

# ==== YOUR TWO FUCKING FUNCTIONS ====
def tts_function(text):
    """
    TTS function that takes text input and returns text output
    Input: text string
    Output: same text string (doesn't actually speak, just returns)
    
    Usage: result = tts_function("hello")  # returns "hello"
    """
    # FUCKING RETURN THE INPUT TEXT
    return text

def stt_function(timeout=5):
    """
    STT function that listens for speech and returns text
    
    Input: timeout in seconds (optional, default 5)
    Output: recognized text string or empty string
    
    Usage: speech = stt_function(10)  # listens for 10 seconds
    """
    recognized_text = ""
    stop_listening = threading.Event()
    
    def callback(indata, frames, time_info, status):
        nonlocal recognized_text
        
        if rec.AcceptWaveform(bytes(indata)):
            result = json.loads(rec.Result())
            text = result.get("text", "").strip()
            if text:
                recognized_text = text
                stop_listening.set()  # Got result, stop listening
    
    # Start listening
    with sd.RawInputStream(samplerate=16000, blocksize=4000,
                          dtype='int16', channels=1, callback=callback):
        start_time = time.time()
        
        # Wait for timeout or speech
        while not stop_listening.is_set() and (time.time() - start_time < timeout):
            time.sleep(0.1)
    
    # FUCKING RETURN THE RECOGNIZED TEXT
    return recognized_text

# ==== REST OF THE ORIGINAL CODE (UNCHANGED) ====
tts_queue = queue.Queue()
tts_active = False

def tts_worker():
    global tts_active
    while True:
        text = tts_queue.get()
        if text is None:
            break
            
        tts_active = True
        try:
            import pyttsx3
            
            engine = pyttsx3.init()
            
            voices = engine.getProperty('voices')
            if voices:
                engine.setProperty('voice', voices[0].id)
            engine.setProperty('rate', 180)
            
            engine.say(text)
            engine.runAndWait()
            
            engine.stop()
            del engine
            
            print(f"✓ Said: '{text}'")
            
        except Exception as e:
            print(f"TTS error: {e}")
        finally:
            tts_active = False
            tts_queue.task_done()
            
        time.sleep(0.1)

threading.Thread(target=tts_worker, daemon=True).start()

# ==== WAKE & STOP WORDS ====
WAKE_WORD = "hey glasses"
STOP_WORD = "stop glasses"
active = False

# ==== COMMAND HISTORY ====
commands_file = "output/commands.json"
if os.path.exists(commands_file):
    with open(commands_file, "r", encoding="utf-8") as f:
        commands = json.load(f)
    command_counter = len(commands)
else:
    commands = {}
    command_counter = 0

# ==== SIMPLE CALLBACK ====
def on_final_output(text):
    global command_counter
    
    text_lower = text.lower().strip()
    if not text_lower or text_lower == WAKE_WORD:
        return
    
    command_counter += 1
    commands[str(command_counter)] = text
    
    try:
        with open(commands_file, "w", encoding="utf-8") as f:
            json.dump(commands, f, indent=2)
    except:
        pass
    
    print(f"[{command_counter}] {text}")
    tts_queue.put(text)

# ==== SIMPLE LISTENER ====
def listen_for_commands():
    global active
    
    def callback(indata, frames, time_info, status):
        global active
        
        if tts_active:
            return
            
        if rec.AcceptWaveform(bytes(indata)):
            result = json.loads(rec.Result())
            text = result.get("text", "").lower().strip()
            
            if not text:
                return
            
            if not active:
                if WAKE_WORD in text:
                    active = True
                    print("🔊 Activated!")
                    tts_queue.put("I'm listening")
            else:
                if STOP_WORD in text:
                    active = False
                    print("🔇 Deactivated")
                    tts_queue.put("Goodbye")
                else:
                    on_final_output(text)
    
    with sd.RawInputStream(samplerate=16000, blocksize=4000, 
                          dtype='int16', channels=1, callback=callback):
        print(f"👂 Say '{WAKE_WORD}' to start, '{STOP_WORD}' to stop")
        print("Press Ctrl+C to exit")
        print("-" * 50)
        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            tts_queue.put(None)

# ==== ALTERNATIVE TTS ====
def use_windows_tts():
    import win32com.client
    
    def windows_tts_worker():
        global tts_active
        while True:
            text = tts_queue.get()
            if text is None:
                break
                
            tts_active = True
            try:
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                speaker.Speak(text)
                del speaker
                print(f"✓ Said: '{text}'")
            except Exception as e:
                print(f"TTS error: {e}")
            finally:
                tts_active = False
                tts_queue.task_done()
            time.sleep(0.1)
    
    threading.Thread(target=windows_tts_worker, daemon=True).start()

# ==== DEMO OF YOUR TWO FUNCTIONS ====
def demo_your_functions():
    """
    Show how to use your two fucking functions
    """
    print("=" * 50)
    print("DEMO OF YOUR TWO FUCKING FUNCTIONS:")
    print("=" * 50)
    
    # 1. TTS function demo
    print("\n1. TTS FUNCTION (text in → text out):")
    result = tts_function("Hello world")
    print(f"   Input: 'Hello world'")
    print(f"   Output: '{result}'")
    print(f"   (Returns what you give it)")
    
    # 2. STT function demo
    print("\n2. STT FUNCTION (listens → returns text):")
    print("   Speak something in the next 5 seconds...")
    speech = stt_function(5)
    
    if speech:
        print(f"   Output: '{speech}'")
    else:
        print("   Output: '' (no speech detected)")
    
    print("\n" + "=" * 50)

# ==== START ====
if _name_ == "_main_":
    # Run demo first
    demo_your_functions()
    
    # Then run the original system if you want
    choice = input("\nRun full voice assistant? (y/n): ").lower()
    if choice == 'y':
        try:
            import win32com.client
            print("Using Windows TTS")
            use_windows_tts()
        except ImportError:
            print("Using pyttsx3")
        
        listen_for_commands()
    else:
        print("\nYour two functions are ready to use:")
        print("1. tts_function(text) → returns the text")
        print("2. stt_function(timeout=5) → listens and returns text")
        print("\nExample:")
        print("  speech = stt_function(10)")
        print("  if speech:")
        print("      result = tts_function(speech)")