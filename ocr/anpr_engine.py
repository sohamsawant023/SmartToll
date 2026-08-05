import cv2
import numpy as np
import re
import os
import easyocr
from typing import Optional, Tuple
from utils.logger import setup_logger

logger = setup_logger("anpr_engine")

class ANPREngine:
    def __init__(self):
        logger.info("Initializing ANPR Engine (using EasyOCR as fallback due to Python 3.14 compatibility)")
        try:
            self.reader = easyocr.Reader(['en'], gpu=True)
        except Exception as e:
            logger.error(f"Failed to load EasyOCR: {e}")
            self.reader = None

        self.state_codes = [
            "AP", "AR", "AS", "BR", "CG", "CH", "DD", "DL", "DN", "GA", 
            "GJ", "HR", "HP", "JH", "JK", "KA", "KL", "LA", "LD", "MH", 
            "ML", "MN", "MP", "MZ", "NL", "OD", "PB", "PY", "RJ", "SK", 
            "TN", "TR", "TS", "UK", "UP", "WB"
        ]

        # Common OCR mistake mappings
        self.char_map = {
            'O': '0',
            'Q': '0',
            'D': '0',
            'I': '1',
            'L': '1',
            'Z': '2',
            'A': '4',
            'S': '5',
            'G': '6',
            'B': '8',
        }
        
        self.num_map = {
            '0': 'O',
            '1': 'I',
            '2': 'Z',
            '4': 'A',
            '5': 'S',
            '6': 'G',
            '8': 'B'
        }

    def _preprocess_plate(self, roi: np.ndarray) -> np.ndarray:
        """Preprocess the cropped license plate image for better OCR accuracy."""
        if roi is None or roi.size == 0:
            return roi
            
        # Convert to grayscale
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        
        # Apply CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
        enhanced = clahe.apply(gray)
        
        # Binarization
        _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return binary

    def _correct_characters(self, text: str, index: int, expected_type: str) -> str:
        """Correct common OCR mistakes based on expected character type (alpha or numeric)."""
        if index >= len(text):
            return ""
            
        char = text[index].upper()
        if expected_type == 'alpha':
            if char.isdigit():
                return self.num_map.get(char, char)
            return char
        elif expected_type == 'numeric':
            if char.isalpha():
                return self.char_map.get(char, char)
            return char
        return char

    def _validate_and_correct(self, text: str) -> Optional[str]:
        """
        Validates and corrects Indian Number Plate format.
        Format: SS DD LL DDDD (e.g., MH 12 AB 1234)
        """
        # Remove all spaces and non-alphanumeric chars
        clean_text = re.sub(r'[^A-Z0-9]', '', text.upper())
        
        if len(clean_text) < 8 or len(clean_text) > 10:
            return None

        # Basic Format: XX 99 XX 9999 (10 chars)
        if len(clean_text) == 10:
            corrected = ""
            # State code (2 alpha)
            corrected += self._correct_characters(clean_text, 0, 'alpha')
            corrected += self._correct_characters(clean_text, 1, 'alpha')
            # RTO code (2 numeric)
            corrected += self._correct_characters(clean_text, 2, 'numeric')
            corrected += self._correct_characters(clean_text, 3, 'numeric')
            # Letters (2 alpha)
            corrected += self._correct_characters(clean_text, 4, 'alpha')
            corrected += self._correct_characters(clean_text, 5, 'alpha')
            # Numbers (4 numeric)
            corrected += self._correct_characters(clean_text, 6, 'numeric')
            corrected += self._correct_characters(clean_text, 7, 'numeric')
            corrected += self._correct_characters(clean_text, 8, 'numeric')
            corrected += self._correct_characters(clean_text, 9, 'numeric')
            
            if corrected[:2] in self.state_codes:
                return corrected
                
        # Alternative formats (e.g. 9 chars: MH 12 A 1234)
        if len(clean_text) == 9:
            corrected = ""
            corrected += self._correct_characters(clean_text, 0, 'alpha')
            corrected += self._correct_characters(clean_text, 1, 'alpha')
            corrected += self._correct_characters(clean_text, 2, 'numeric')
            corrected += self._correct_characters(clean_text, 3, 'numeric')
            corrected += self._correct_characters(clean_text, 4, 'alpha')
            corrected += self._correct_characters(clean_text, 5, 'numeric')
            corrected += self._correct_characters(clean_text, 6, 'numeric')
            corrected += self._correct_characters(clean_text, 7, 'numeric')
            corrected += self._correct_characters(clean_text, 8, 'numeric')
            
            if corrected[:2] in self.state_codes:
                return corrected

        return clean_text if clean_text[:2] in self.state_codes else None

    def read_plate(self, frame: np.ndarray, bbox: Tuple[int, int, int, int]) -> Tuple[Optional[str], float]:
        """
        Crop vehicle, find plate (using lower third heuristic or object detector if available), and read it.
        """
        if self.reader is None:
            return None, 0.0

        x1, y1, x2, y2 = bbox
        
        # Heuristic: plates are usually in the lower half/third of the vehicle
        crop_y1 = int(y1 + (y2 - y1) * 0.4)
        vehicle_roi = frame[crop_y1:y2, x1:x2]
        
        if vehicle_roi.size == 0:
            return None, 0.0

        preprocessed = self._preprocess_plate(vehicle_roi)
        
        try:
            results = self.reader.readtext(preprocessed, detail=1)
            
            best_plate = None
            best_conf = 0.0
            
            for (bbox, text, prob) in results:
                # Basic length filter before deep validation
                if len(text) >= 6:
                    validated = self._validate_and_correct(text)
                    if validated and prob > best_conf:
                        best_plate = validated
                        best_conf = prob
            
            return best_plate, best_conf
        except Exception as e:
            logger.error(f"OCR Error: {e}")
            return None, 0.0

anpr_engine = ANPREngine()
