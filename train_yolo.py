# train_yolo.py
from ultralytics import YOLO
import os

# Path to your YAML dataset file
dataset_yaml = "E:/New folder/leaf_dataset.yaml"

# Load pre-trained YOLOv8 nano model
model = YOLO("yolov8n.pt")  # you can use yolov8s.pt for small, yolov8m.pt for medium

# Create output folder if not exists
output_dir = "LeafNet"
os.makedirs(output_dir, exist_ok=True)

# Start training
model.train(
    data=dataset_yaml,   # YAML file path
    epochs=50,           # number of training cycles
    imgsz=640,           # image size (YOLOv8 standard)
    batch=16,            # batch size
    project=output_dir,  # folder to save results
    name="yolo_leafnet", # subfolder name for this training
    exist_ok=True        # if folder exists, overwrite
)

print("✅ Training Completed!")
print(f"Model weights saved at: {output_dir}/yolo_leafnet/weights/best.pt")
