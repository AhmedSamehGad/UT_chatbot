    # smart_glasses_assistant_yolo_live.py

    import time
    from collections import Counter
    import cv2
    from ultralytics import YOLO

    from model import predict_label, classifier
    from speech_model import speech_to_text, text_to_speech

    WAKE_WORD = "hey glasses"

    # Use pre-trained YOLOv8n model directly
    yolo_model = YOLO("yolov8n.pt")

    labels_dict = {
        0: {
            "response": "I'll describe your surroundings for you.",
            "detail": ""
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


    # =========================
    # YOLO object detection with live window
    # =========================
    def detect_objects_from_camera(duration=5, conf=0.4):
        cap = cv2.VideoCapture(0)
        start = time.time()
        detected_objects = []

        if not cap.isOpened():
            print("Cannot open camera. Check DroidCam or webcam connection.")
            return []

        while time.time() - start < duration:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                break

            results = yolo_model(frame, conf=conf, verbose=False)
            for r in results:
                boxes = r.boxes.xyxy.cpu().numpy()
                classes = r.boxes.cls.cpu().numpy()
                for box, cls in zip(boxes, classes):
                    x1, y1, x2, y2 = map(int, box)
                    label = yolo_model.names[int(cls)]
                    detected_objects.append(label)
                    # Draw bounding box
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(frame, label, (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            cv2.imshow("Camera - YOLO Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        return detected_objects


    # =========================
    # Assistant functions
    # =========================
    def simulate_processing():
        time.sleep(0.6)


    def generate_response(user_input):
        label = predict_label(user_input)

        if label not in labels_dict:
            return "I did not understand. Please try again."

        info = labels_dict[label]
        response = info["response"] + " " + info["detail"]

        if label == 0:
            # Use YOLO to detect objects in live camera feed
            objects = detect_objects_from_camera(duration=5)
            if objects:
                counts = Counter(objects)
                objects_desc = ', '.join([f"{obj} ({cnt})" for obj, cnt in counts.items()])
                response += f"I see {objects_desc}."
            else:
                response += "I could not detect any objects."

        elif label == 1:
            response += "Exit sign with safety instructions below."
        elif label == 2:
            response += "a chair, a table with a laptop, and a water bottle."
        elif label == 3:
            response += "The path is clear for five meters, then there is a small step."

        # Add confidence message if text classifier is unsure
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


    # =========================
    # Main loop
    # =========================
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
