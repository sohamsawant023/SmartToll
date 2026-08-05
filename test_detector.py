import cv2
from vision.detector import VehicleDetector

def test_inference():
    print("Initializing detector...")
    detector = VehicleDetector()
    
    # Try to find a test image in datasets
    import os
    test_img = None
    for root, dirs, files in os.walk("dataset"):
        for f in files:
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                test_img = os.path.join(root, f)
                break
        if test_img: break
        
    if not test_img:
        for root, dirs, files in os.walk("datasets"):
            for f in files:
                if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                    test_img = os.path.join(root, f)
                    break
            if test_img: break

    if not test_img:
        print("No test image found. Using dummy array to test model.")
        frame = cv2.imread(test_img) if test_img else None # this will be none
    else:
        print(f"Testing on image: {test_img}")
        frame = cv2.imread(test_img)

    if frame is None:
        import numpy as np
        frame = np.random.randint(0, 255, (720, 1280, 3), dtype=np.uint8)

    print(f"Frame shape: {frame.shape}")
    detections = detector.detect(frame)
    print(f"\nFinal Detections ({len(detections)}):")
    for d in detections:
        print(f"- Class: {d[1]}, Conf: {d[2]:.2f}, Box: {d[0]}, Track: {d[3]}")
    print("\nTest completed.")

if __name__ == "__main__":
    test_inference()
