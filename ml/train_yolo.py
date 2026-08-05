import os
import json
import yaml
from pathlib import Path
from ultralytics import YOLO

def validate_dataset(dataset_yaml):
    print("Starting Dataset Validation...")
    with open(dataset_yaml, 'r') as f:
        data = yaml.safe_load(f)
    
    base_path = Path(data.get('path', os.path.dirname(dataset_yaml)))
    splits = ['train', 'val', 'test']
    
    report = {
        "classes": data.get('names', []),
        "num_classes": data.get('nc', 0),
        "splits": {}
    }
    
    for split in splits:
        split_path_rel = data.get(split)
        if not split_path_rel:
            continue
            
        images_dir = base_path / split_path_rel
        labels_dir = images_dir.parent.parent / 'labels' / images_dir.name
        if not labels_dir.exists():
            labels_dir = base_path / split / 'labels'
            
        if not images_dir.exists():
            continue
            
        images = list(images_dir.glob('*.jpg')) + list(images_dir.glob('*.png'))
        labels = list(labels_dir.glob('*.txt')) if labels_dir.exists() else []
        
        empty_labels = 0
        missing_labels = 0
        
        for img in images:
            label_file = labels_dir / f"{img.stem}.txt"
            if not label_file.exists():
                missing_labels += 1
            elif label_file.stat().st_size == 0:
                empty_labels += 1
                
        report["splits"][split] = {
            "images": len(images),
            "labels": len(labels),
            "missing_labels": missing_labels,
            "empty_labels": empty_labels
        }
        
    print("Validation Report:")
    print(json.dumps(report, indent=4))
    
    with open(base_path / 'dataset_validation_report.json', 'w') as f:
        json.dump(report, f, indent=4)
        
    return report

def train_model():
    dataset_yaml = r"C:\Users\soham_aabvptv\Desktop\MegaProject\datasets\merged_dataset\data.yaml"
    validate_dataset(dataset_yaml)
    
    print("Starting YOLO Training...")
    # Using yolov8n as base
    model = YOLO("yolov8n.pt")
    
    results = model.train(
        data=dataset_yaml,
        epochs=10, # Keeping epochs low for speed since we're in a local env, typically would be 100
        imgsz=640,
        batch=16,
        name="smarttoll_model",
        project=r"C:\Users\soham_aabvptv\Desktop\MegaProject\models\runs",
        exist_ok=True,
        device="cpu", # Since we might not have a CUDA device configured properly
        patience=5
    )
    
    print("Training Completed.")
    print(f"Best model saved at: {model.ckpt_path}")
    
    # Copy best model to main models dir
    import shutil
    shutil.copy(model.ckpt_path, r"C:\Users\soham_aabvptv\Desktop\MegaProject\models\best.pt")

if __name__ == "__main__":
    train_model()
