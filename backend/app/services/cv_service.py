import logging
from pathlib import Path
import cv2
import numpy as np

from app.models.schemas import FormField

logger = logging.getLogger(__name__)

class CvService:
    def detect_boxes_and_lines(self, image_path: Path) -> list[list[float]]:
        """
        Use OpenCV contour and morphological line analysis to extract layout bounding boxes
        representing empty write-in fields, checkboxes, and fillable underlines in scanned forms.
        Returns a list of [xmin, ymin, xmax, ymax] normalized coordinates (0.0 to 1.0).
        """
        try:
            image = cv2.imread(str(image_path))
            if image is None:
                logger.warning(f"CV: Failed to read image at {image_path}")
                return []
            
            h, w, _ = image.shape
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Use adaptive thresholding to handle lighting variations in photo scans
            thresh = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 2
            )
            
            bboxes = []
            
            # Step A: Detect rectangular form boxes (empty input fields, checkboxes)
            contours, hierarchy = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                x, y, box_w, box_h = cv2.boundingRect(cnt)
                # Filter for typical input rectangular fields or checkboxes
                # Rectangles: height between 15px and 80px, width between 30px and 800px
                # Checkboxes: aspect ratio close to 1, small size
                aspect_ratio = float(box_w) / box_h
                if 15 < box_h < 85 and 30 < box_w < 850:
                    bboxes.append([
                        float(x) / w,
                        float(y) / h,
                        float(x + box_w) / w,
                        float(y + box_h) / h
                    ])
            
            # Step B: If no or few boxes are found, look for horizontal fill-in lines
            if len(bboxes) < 3:
                horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
                detect_horizontal = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
                cnts, _ = cv2.findContours(detect_horizontal, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                for cnt in cnts:
                    x, y, box_w, box_h = cv2.boundingRect(cnt)
                    # A horizontal write-in underline is wide and flat
                    if box_w > 60 and box_h < 12:
                        # Estimate input region coordinates just above the detected underline
                        ymin = max(0, y - 30)
                        ymax = min(h, y + 2)
                        bboxes.append([
                            float(x) / w,
                            float(ymin) / h,
                            float(x + box_w) / w,
                            float(ymax) / h
                        ])
            
            # Remove duplicate or highly overlapping bounding boxes
            unique_bboxes = self._non_max_suppression(bboxes, overlap_thresh=0.4)
            
            # Sort bounding boxes top-to-bottom, then left-to-right
            unique_bboxes.sort(key=lambda box: (box[1], box[0]))
            logger.info(f"CV: Detected {len(unique_bboxes)} physical fillable boundaries in {image_path.name}")
            return unique_bboxes
            
        except Exception as exc:
            logger.error(f"CV: Error during OpenCV layout analysis: {exc}", exc_info=True)
            return []

    def map_fields_to_coordinates(self, fields: list[FormField], bboxes: list[list[float]]) -> list[FormField]:
        """
        Zips semantic fields identified by LLM with physical write-in boxes found by CV/OCR.
        Assumes top-to-bottom reading/filling order, which holds true for financial and medical documents.
        """
        if not fields:
            return []
        
        # Make a copy of the fields to modify
        mapped_fields = [field.model_copy() for field in fields]
        
        # If no bounding boxes are detected, generate synthetic sequential coordinates on the page
        if not bboxes:
            logger.info("CV: No physical coordinates found. Generating visual sequence.")
            for index, field in enumerate(mapped_fields):
                # Stack fields vertically on the page
                ymin = 0.08 + (index * 0.08)
                ymax = ymin + 0.05
                field.bbox = [0.25, ymin, 0.85, ymax]
            return mapped_fields

        # We map fields to detected boxes top-to-bottom.
        # If there are more boxes than fields, we zip them and ignore extra boxes.
        # If there are more fields than boxes, we zip what we have, and generate relative boxes for the rest.
        mapped_count = min(len(mapped_fields), len(bboxes))
        
        for i in range(mapped_count):
            mapped_fields[i].bbox = bboxes[i]
            
        # For remaining unmapped fields, stack them relative to the last mapped box or at the bottom
        if len(mapped_fields) > mapped_count:
            last_y = bboxes[-1][3] if bboxes else 0.8
            for index, field in enumerate(mapped_fields[mapped_count:]):
                ymin = min(0.95, last_y + 0.02 + (index * 0.06))
                ymax = min(0.98, ymin + 0.04)
                field.bbox = [0.25, ymin, 0.85, ymax]
                
        return mapped_fields

    def _non_max_suppression(self, boxes: list[list[float]], overlap_thresh: float) -> list[list[float]]:
        if not boxes:
            return []
            
        # Convert list of floats to numpy array
        np_boxes = np.array(boxes)
        pick = []
        
        x1 = np_boxes[:, 0]
        y1 = np_boxes[:, 1]
        x2 = np_boxes[:, 2]
        y2 = np_boxes[:, 3]
        
        # Compute area
        area = (x2 - x1) * (y2 - y1)
        # Sort by y2 (bottom coordinate)
        idxs = np.argsort(y2)
        
        while len(idxs) > 0:
            last = len(idxs) - 1
            i = idxs[last]
            pick.append(i)
            
            # Find the largest coordinate overlap
            xx1 = np.maximum(x1[i], x1[idxs[:last]])
            yy1 = np.maximum(y1[i], y1[idxs[:last]])
            xx2 = np.minimum(x2[i], x2[idxs[:last]])
            yy2 = np.minimum(y2[i], y2[idxs[:last]])
            
            # Compute width and height of overlap
            w = np.maximum(0.0, xx2 - xx1)
            h = np.maximum(0.0, yy2 - yy1)
            
            # Compute intersection area and overlap ratio
            overlap = (w * h) / area[idxs[:last]]
            
            # Delete overlapped indices that exceed the threshold
            idxs = np.delete(idxs, np.concatenate(([last], np.where(overlap > overlap_thresh)[0])))
            
        return np_boxes[pick].tolist()
