import os
from ultralytics import YOLO
from utils.logger import setup_logger

logger = setup_logger("yolo_training")

def train_custom_yolo():
    logger.info("Initializing Custom YOLO Training Pipeline...")
    
    # 1. Locate the dataset automatically
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_yaml = os.path.join(base_dir, "datasets", "merged_dataset", "data.yaml")
    
    if not os.path.exists(dataset_yaml):
        logger.error(f"Dataset data.yaml not found at {dataset_yaml}")
        return False
        
    logger.info(f"Dataset found at {dataset_yaml}")
    
    try:
        # 2. Load a base model
        model = YOLO('yolov8n.pt') 
        
        # 3. Train the model
        # YOLO natively generates Precision, Recall, mAP50, mAP50-95, and Confusion Matrix during validation
        logger.info("Starting training process (80/10/10 split assumed in dataset definition)...")
        results = model.train(
            data=dataset_yaml,
            epochs=50,          # Can be adjusted based on needs
            imgsz=640,
            batch=16,
            name="smarttoll_custom",
            project=os.path.join(base_dir, "models"),
            exist_ok=True       # Overwrite previous runs with same name
        )
        
        logger.info("Training complete.")
        
        # 4. Save and locate best.pt
        best_model_path = os.path.join(base_dir, "models", "smarttoll_custom", "weights", "best.pt")
        if os.path.exists(best_model_path):
            logger.info(f"Successfully generated custom model: {best_model_path}")
            
            # Optionally copy it to root models dir for easy access
            import shutil
            root_model = os.path.join(base_dir, "models", "best.pt")
            shutil.copy2(best_model_path, root_model)
            logger.info(f"Model ready for inference at {root_model}")
            return True
        else:
            logger.error("best.pt was not generated.")
            return False
            
    except Exception as e:
        logger.error(f"Training failed: {e}")
        return False

if __name__ == "__main__":
    train_custom_yolo()
