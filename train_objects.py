from ultralytics import YOLO

model = YOLO("yolov8n.pt")

model.train(
    data="./homeobjects-3K/HomeObjects-3K.yaml",
    epochs=50,
    imgsz=640,
    batch=8,
    workers=4
)
