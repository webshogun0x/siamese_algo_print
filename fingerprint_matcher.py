"""
Fingerprint Matcher Module
Handles comparison of fingerprints using SSIM and MSE.
"""

import cv2
import os
import time
import numpy as np
from pathlib import Path
from skimage.metrics import structural_similarity as ssim
from sklearn.metrics import mean_squared_error
from config import MATCHING_CONFIG, FINGERPRINT_DIR, IMAGE_CONFIG

class FingerprintMatcher:
    def __init__(self, threshold=None):
        self.threshold = threshold or MATCHING_CONFIG['similarity_threshold']
        self.fingerprint_dir = FINGERPRINT_DIR

    def load_image(self, image_input, size=None):
        """
        Load image from path or numpy array
        """
        if size is None:
            size = IMAGE_CONFIG['processing_size']

        if isinstance(image_input, (str, Path)):
            image = cv2.imread(str(image_input), cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise FileNotFoundError(f"Cannot read image file: {image_input}")
        else:
            # Assume it's a numpy array
            image = image_input
            if len(image.shape) == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        return cv2.resize(image, size)

    def compare_images(self, image1, image2):
        """
        Compare two fingerprint images
        Returns: similarity_score (0-100), mse_value
        """
        # Ensure images are same size
        if image1.shape != image2.shape:
            image2 = cv2.resize(image2, (image1.shape[1], image1.shape[0]))
            
        ssim_index, _ = ssim(image1, image2, full=True)
        mse_value = mean_squared_error(image1.flatten(), image2.flatten())
        
        similarity_score = ssim_index * 100
        return similarity_score, mse_value

    def verify_fingerprint(self, query_image):
        """
        Search for a match in the fingerprint directory
        Returns: (match_found: bool, user_info: dict, score: float, mse: float)
        """
        try:
            processed_query = self.load_image(query_image)
        except Exception as e:
            print(f"❌ Error loading query image: {e}")
            return False, None, 0.0, 0.0

        best_match = None
        best_score = -1
        best_mse = 0.0
        match_info = None

        if not os.path.exists(self.fingerprint_dir):
            os.makedirs(self.fingerprint_dir, exist_ok=True)
            return False, None, 0.0, 0.0

        for filename in os.listdir(self.fingerprint_dir):
            if filename.lower().endswith(tuple(IMAGE_CONFIG['capture_formats'])):
                try:
                    gt_image_path = self.fingerprint_dir / filename
                    gt_image = self.load_image(gt_image_path)
                    
                    score, mse = self.compare_images(processed_query, gt_image)

                    if score > best_score:
                        best_score = score
                        best_match = filename
                        best_mse = mse
                except Exception as e:
                    print(f"⚠️ Error comparing with {filename}: {e}")
                    continue

        if best_score >= self.threshold:
            # Parse user info from filename: {firstname}_{lastname}_{id}_{finger}.jpg
            parts = best_match.split('_')
            if len(parts) >= 4:
                match_info = {
                    'firstname': parts[0],
                    'lastname': parts[1],
                    'id': parts[2],
                    'finger': parts[3].split('.')[0],
                    'filename': best_match
                }
            else:
                match_info = {'filename': best_match}
            
            return True, match_info, best_score, best_mse
        
        return False, None, best_score, best_mse

    def get_similarity_label(self, similarity):
        if similarity < 25:
            return "Poor"
        elif 25 <= similarity <= 50:
            return "Low"
        elif 50 < similarity <= 75:
            return "Moderate"
        else:
            return "High"
