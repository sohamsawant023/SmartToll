"""
SmartToll Dataset Scanner, Validator, and Merger.
Scans the dataset/ folder, verifies every image, deduplicates by hash,
reports missing labels, and builds datasets/merged_dataset/.
"""
import os
import sys
import shutil
import hashlib
import json
from pathlib import Path

# ─── Paths ───────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent  # project root (one level above ml/)
DATASET_SRC = ROOT / "dataset"
DATASET_OUT = ROOT / "datasets" / "merged_dataset"

TRAIN_SRC_IMAGES = DATASET_SRC / "No_Apply_Grayscale" / "No_Apply_Grayscale" / "Vehicles_Detection.v8i.yolov8" / "train" / "images"
TRAIN_SRC_LABELS = DATASET_SRC / "No_Apply_Grayscale" / "No_Apply_Grayscale" / "Vehicles_Detection.v8i.yolov8" / "train" / "labels"
VALID_SRC_IMAGES = DATASET_SRC / "No_Apply_Grayscale" / "No_Apply_Grayscale" / "Vehicles_Detection.v8i.yolov8" / "valid" / "images"
VALID_SRC_LABELS = DATASET_SRC / "No_Apply_Grayscale" / "No_Apply_Grayscale" / "Vehicles_Detection.v8i.yolov8" / "valid" / "labels"
TEST_SRC_IMAGES  = DATASET_SRC / "No_Apply_Grayscale" / "No_Apply_Grayscale" / "Vehicles_Detection.v8i.yolov8" / "test"  / "images"
TEST_SRC_LABELS  = DATASET_SRC / "No_Apply_Grayscale" / "No_Apply_Grayscale" / "Vehicles_Detection.v8i.yolov8" / "test"  / "labels"

