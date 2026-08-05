import time
import torch
from ultralytics import YOLO

def run_benchmark():
    print("="*60)
    print("SMARTTOLL AI - VISION ENGINE BENCHMARKING TOOL")
    print("="*60)
    
    # 1. Initialize the YOLO11 model (same as production detector)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    half = device == 'cuda'
    
    print(f"\n[1] Initializing YOLO11n on device: {device.upper()} (FP16: {half})")
    model = YOLO("yolo11n.pt")
    
    if half:
        model.to(device).half()
    else:
        model.to(device)
        
    print("\n[2] Downloading/Loading Validation Dataset (coco8.yaml)...")
    print("    * Note: This validates standard COCO classes prior to SmartToll heuristics.")
    
    # 2. Run the Ultralytics validation suite
    # This automatically computes Precision, Recall, mAP, and speeds
    print("\n[3] Running Evaluation...\n")
    start_time = time.time()
    
    # We pass the same inference parameters used in detector.py for a true benchmark
    metrics = model.val(
        data="coco8.yaml",
        imgsz=640,
        conf=0.20,
        iou=0.45,
        half=half,
        device=device,
        verbose=False,
        split='val'
    )
    
    total_time = time.time() - start_time
    
    # 3. Extract Metrics
    # metrics returns an ultralytics.engine.results.Metrics object
    mAP50 = metrics.box.map50
    mAP50_95 = metrics.box.map
    precision = metrics.box.mp # mean precision
    recall = metrics.box.mr # mean recall
    
    # Speeds are stored in metrics.speed (dict: {'preprocess': ms, 'inference': ms, 'postprocess': ms})
    speed_ms = metrics.speed['inference']
    fps = 1000.0 / speed_ms if speed_ms > 0 else 0
    
    print("\n" + "="*60)
    print(" BENCHMARK RESULTS")
    print("="*60)
    print(f"Dataset             : coco8 val")
    print(f"Model Engine        : YOLO11n")
    print(f"Hardware            : {device.upper()}")
    print(f"Mixed Precision     : {'Enabled (FP16)' if half else 'Disabled (FP32)'}")
    print(f"Image Size          : 640x640")
    print(f"Total Eval Time     : {total_time:.2f} seconds")
    print("-" * 60)
    print(f"Mean Precision (P)  : {precision:.4f}  ({precision*100:.2f}%)")
    print(f"Mean Recall (R)     : {recall:.4f}  ({recall*100:.2f}%)")
    print(f"mAP@0.50            : {mAP50:.4f}  ({mAP50*100:.2f}%)")
    print(f"mAP@0.50:0.95       : {mAP50_95:.4f}  ({mAP50_95*100:.2f}%)")
    print("-" * 60)
    print(f"Inference Latency   : {speed_ms:.2f} ms per image")
    print(f"Average FPS         : {fps:.1f} FPS")
    print("="*60)
    
    print("\nNote: Heuristic-based classes (Auto Rickshaw, Tractor, Traffic Police) are processed via")
    print("Spatio-Temporal constraints post-inference and are not reflected in base mAP scores.")

if __name__ == "__main__":
    run_benchmark()
