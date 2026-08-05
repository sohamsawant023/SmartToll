"""
SmartToll YOLO Fine-Tuner
Fine-tunes yolo11n.pt on the merged dataset.
Only replaces vision/yolo11n.pt if the new model achieves higher mAP50.
"""
import os
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent
MERGED_DATA_YAML = ROOT / "datasets" / "merged_dataset" / "data.yaml"
EXISTING_MODEL   = ROOT / "vision" / "yolo11n.pt"
FALLBACK_MODEL   = ROOT / "models" / "yolov8n.pt"
TRAIN_RUN_DIR    = ROOT / "vision" / "runs" / "train"
MODELS_DIR       = ROOT / "models"
REPORT_PATH      = ROOT / "datasets" / "merged_dataset" / "training_report.json"

def get_existing_map50():
    """Read mAP50 from previous val run if available."""
    val_results = ROOT / "vision" / "runs" / "detect" / "val"
    # Try to read from previously-saved report
    prev_report = ROOT / "datasets" / "merged_dataset" / "dataset_report.json"
    if prev_report.exists():
        data = json.loads(prev_report.read_text())
        if "old_map50" in data:
            return data["old_map50"]
    return 0.0  # If no baseline, any improvement counts

def main():
    from ultralytics import YOLO
    import torch

    print("=" * 60)
    print("SmartToll YOLO Fine-Tuner")
    print("=" * 60)

    if not MERGED_DATA_YAML.exists():
        print("[ERROR] Merged dataset not found. Run dataset_merger.py first.")
        return

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"  Device      : {device.upper()}")
    print(f"  Data YAML   : {MERGED_DATA_YAML}")
    print(f"  Base Model  : {EXISTING_MODEL}")

    # Select base model
    if EXISTING_MODEL.exists():
        model_path = str(EXISTING_MODEL)
    elif FALLBACK_MODEL.exists():
        model_path = str(FALLBACK_MODEL)
        print(f"  [WARN] Using fallback: {FALLBACK_MODEL}")
    else:
        model_path = "yolo11n.pt"  # Download from Ultralytics
        print(f"  [INFO] Downloading yolo11n.pt from Ultralytics...")

    model = YOLO(model_path)

    # Baseline evaluation first
    print("\n[1/3] Running baseline evaluation on merged dataset...")
    try:
        baseline = model.val(
            data=str(MERGED_DATA_YAML),
            imgsz=640,
            device=device,
            verbose=False,
            project=str(TRAIN_RUN_DIR),
            name="baseline_val",
            exist_ok=True
        )
        old_map50 = float(baseline.box.map50)
    except Exception as e:
        print(f"  [WARN] Baseline eval failed: {e}. Treating baseline as 0.0")
        old_map50 = 0.0

    print(f"  Baseline mAP50 : {old_map50:.4f}")

    # Fine-tune
    print("\n[2/3] Fine-tuning model...")
    results = model.train(
        data=str(MERGED_DATA_YAML),
        epochs=10,
        imgsz=640,
        batch=8,
        device=device,
        project=str(TRAIN_RUN_DIR),
        name="smarttoll_finetune",
        exist_ok=True,
        pretrained=True,
        patience=5,        # Early stopping if no improvement for 5 epochs
        save=True,
        verbose=True,
        half=(device == "cuda"),  # FP16 only on GPU
        workers=2,
    )

    # Load best model and evaluate
    best_pt = TRAIN_RUN_DIR / "smarttoll_finetune" / "weights" / "best.pt"
    last_pt = TRAIN_RUN_DIR / "smarttoll_finetune" / "weights" / "last.pt"

    if not best_pt.exists():
        print("[ERROR] Training produced no best.pt!")
        return

    print("\n[3/3] Evaluating new model...")
    new_model = YOLO(str(best_pt))
    new_eval = new_model.val(
        data=str(MERGED_DATA_YAML),
        imgsz=640,
        device=device,
        verbose=False,
        project=str(TRAIN_RUN_DIR),
        name="new_model_val",
        exist_ok=True
    )
    new_map50 = float(new_eval.box.map50)
    new_map50_95 = float(new_eval.box.map)

    print("\n" + "=" * 60)
    print("TRAINING RESULTS")
    print("=" * 60)
    print(f"  Old mAP50       : {old_map50:.4f}")
    print(f"  New mAP50       : {new_map50:.4f}")
    print(f"  New mAP50-95    : {new_map50_95:.4f}")

    MODELS_DIR.mkdir(exist_ok=True)

    # Always save to models/
    shutil.copy2(str(best_pt), str(MODELS_DIR / "best.pt"))
    shutil.copy2(str(last_pt), str(MODELS_DIR / "last.pt"))
    print(f"  Saved to        : {MODELS_DIR}/best.pt + last.pt")

    # Conditionally replace the live model
    model_replaced = False
    if new_map50 > old_map50:
        shutil.copy2(str(best_pt), str(EXISTING_MODEL))
        print(f"  ✅ IMPROVED — Replaced vision/yolo11n.pt (mAP50: {old_map50:.4f} → {new_map50:.4f})")
        model_replaced = True
    else:
        print(f"  ⚠️  NO IMPROVEMENT — vision/yolo11n.pt kept (new: {new_map50:.4f} <= old: {old_map50:.4f})")

    # Save training report
    training_report = {
        "old_map50": old_map50,
        "new_map50": new_map50,
        "new_map50_95": new_map50_95,
        "model_replaced": model_replaced,
        "best_model_path": str(MODELS_DIR / "best.pt"),
        "last_model_path": str(MODELS_DIR / "last.pt"),
        "epochs_trained": 10,
        "dataset": str(MERGED_DATA_YAML)
    }
    REPORT_PATH.write_text(json.dumps(training_report, indent=2))
    print(f"  Report saved    : {REPORT_PATH}")
    print("=" * 60)

if __name__ == "__main__":
    main()
