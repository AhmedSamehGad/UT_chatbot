import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import StratifiedKFold, cross_val_score
from difflib import get_close_matches

commands = [
    "hello", "hi", "hey", "greetings", "good morning", "good evening",
    "add", "sum", "addition", "plus",
    "multiply", "product", "times", "multiplication"
]

responses = [
    0, 0, 0, 0, 0, 0,
    1, 1, 1, 1,
    2, 2, 2, 2
]

vectorizer = TfidfVectorizer(ngram_range=(1, 2))
X = vectorizer.fit_transform(commands)
y = np.array(responses)

kf = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
model_for_cv = KNeighborsClassifier(n_neighbors=1, weights='distance')
scores = cross_val_score(model_for_cv, X, y, cv=kf)

print("Model Accuracy:", scores.mean())

model = KNeighborsClassifier(n_neighbors=1, weights='distance')
model.fit(X, y)

def chatbot(user_input):
    match = get_close_matches(user_input, commands, n=1, cutoff=0.3)
    if match:
        user_input = match[0]
    encoded = vectorizer.transform([user_input])
    pred_label = model.predict(encoded)[0]
    if pred_label == 0:
        return "Hello! How can I help you?"
    if pred_label == 1:
        return "Enter numbers separated by space to add."
    if pred_label == 2:
        return "Enter numbers separated by space to multiply."
    return "I don't understand that command."

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in ["exit", "quit"]:
        print("Chatbot: Goodbye!")
        break
    print("Chatbot:", chatbot(user_input))
