import time
from model import predict_label, classifier

# Enhanced response mapping with more natural responses
labels_dict = {
    0: {
        "response": "I'll describe your surroundings for you.",
        "detail": "Scanning the area... I see ",
        "examples": ["describe what's around", "tell me about this place", "what do you see"]
    },
    1: {
        "response": "I'll read the text for you.",
        "detail": "Processing text... It says: ",
        "examples": ["read that sign", "what does this say", "read the text"]
    },
    2: {
        "response": "I'll identify objects around you.",
        "detail": "Identifying objects... I can see ",
        "examples": ["what objects are here", "identify that thing", "what is this"]
    },
    3: {
        "response": "I'll check for obstacles.",
        "detail": "Scanning for obstacles... ",
        "examples": ["is the path clear", "any obstacles ahead", "detect obstacles"]
    }
}

def get_suggestions():
    """Get example commands for each category"""
    suggestions = []
    for label, info in labels_dict.items():
        suggestions.extend(info["examples"][:2])  # Take 2 examples from each category
    return suggestions

def print_welcome():
    """Print welcome message and instructions"""
    print("\n" + "="*60)
    print("SMART GLASSES ASSISTANT FOR VISUALLY IMPAIRED")
    print("="*60)
    print("\nI can help you with:")
    print("  0. Describe surroundings")
    print("  1. Read text")
    print("  2. Identify objects")
    print("  3. Detect obstacles")
    print("\nExample commands:")
    
    suggestions = get_suggestions()
    for i, suggestion in enumerate(suggestions):
        print(f"  - {suggestion}")
        if (i + 1) % 4 == 0:  # Print 4 per line
            print()
    
    print("\nType 'help' for more examples, 'menu' to see categories, or 'exit' to quit.")
    print("-"*60)

def print_help():
    """Print detailed help information"""
    print("\n" + "="*60)
    print("COMMAND HELP")
    print("="*60)
    
    for label, info in labels_dict.items():
        print(f"\nLabel {label}: {info['response'].replace('I\'ll ', '')}")
        print(f"  Examples:")
        for example in info["examples"]:
            print(f"    • {example}")
    
    print("\n" + "-"*60)
    print("Tips:")
    print("  • Be specific (e.g., 'read the sign on the door')")
    print("  • Add 'please' for politeness (e.g., 'please describe surroundings')")
    print("  • Ask about specific directions (e.g., 'what's to my left?')")
    print("-"*60)

def simulate_processing():
    """Simulate processing time for realism"""
    print(".", end="", flush=True)
    time.sleep(0.3)
    print(".", end="", flush=True)
    time.sleep(0.3)
    print(".", end="", flush=True)
    time.sleep(0.3)
    print()

def main():
    print_welcome()
    
    conversation_history = []
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            # Add to history
            conversation_history.append(f"You: {user_input}")
            
            # Check for special commands
            if user_input.lower() in ["exit", "quit", "bye"]:
                print("\nChatbot: Goodbye! Stay safe!")
                break
            elif user_input.lower() in ["help", "examples"]:
                print_help()
                continue
            elif user_input.lower() in ["menu", "categories"]:
                print_welcome()
                continue
            elif user_input.lower() in ["history", "log"]:
                print("\nConversation History:")
                for entry in conversation_history[-10:]:  # Last 10 entries
                    print(entry)
                continue
            elif user_input.lower() in ["status", "model"]:
                if hasattr(classifier, 'model') and classifier.model is not None:
                    print(f"\nModel Status: Ready")
                    print(f"Vocabulary size: {len(classifier.vectorizer.vocabulary_)}")
                else:
                    print("\nModel Status: Not loaded")
                continue
            
            # Show processing indicator
            print("Chatbot: ", end="", flush=True)
            simulate_processing()
            
            # Get prediction
            label = predict_label(user_input)
            
            # Get response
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
                
                # Add confidence indicator if available
                if hasattr(classifier, 'get_confidence'):
                    try:
                        processed_input = classifier.preprocess_text(user_input)
                        encoded = classifier.vectorizer.transform([processed_input])
                        confidence = classifier.get_confidence(encoded)
                        if confidence < 0.5:
                            response += " (I'm not completely sure about this)"
                    except:
                        pass
            else:
                response = "I'm not sure how to help with that. Try asking me to describe surroundings, read text, identify objects, or detect obstacles."
            
            print(f"Chatbot: {response}")
            conversation_history.append(f"Chatbot: {response}")
            
        except KeyboardInterrupt:
            print("\n\nChatbot: Session interrupted. Type 'exit' to quit.")
        except Exception as e:
            print(f"\nChatbot: I encountered an error: {str(e)}")
            print("Please try rephrasing your command.")

if __name__ == "__main__":
    # Check if model is loaded
    if classifier is None or classifier.model is None:
        print("Warning: Model not properly initialized. Using fallback classification.")
    
    main()