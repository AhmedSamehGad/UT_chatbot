# Smart Glasses Assistant

An offline voice assistant prototype for a pair of smart glasses. You say "hey glasses", it listens to your command, and it answers out loud. Three of its four commands look through a camera: one describes the objects in front of you, one reads text off a page or a sign, and the other two answer from a fixed script.

Everything runs locally. There is no cloud service, no API key and no internet connection needed once the models are on disk.

## What it actually is

It is a Python program that runs on a laptop or desktop, not on a pair of glasses. It uses the machine's webcam (or a phone camera exposed as a webcam), the machine's microphone and the machine's speakers. The "glasses" part is the idea being prototyped, not the hardware in this repository: there is no display, no bone-conduction audio and no glasses-specific SDK anywhere in the code.

The pipeline is:

1. **Speech to text** - [Vosk](https://alphacephei.com/vosk/) runs a small English model offline on the microphone stream. It listens in four-second windows until it hears the wake word, then in a six-second window for the command.
2. **Intent classification** - the recognised sentence goes through a TF-IDF vectoriser and a k-nearest-neighbours classifier into one of four intents. This is the `smart_glasses_model.pkl` file.
3. **Action** - depending on the intent, it runs YOLOv8 object detection for five seconds, or grabs one camera frame and runs it through Tesseract OCR, or returns a fixed sentence.
4. **Text to speech** - [pyttsx3](https://pyttsx3.readthedocs.io/) speaks the answer through the system voices.

## The four intents

| Label | Intent | Example phrases | What it does |
| --- | --- | --- | --- |
| 0 | describe | "describe my surroundings", "what is around me" | Runs YOLOv8 on the camera for 5 seconds and lists what it saw, with counts: "I see person (2), chair (1)" |
| 1 | read_text | "read the text", "read the sign for me" | Captures one frame, binarises it and runs Tesseract OCR, then speaks "It says: ..." |
| 2 | objects | "identify objects", "what objects are in front of me" | Returns a fixed sentence. It does **not** touch the camera. |
| 3 | obstacles | "detect obstacles", "is the path clear" | Returns a fixed sentence. It does **not** touch the camera, and nothing here measures distance. |

The classifier was trained on 312 phrasings across those four intents. It has no "unknown" class, so anything it does not recognise falls back to intent 0 and triggers a five-second object detection.

## Hardware and software it expects

- **Windows** is what it was written on and the only place the two hard-coded defaults pointed. The code now runs anywhere Python and the models do, but the paths in this README are the ones that were used.
- A **webcam** on camera index 0, or a phone camera published as a webcam (the `droidcamtest.py` script is a leftover check for exactly that, using the DroidCam app). Change the index with `CAMERA_INDEX` if the camera is not index 0.
- A **microphone** and **speakers**. The Vosk model expects 16 kHz mono input; `sounddevice` handles the conversion from the default input device.
- **Python 3.12** was used for the committed bytecode; anything 3.9+ should be fine.
- **[Tesseract OCR](https://github.com/tesseract-ocr/tesseract)** installed as a system program. It is not a pip package. On Windows the default installer path `C:\Program Files\Tesseract-OCR\tesseract.exe` is used unless `TESSERACT_CMD` says otherwise.
- A **Vosk model** unpacked somewhere on disk. The default is a folder called `vosk-model-small-en-us-0.15` next to the scripts. Download it from https://alphacephei.com/vosk/models (about 40 MB). Point `VOSK_MODEL_PATH` at it if it lives elsewhere.

## Install

```bash
pip install -r requirements.txt
```

Then install Tesseract and download the Vosk model as described above.

## Run

```bash
python chatbot.py
```

It says "Smart glasses assistant is ready" and starts listening. Say **"hey glasses"**, wait for "Yes. What do you need?", then say a command such as "describe my surroundings". Say "exit", "quit" or "stop" to end it.

### Configuration

All three settings are environment variables, with the original Windows behaviour as the default:

| Variable | Default | Meaning |
| --- | --- | --- |
| `TESSERACT_CMD` | `tesseract` on PATH, else `C:\Program Files\Tesseract-OCR\tesseract.exe` | Path to the Tesseract executable |
| `CAMERA_INDEX` | `0` | OpenCV camera index |
| `VOSK_MODEL_PATH` | `vosk-model-small-en-us-0.15` | Folder holding the unpacked Vosk model |

```bash
# Windows
set TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
# Linux / macOS
export TESSERACT_CMD=/usr/bin/tesseract
```

## The two model files

- **`smart_glasses_model.pkl`** (26 KB) is the intent classifier: a `TfidfVectorizer` (1-3 word n-grams, 96-term vocabulary), a `KNeighborsClassifier` (k=5, cosine distance), a `LabelEncoder` and the 312 training phrases with their labels. It was pickled with scikit-learn 1.8.0, which is why `requirements.txt` pins that version; other versions load it with a warning. It needs no training data to work, which is why it is committed.
- **`yolov8n.pt`** (6.3 MB) is the object detector: Ultralytics YOLOv8 nano. It is the stock COCO model, so it recognises the 80 everyday COCO classes (person, chair, car, bottle, laptop and so on) and nothing else. It is the same file Ultralytics ships, not a model fine-tuned for this project.

Both are committed on purpose. They are the two files that make the thing run without any setup, and the repository is small enough to carry them. They are large binaries, so if this grows further they are the first candidates for Git LFS.

## Training

`train.py` retrains the intent classifier from a CSV with `command` and `label` columns:

```bash
python train.py --csv my_dataset.csv --retrain
```

The dataset the committed model was trained on is **not in this repository**, so the model cannot be reproduced from scratch here. Without `smart_glasses_model.pkl` and without a CSV, the program stops with a clear error instead of guessing.

`train_objects.py` is the fine-tuning script for the detector, and it points at `./homeobjects-3K/HomeObjects-3K.yaml`, a dataset that is not in this repository either. The committed `yolov8n.pt` is the stock COCO model, so there is no evidence in the repository that this fine-tune was ever run.

`test_description.py` is a batch test that pushes phrasings and edge cases through the intent classifier and reports accuracy and response time. It needs no camera or microphone:

```bash
python test_description.py
```

## What works, and what does not

Works, and was checked without the hardware:

- The intent classifier loads and classifies correctly. "describe my surroundings" and "what is around me" return describe; "read the sign for me" returns read_text; "identify objects" returns objects; "detect obstacles" and "is the path clear" return obstacles.
- The object detector loads and runs inference on an image.
- OCR runs through Tesseract on a captured frame.
- Text to speech speaks through the system voices.

Does not work, or is not built:

- **There is no glasses hardware.** Output is the PC speakers, input is the PC microphone and webcam.
- **The `objects` and `obstacles` intents are placeholders.** They answer "I can identify objects around you" and "The path seems clear" without looking at anything. Only `describe` runs detection, and only `read_text` runs OCR.
- **Unknown commands become a description.** With no unknown class, "play music" or "hello" fall back to intent 0 and start a five-second detection.
- **Each describe takes five seconds** by design: it averages detections over a five-second window, so it is slow and it holds the camera the whole time.
- **The wake word has to land inside a four-second window.** Say it in one breath; a phrase split across two windows is missed.
- **No tests.** There is no test suite; `test_description.py` is a manual script, not a test suite.
- **`main.py` and `cross_val.py` are early experiments.** They are a small text chatbot for "hello / add / multiply" from before the glasses work, kept only because they were part of the original commits. They are unrelated to the assistant and are not imported by it.

## Repository layout

| File | What it is |
| --- | --- |
| `chatbot.py` | The assistant: wake word, command loop, camera, detection, OCR, speech |
| `speech_model.py` | Vosk speech-to-text and pyttsx3 text-to-speech wrappers |
| `model.py` | The intent classifier: training, loading, prediction, keyword fallback |
| `smart_glasses_model.pkl` | The trained intent classifier |
| `yolov8n.pt` | YOLOv8n COCO object detector |
| `train.py` | Retrain the intent classifier from a CSV |
| `train_objects.py` | Fine-tune the object detector (dataset not included) |
| `test_description.py` | Batch test of the intent classifier |
| `droidcamtest.py` | Opens a camera to check it works (used for DroidCam) |
| `main.py`, `cross_val.py` | Early, unrelated text-chatbot experiments |

## Licence

MIT, see [LICENSE](LICENSE).
