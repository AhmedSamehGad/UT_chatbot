import time
from model import predict_label, classifier
from speech_model import speech_to_text, text_to_speech

WAKE_WORD = "hey glasses"

labels_dict = {
    0: {
        "response": "I'll describe your surroundings for you.",
        "detail": "Scanning the area. I see "
    },
    1: {
        "response": "I'll read the text for you.",
        "detail": "It says "
    },
    2: {
        "response": "I'll identify objects around you.",
        "detail": "I can see "
    },
    3: {
        "response": "I'll check for obstacles.",
        "detail": ""
    }
}

def simulate_processing():
    time.sleep(0.6)

def generate_response(user_input):
    label = predict_label(user_input)

    if label not in labels_dict:
        return "I did not understand. Please try again."

    info = labels_dict[label]
    response = info["response"] + " " + info["detail"]

    if label == 0:
        response += "a room with furniture, a window on your left, and a door ahead."
    elif label == 1:
        response += "Exit sign with safety instructions below."
    elif label == 2:
        response += "a chair, a table with a laptop, and a water bottle."
    elif label == 3:
        response += "The path is clear for five meters, then there is a small step."

    if hasattr(classifier, "get_confidence"):
        try:
            processed = classifier.preprocess_text(user_input)
            encoded = classifier.vectorizer.transform([processed])
            confidence = classifier.get_confidence(encoded)
            if confidence < 0.5:
                response += " I am not completely sure."
        except:
            pass

    return response

def wait_for_wake_word():
    while True:
        text = speech_to_text(timeout=4)
        if not text:
            continue

        print("Heard:", text)

        if WAKE_WORD in text.lower():
            text_to_speech("Yes. What do you need?")
            return

def listen_for_command():
    return speech_to_text(timeout=6)

def main():
    if classifier is None or classifier.model is None:
        print("Warning: Model not loaded")

    print("Smart Glasses Assistant Started")
    print("Say 'hey glasses' to activate")

    text_to_speech("Smart glasses assistant is ready")

    while True:
        wait_for_wake_word()

        command = listen_for_command()
        if not command:
            text_to_speech("I did not hear any command")
            continue

        print("Command:", command)

        if command.lower() in ["exit", "quit", "stop"]:
            text_to_speech("Goodbye. Stay safe.")
            break

        simulate_processing()
        response = generate_response(command)

        print("Chatbot:", response)
        text_to_speech(response)

if __name__ == "__main__":
    main()
