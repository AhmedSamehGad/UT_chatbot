import os
import shutil
import time
from collections import Counter

import cv2
import pytesseract
from ultralytics import YOLO

from model import predict_label
from speech_model import speech_to_text, text_to_speech

WAKE_WORD = "hey glasses"

# =========================
# TESSERACT PATH
# Sets the location of the Tesseract OCR executable.
# Order: the TESSERACT_CMD environment variable, then whatever `tesseract` is
# on PATH, then the usual Windows installer location.
# =========================
TESSERACT_CMD = (
    os.environ.get("TESSERACT_CMD")
    or shutil.which("tesseract")
    or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

# =========================
# CAMERA
# Index of the camera OpenCV opens. 0 is the first webcam; a phone running
# DroidCam usually shows up as 1 or 2. Override with CAMERA_INDEX.
# =========================
CAMERA_INDEX = int(os.environ.get("CAMERA_INDEX", "0"))

# =========================
# MODELS
# Loads the pre-trained YOLOv8 model for object detection
# =========================
yolo_model = YOLO("yolov8n.pt")

labels_dict = {
    0: "describe",
    1: "read_text",
    2: "objects",
    3: "obstacles"
}

# =========================
# CAMERA
# Opens the webcam and returns the VideoCapture object
# =========================
def open_camera(index=CAMERA_INDEX):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        return None
    return cap

# =========================
# YOLO OBJECT DETECTION
# Captures video frames for a short duration and detects objects using YOLO
# =========================
def detect_objects(duration=5, conf=0.4):
    cap = open_camera()
    if cap is None:
        return []

    detected = []
    start = time.time()

    while time.time() - start < duration:
        ret, frame = cap.read()
        if not ret:
            break

        results = yolo_model(frame, conf=conf, verbose=False)

        for r in results:
            for cls in r.boxes.cls:
                detected.append(yolo_model.names[int(cls)])

    cap.release()
    return detected

# =========================
# TEXT READING (OCR)
# Captures a single image from the camera and extracts text using Tesseract
# =========================
def read_text_from_camera():
    cap = open_camera()
    if cap is None:
        return "I cannot access the camera."

    time.sleep(1)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        return "I could not capture an image."

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

    text = pytesseract.image_to_string(gray)

    if not text.strip():
        return "I could not read any text."

    return "It says: " + text.strip()

# =========================
# RESPONSE LOGIC
# Decides what action to perform based on the predicted intent
# =========================
def generate_response(command):
    label = predict_label(command)

    if label == 0:
        objects = detect_objects()
        if objects:
            counts = Counter(objects)
            return "I see " + ", ".join(f"{k} ({v})" for k, v in counts.items())
        return "I could not detect any objects."

    if label == 1:
        return read_text_from_camera()

    if label == 2:
        return "I can identify objects around you."

    if label == 3:
        return "The path seems clear."

    return "I did not understand."

# =========================
# VOICE FLOW
# Waits until the wake word is detected via speech recognition
# =========================
def wait_for_wake_word():
    while True:
        text = speech_to_text(timeout=4)
        if text and WAKE_WORD in text.lower():
            text_to_speech("Yes. What do you need?")
            return

# =========================
# COMMAND LISTENER
# Listens for the user's command after activation
# =========================
def listen_for_command():
    return speech_to_text(timeout=6)

# =========================
# MAIN LOOP
# Controls the full assistant workflow
# =========================
def main():
    print("Smart Glasses Assistant Started")
    text_to_speech("Smart glasses assistant is ready")

    while True:
        wait_for_wake_word()
        command = listen_for_command()

        if not command:
            text_to_speech("I did not hear anything.")
            continue

        print("Command:", command)

        if command.lower() in ["exit", "quit", "stop"]:
            text_to_speech("Goodbye. Stay safe.")
            break

        response = generate_response(command)
        print("Assistant:", response)
        text_to_speech(response)

if __name__ == "__main__":
    main()
