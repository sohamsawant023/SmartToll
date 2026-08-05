import os
import json
import yaml
from pathlib import Path

def fix_validation():
    dataset_yaml = r"C:\Users\soham_aabvptv\Desktop\MegaProject\datasets\merged_dataset\data.yaml"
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
        # Correctly get the labels dir since split_path_rel is e.g. "valid/images"
        labels_dir = base_path / images_dir.parent.name / 'labels'
            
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
        
    print(json.dumps(report, indent=4))
    
    with open(base_path / 'dataset_validation_report.json', 'w') as f:
        json.dump(report, f, indent=4)

if __name__ == "__main__":
    fix_validation()
