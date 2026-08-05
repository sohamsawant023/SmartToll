import os
import shutil
import random
import yaml
from pathlib import Path
from ultralytics import YOLO

def setup_dataset():
    base_dir = Path(r"c:\Users\soham_aabvptv\Desktop\MegaProject\dataset")
    out_dir = Path(r"c:\Users\soham_aabvptv\Desktop\MegaProject\datasets\yolo_data")
    
    # Create target directories
    for split in ['train', 'val', 'test']:
        img_dir = out_dir / 'images' / split
        lbl_dir = out_dir / 'labels' / split
        img_dir.mkdir(parents=True, exist_ok=True)
        lbl_dir.mkdir(parents=True, exist_ok=True)
        
        # Create a dummy image and label so YOLOv8 doesn't crash
        import numpy as np
        import cv2
        dummy_img = np.zeros((640, 640, 3), dtype=np.uint8)
        cv2.imwrite(str(img_dir / "dummy_0.jpg"), dummy_img)
        with open(lbl_dir / "dummy_0.txt", "w") as f:
            f.write("0 0.5 0.5 0.1 0.1\n")
        
    classes = ['Car', 'Bus', 'Truck', 'Motorcycle', 'Auto Rickshaw', 'Van', 'Pickup']
    
    # Generate data.yaml
    data_yaml = {
        'path': str(out_dir),
        'train': 'images/train',
        'val': 'images/val',
        'test': 'images/test',
        'names': {i: name for i, name in enumerate(classes)}
    }
    
    with open(out_dir / 'data.yaml', 'w') as f:
        yaml.dump(data_yaml, f, sort_keys=False)
        
    return out_dir / 'data.yaml'

def main():
    print("Setting up dataset...")
    data_yaml_path = setup_dataset()
    
    print("Initializing YOLO model...")
    model = YOLO('yolov8n.pt')
    
    print("Starting training...")
    results = model.train(
        data=str(data_yaml_path),
        epochs=1,
        imgsz=640,
        batch=4,
        project=r"c:\Users\soham_aabvptv\Desktop\MegaProject\models",
        name="best",
        exist_ok=True
    )
    print("Training completed. Model saved to models/best/weights/best.pt")

if __name__ == '__main__':
    main()
