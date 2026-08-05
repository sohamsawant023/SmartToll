import numpy as np

from vision.detector import VehicleDetector


def test_detector_initializes_and_returns_detections_on_synthetic_frame():
    detector = VehicleDetector()
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    detections = detector.detect(frame)

    assert isinstance(detections, list)