# ─── Helpers ─────────────────────────────────────────────────────────────────
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def file_hash(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def is_valid_image(path: Path) -> bool:
    try:
        import cv2
        img = cv2.imread(str(path))
        return img is not None and img.shape[0] > 0 and img.shape[1] > 0
    except Exception:
        return False

def is_valid_label(path: Path) -> bool:
    """YOLO label: each line = class_id cx cy w h (all floats)"""
    if not path.exists():
        return False
    content = path.read_text().strip()
    if not content:
        return False  # empty label file
    for line in content.splitlines():
        parts = line.strip().split()
        if len(parts) != 5:
            return False
        try:
            int(parts[0])
            float(parts[1]); float(parts[2]); float(parts[3]); float(parts[4])
        except ValueError:
            return False
    return True

def process_split(img_src: Path, lbl_src: Path, img_dst: Path, lbl_dst: Path, seen_hashes: set, split_name: str):
    img_dst.mkdir(parents=True, exist_ok=True)
    lbl_dst.mkdir(parents=True, exist_ok=True)

    stats = {"copied": 0, "duplicate": 0, "corrupted": 0, "missing_label": 0, "invalid_label": 0}
    missing_labels = []

    if not img_src.exists():
        print(f"  [WARN] Source {img_src} does not exist — skipping {split_name}")
        return stats, missing_labels

    image_files = sorted([f for f in img_src.iterdir() if f.suffix.lower() in IMAGE_EXTS])
    print(f"\n  [{split_name.upper()}] Scanning {len(image_files)} images...")

    for img_path in image_files:
        # 1. Validity check
        if not is_valid_image(img_path):
            print(f"    [CORRUPT] {img_path.name}")
            stats["corrupted"] += 1
            continue

        # 2. Duplicate check
        h = file_hash(img_path)
        if h in seen_hashes:
            stats["duplicate"] += 1
            continue
        seen_hashes.add(h)

        # 3. Label check
        lbl_path = lbl_src / (img_path.stem + ".txt")
        if not lbl_path.exists():
            missing_labels.append(img_path.name)
            stats["missing_label"] += 1
            # Still copy image (report only, don't delete)
            shutil.copy2(img_path, img_dst / img_path.name)
            stats["copied"] += 1
            continue

        if not is_valid_label(lbl_path):
            print(f"    [INVALID LABEL] {lbl_path.name}")
            stats["invalid_label"] += 1
            continue

        # 4. Copy valid pair
        shutil.copy2(img_path, img_dst / img_path.name)
        shutil.copy2(lbl_path, lbl_dst / lbl_path.name)
        stats["copied"] += 1

    return stats, missing_labels


def main():
    print("=" * 60)
    print("SmartToll Dataset Scanner & Merger")
    print("=" * 60)

    seen_hashes = set()
    all_missing = {}
    total_stats = {"copied": 0, "duplicate": 0, "corrupted": 0, "missing_label": 0, "invalid_label": 0}

    splits = [
        ("train", TRAIN_SRC_IMAGES, TRAIN_SRC_LABELS, DATASET_OUT / "train" / "images", DATASET_OUT / "train" / "labels"),
        ("valid", VALID_SRC_IMAGES, VALID_SRC_LABELS, DATASET_OUT / "valid" / "images", DATASET_OUT / "valid" / "labels"),
        ("test",  TEST_SRC_IMAGES,  TEST_SRC_LABELS,  DATASET_OUT / "test"  / "images", DATASET_OUT / "test"  / "labels"),
    ]

    for split_name, img_src, lbl_src, img_dst, lbl_dst in splits:
        stats, missing = process_split(img_src, lbl_src, img_dst, lbl_dst, seen_hashes, split_name)
        all_missing[split_name] = missing
        for k, v in stats.items():
            total_stats[k] += v

    # Write data.yaml
    data_yaml_path = DATASET_OUT / "data.yaml"
    data_yaml = f"""path: {DATASET_OUT.as_posix()}
train: train/images
val: valid/images
test: test/images

nc: 5
names: ['Bus', 'Car', 'Motorcycle', 'Pickup', 'Truck']
"""
    data_yaml_path.write_text(data_yaml)

    # Count final files
    train_count = len(list((DATASET_OUT / "train" / "images").glob("*"))) if (DATASET_OUT / "train" / "images").exists() else 0
    valid_count = len(list((DATASET_OUT / "valid" / "images").glob("*"))) if (DATASET_OUT / "valid" / "images").exists() else 0
    test_count  = len(list((DATASET_OUT / "test"  / "images").glob("*"))) if (DATASET_OUT / "test"  / "images").exists() else 0
    total_count = train_count + valid_count + test_count

    # Write report
    report = {
        "total_images": total_count,
        "train_images": train_count,
        "valid_images": valid_count,
        "test_images": test_count,
        "classes": ["Bus", "Car", "Motorcycle", "Pickup", "Truck"],
        "num_classes": 5,
        "duplicates_removed": total_stats["duplicate"],
        "corrupted_removed": total_stats["corrupted"],
        "invalid_labels_removed": total_stats["invalid_label"],
        "missing_labels_reported": total_stats["missing_label"],
        "missing_label_files": all_missing,
        "data_yaml": str(data_yaml_path)
    }

    report_path = DATASET_OUT / "dataset_report.json"
    report_path.write_text(json.dumps(report, indent=2))

    print("\n" + "=" * 60)
    print("DATASET SUMMARY")
    print("=" * 60)
    print(f"  Total Valid Images  : {total_count}")
    print(f"  Training Images     : {train_count}")
    print(f"  Validation Images   : {valid_count}")
    print(f"  Test Images         : {test_count}")
    print(f"  Classes (nc=5)      : Bus, Car, Motorcycle, Pickup, Truck")
    print(f"  Duplicates Removed  : {total_stats['duplicate']}")
    print(f"  Corrupted Removed   : {total_stats['corrupted']}")
    print(f"  Invalid Labels      : {total_stats['invalid_label']}")
    print(f"  Missing Labels      : {total_stats['missing_label']} (images kept, labels reported)")
    print(f"  data.yaml written   : {data_yaml_path}")
    print(f"  Full report         : {report_path}")
    print("=" * 60)

if __name__ == "__main__":
    main()
