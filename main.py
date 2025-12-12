import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import LabelEncoder
from difflib import get_close_matches

commands = ["hello", "add", "multiply", "hi", "sum", "product"]
responses = [0, 1, 2, 0, 1, 2]

encoder = LabelEncoder()
X = encoder.fit_transform(commands).reshape(-1, 1)
y = np.array(responses)

model = KNeighborsClassifier(n_neighbors=1)
model.fit(X, y)

def chatbot(user_input):
    matches = get_close_matches(user_input, commands, n=1, cutoff=0.4)

    if matches:
        user_input = matches[0]
    else:
        return "I don't understand that command."

    encoded_input = encoder.transform([user_input]).reshape(-1, 1)
    pred_label = model.predict(encoded_input)[0]

    if pred_label == 0:
        return "Hello! How can I help you?"
    elif pred_label == 1:
        return "Enter numbers separated by space to add."
    elif pred_label == 2:
        return "Enter numbers separated by space to multiply."
    else:
        return "I don't understand that command."

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Chatbot: Goodbye!")
        break
    print("Chatbot:", chatbot(user_input))
