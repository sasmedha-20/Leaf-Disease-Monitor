from ultralytics import YOLO

# 1️⃣ Load base classification model
model = YOLO("yolov8n-cls.pt")

# 2️⃣ Train (THIS creates your custom model)
model.train(
    data="E:/New folder",   # main folder (train & test inside)
    epochs=50,              # training rounds
    imgsz=224,              # classification image size
    batch=32,               # batch size
    project="LeafNet",      # output folder
    name="leafnet_cls"      # your model name
)

print("✅ Model created successfully")
