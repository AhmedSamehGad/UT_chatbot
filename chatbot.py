import json
import time
import threading
import queue
from model import predict_label, classifier

# Import voice functions from voice_functions.py
from speech_model import text_to_speech, speech_to_text

# ==== TTS QUEUE AND WORKER (For non-blocking speech) ====
tts_queue = queue.Queue()
tts_active = False

def tts_worker():
    """Worker thread to handle TTS requests"""
    global tts_active
    while True:
        text = tts_queue.get()
        if text is None:  # Shutdown signal
            break
            
        tts_active = True
        try:
            text_to_speech(text)
        except Exception as e:
            print(f"TTS error in worker: {e}")
        finally:
            tts_active = False
            tts_queue.task_done()
        time.sleep(0.1)

# Start TTS worker thread
tts_thread = threading.Thread(target=tts_worker, daemon=True)
tts_thread.start()

# ==== VOICE CHATBOT CLASS ====
class VoiceChatbot:
    def __init__(self):
        self.conversation_history = []
        self.active = False
        self.wake_word = "hey glasses"
        self.stop_word = "stop glasses"
        self.commands_file = "output/commands.json"
        self.command_counter = 0
        self.commands = {}
        
        # Load existing commands
        self.load_commands()
        
        # Initialize speech recognition
        self.init_speech_recognition()
        
        # Print welcome message
        self.print_welcome()
    
    def load_commands(self):
        """Load command history from file"""
        try:
            if os.path.exists(self.commands_file):
                with open(self.commands_file, "r", encoding="utf-8") as f:
                    self.commands = json.load(f)
                self.command_counter = len(self.commands)
            else:
                self.commands = {}
                self.command_counter = 0
        except:
            self.commands = {}
            self.command_counter = 0
    
    def save_command(self, text):
        """Save command to history file"""
        if text.lower() in [self.wake_word, self.stop_word]:
            return
        
        self.command_counter += 1
        self.commands[str(self.command_counter)] = text
        
        try:
            # Ensure output directory exists
            os.makedirs("output", exist_ok=True)
            
            with open(self.commands_file, "w", encoding="utf-8") as f:
                json.dump(self.commands, f, indent=2)
        except Exception as e:
            print(f"Error saving command: {e}")
        
        print(f"[Command #{self.command_counter} saved]")
    
    def init_speech_recognition(self):
        """Initialize speech recognition components"""
        try:
            from vosk import Model, KaldiRecognizer
            import sounddevice as sd
            
            # Model path (update this to your actual path)
            model_path = r"C:\vosk-model-small-en-us-0.15"
            self.model = Model(model_path)
            self.rec = KaldiRecognizer(self.model, 16000)
            self.sd = sd
            self.speech_ready = True
            print("✓ Speech recognition initialized")
        except Exception as e:
            print(f"✗ Speech recognition initialization failed: {e}")
            self.speech_ready = False
    
    def print_welcome(self):
        """Print welcome message and instructions"""
        welcome_text = """
╔══════════════════════════════════════════════════════╗
║      SMART GLASSES ASSISTANT FOR VISUALLY IMPAIRED   ║
╚══════════════════════════════════════════════════════╝

I can help you with:
• Describe surroundings
• Read text  
• Identify objects
• Detect obstacles

VOICE MODE:
Say 'HEY GLASSES' to activate voice control
Say 'STOP GLASSES' to deactivate

Examples you can say:
• "Describe what's around me"
• "Read that sign"
• "What objects are here" 
• "Is the path clear"

TEXT MODE:
Type 'help' for more examples
Type 'menu' to see categories
Type 'voice' to switch to voice mode
Type 'exit' to quit
        """
        print(welcome_text)
        
        # Speak welcome message
        tts_queue.put("Welcome to Smart Glasses Assistant. Say hey glasses to begin voice mode.")
    
    def print_help(self):
        """Print detailed help information"""
        print("\n" + "="*60)
        print("COMMAND HELP")
        print("="*60)
        
        for label, info in self.labels_dict.items():
            print(f"\n{info['response'].replace('I\'ll ', '')}")
            print(f"  Examples:")
            for example in info["examples"]:
                print(f"    • {example}")
        
        print("\n" + "-"*60)
        print("Voice Commands:")
        print("  • 'hey glasses' - Activate voice mode")
        print("  • 'stop glasses' - Deactivate voice mode")
        print("  • 'repeat that' - Repeat last response")
        print("  • 'what can you do' - List capabilities")
        print("-"*60)
    
    def simulate_processing(self):
        """Simulate processing time for realism"""
        print("Processing", end="", flush=True)
        for _ in range(3):
            print(".", end="", flush=True)
            time.sleep(0.3)
        print()
    
    def process_text_command(self, user_input):
        """Process text input command"""
        print(f"\nYou: {user_input}")
        
        # Add to history
        self.conversation_history.append(f"You: {user_input}")
        
        # Show processing indicator
        print("Assistant: ", end="", flush=True)
        self.simulate_processing()
        
        # Get prediction
        label = predict_label(user_input)
        
        # Get response
        response = self.get_response_for_label(label)
        
        print(f"Assistant: {response}")
        self.conversation_history.append(f"Assistant: {response}")
        
        # Speak the response
        tts_queue.put(response)
        
        # Save command
        self.save_command(user_input)
        
        return response
    
    def get_response_for_label(self, label):
        """Get response based on label"""
        if label in labels_dict:
            response_info = labels_dict[label]
            response = response_info["response"]
            
            # Add more detail for demonstration
            if "detail" in response_info:
                response += " " + response_info["detail"]
                
                # Add simulated details based on label
                if label == 0:
                    response += "a room with furniture, a window to your left, and a door ahead."
                elif label == 1:
                    response += "'Exit' in bold letters, with additional safety instructions below."
                elif label == 2:
                    response += "a chair, a table with a laptop, and a water bottle."
                elif label == 3:
                    response += "The path is clear for about 5 meters, then there's a small step up."
        else:
            response = "I'm not sure how to help with that. Try asking me to describe surroundings, read text, identify objects, or detect obstacles."
        
        return response
    
    def listen_for_wake_word(self, timeout=10):
        """
        Listen for wake word using speech_to_text
        Returns: True if wake word detected, False if timeout
        """
        print(f"\n👂 Listening for wake word '{self.wake_word}'... ({timeout}s)")
        print("(Press Ctrl+C to return to text mode)")
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # Use speech_to_text with short timeout
                text = speech_to_text(timeout=2)
                
                if text and self.wake_word in text.lower():
                    print(f"\n✓ Wake word detected: '{text}'")
                    return True
                
                # Small delay to prevent CPU overload
                time.sleep(0.1)
                
            except KeyboardInterrupt:
                print("\n\n↩ Returning to text mode...")
                return False
            except Exception as e:
                print(f"Listening error: {e}")
                time.sleep(1)
        
        return False
    
    def voice_command_mode(self):
        """Handle voice command mode"""
        print("\n🔊 VOICE COMMAND MODE ACTIVATED")
        print("I'm listening for your commands...")
        print(f"Say '{self.stop_word}' to deactivate")
        print("-" * 50)
        
        tts_queue.put("Voice mode activated. I'm listening.")
        
        while self.active:
            try:
                # Listen for command
                print("\nSpeak your command...")
                command = speech_to_text(timeout=10)
                
                if not command:
                    continue
                
                command_lower = command.lower().strip()
                
                # Check for stop word
                if self.stop_word in command_lower:
                    print(f"\n✗ Stop word detected: '{command}'")
                    self.active = False
                    tts_queue.put("Voice mode deactivated.")
                    break
                
                # Process the command
                response = self.process_text_command(command)
                
                # Ask if user wants to continue
                print("\nStill listening... (say another command or 'stop glasses')")
                
            except KeyboardInterrupt:
                print("\n\n↩ Returning to text mode...")
                self.active = False
                break
            except Exception as e:
                print(f"Voice command error: {e}")
                tts_queue.put("Sorry, I encountered an error.")
                time.sleep(1)
    
    def text_command_mode(self):
        """Handle text command mode"""
        print("\n⌨️ TEXT COMMAND MODE")
        print("-" * 50)
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if not user_input:
                    continue
                
                user_input_lower = user_input.lower()
                
                # Check for special commands
                if user_input_lower in ["exit", "quit", "bye"]:
                    print("\nAssistant: Goodbye! Stay safe!")
                    tts_queue.put("Goodbye!")
                    tts_queue.put(None)  # Shutdown signal
                    break
                
                elif user_input_lower in ["help", "examples"]:
                    self.print_help()
                    continue
                
                elif user_input_lower in ["menu", "categories"]:
                    self.print_welcome()
                    continue
                
                elif user_input_lower in ["voice", "speak", "listen"]:
                    print("\nSwitching to voice mode...")
                    self.activate_voice_mode()
                    continue
                
                elif user_input_lower in ["history", "log"]:
                    print("\nConversation History:")
                    for entry in self.conversation_history[-10:]:
                        print(entry)
                    continue
                
                elif user_input_lower in ["status", "model"]:
                    if hasattr(classifier, 'model') and classifier.model is not None:
                        print(f"\nModel Status: Ready")
                        print(f"Vocabulary size: {len(classifier.vectorizer.vocabulary_)}")
                    else:
                        print("\nModel Status: Not loaded")
                    continue
                
                elif user_input_lower == "clear":
                    self.conversation_history = []
                    print("\nConversation history cleared")
                    continue
                
                # Process regular command
                self.process_text_command(user_input)
                
            except KeyboardInterrupt:
                print("\n\n↩ Returning to main menu...")
                break
            except Exception as e:
                print(f"\nAssistant: I encountered an error: {str(e)}")
                print("Please try rephrasing your command.")
    
    def activate_voice_mode(self):
        """Activate voice mode with wake word detection"""
        # Listen for wake word
        if self.listen_for_wake_word(timeout=15):
            self.active = True
            self.voice_command_mode()
        else:
            print("\n⏱️ Wake word not detected. Returning to text mode...")
    
    def run(self):
        """Main run loop"""
        print("\nSelect mode:")
        print("1. Text command mode (type commands)")
        print("2. Voice command mode (speak commands)")
        print("3. Demo voice functions")
        print("4. Exit")
        
        while True:
            try:
                choice = input("\nEnter choice (1-4): ").strip()
                
                if choice == "1":
                    self.text_command_mode()
                elif choice == "2":
                    self.activate_voice_mode()
                elif choice == "3":
                    self.demo_voice_functions()
                elif choice == "4":
                    print("\nGoodbye!")
                    tts_queue.put(None)  # Shutdown signal
                    break
                else:
                    print("Please enter 1, 2, 3, or 4")
                    
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                tts_queue.put(None)
                break
    
    def demo_voice_functions(self):
        """Demo the voice functions"""
        print("\n" + "="*60)
        print("VOICE FUNCTIONS DEMO")
        print("="*60)
        
        # Demo TTS
        print("\n1. Testing Text-to-Speech:")
        demo_text = "This is a test of the text to speech function"
        print(f"   Speaking: '{demo_text}'")
        text_to_speech(demo_text)
        
        # Demo STT
        print("\n2. Testing Speech-to-Text:")
        print("   Speak something in the next 5 seconds...")
        speech = speech_to_text(timeout=5)
        
        if speech:
            print(f"   You said: '{speech}'")
            # Speak it back
            print("   Speaking it back...")
            text_to_speech(f"You said: {speech}")
        else:
            print("   No speech detected")
        
        # Demo chatbot integration
        print("\n3. Testing Chatbot Integration:")
        test_commands = [
            "describe the room",
            "read that text",
            "what objects are here",
            "is there an obstacle"
        ]
        
        for cmd in test_commands:
            label = predict_label(cmd)
            if label in labels_dict:
                print(f"   '{cmd}' → {labels_dict[label]['response']}")
        
        print("\n" + "="*60)
        input("\nPress Enter to continue...")

# ==== MAIN EXECUTION ====
if __name__ == "__main__":
    import os
    
    # Check if model is loaded
    if classifier is None or classifier.model is None:
        print("Warning: Model not properly initialized. Using fallback classification.")
    
    # Create chatbot instance and run
    chatbot = VoiceChatbot()
    chatbot.run()