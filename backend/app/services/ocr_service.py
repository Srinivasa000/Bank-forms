import re
from functools import lru_cache
from pathlib import Path

import cv2
import easyocr
import pdfplumber

from app.core.config import Settings
from app.services.cv_service import CvService


class OcrService:
    def __init__(self, settings: Settings) -> None:
        self.languages = settings.easyocr_languages or ("en",)
        self.gpu = settings.ocr_gpu

    async def extract_text(self, file_path: Path, content_type: str) -> tuple[str, list[list[float]]]:
        """
        Extracts text from a document (PDF or image) and detects physical input bounding boxes.
        Returns a tuple of (ocr_text_string, list_of_normalized_bboxes).
        """
        if content_type == "application/pdf" or file_path.suffix.lower() == ".pdf":
            return self._extract_pdf_layout_and_text(file_path)
        
        # Scanned image format
        text = self._extract_image_text(file_path)
        bboxes = CvService().detect_boxes_and_lines(file_path)
        return text, bboxes

    def _extract_pdf_layout_and_text(self, file_path: Path) -> tuple[str, list[list[float]]]:
        pages_text: list[str] = []
        bboxes: list[list[float]] = []
        
        with pdfplumber.open(str(file_path)) as pdf:
            for index, page in enumerate(pdf.pages, start=1):
                width, height = page.width, page.height
                text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
                tables = page.extract_tables() or []
                table_text = "\n".join(" | ".join(str(cell or "") for cell in row) for table in tables for row in table)
                pages_text.append(f"--- Page {index} ---\n{text}\n{table_text}".strip())
                
                # Extract vector rectangles (highly accurate for fillable boxes in digital PDF forms)
                rects = page.rects
                for r in rects:
                    x0 = float(r.get("x0", 0.0))
                    y0 = float(r.get("top", 0.0))
                    x1 = float(r.get("x1", 0.0))
                    y1 = float(r.get("bottom", 0.0))
                    if x1 > x0 and y1 > y0:
                        bboxes.append([
                            x0 / width,
                            y0 / height,
                            x1 / width,
                            y1 / height
                        ])
                
                # Extract vector lines (highly accurate for fillable underlines in digital PDFs)
                lines = page.lines
                for l in lines:
                    x0 = float(l.get("x0", 0.0))
                    y0 = float(l.get("top", 0.0))
                    x1 = float(l.get("x1", 0.0))
                    y1 = float(l.get("bottom", 0.0))
                    # Check if line is horizontal and has valid width
                    if abs(y1 - y0) < 3.0 and x1 > x0:
                        # Estimate active fillable region 25px above underline
                        bboxes.append([
                            x0 / width,
                            max(0.0, y0 - 22.0) / height,
                            x1 / width,
                            (y1 + 2.0) / height
                        ])
                        
        cleaned_text = self._clean_text("\n\n".join(pages_text))
        
        # De-duplicate bounding boxes
        unique_bboxes = []
        for box in bboxes:
            if box not in unique_bboxes:
                unique_bboxes.append(box)
                
        # Sort bounding boxes top-to-bottom
        unique_bboxes.sort(key=lambda b: (b[1], b[0]))
        return cleaned_text, unique_bboxes

    def _extract_image_text(self, file_path: Path) -> str:
        image = cv2.imread(str(file_path))
        if image is None:
            return self._clean_text(self._read_easyocr(str(file_path)))

        # Preprocessing to clean up scanned bank forms/receipts for neural OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        denoised = cv2.fastNlMeansDenoising(gray, None, 30, 7, 21)
        threshold = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 2)
        
        processed_text = self._read_easyocr(threshold)
        original_text = self._read_easyocr(image)
        
        best_text = processed_text if len(processed_text) >= len(original_text) else original_text
        return self._clean_text(best_text)

    def _read_easyocr(self, image: str | object) -> str:
        reader = self._reader(",".join(self.languages), self.gpu)
        results = reader.readtext(image, detail=0, paragraph=True)
        return "\n".join(str(item) for item in results if str(item).strip())

    @staticmethod
    @lru_cache(maxsize=4)
    def _reader(languages_key: str, gpu: bool) -> easyocr.Reader:
        languages = [language for language in languages_key.split(",") if language]
        try:
            return easyocr.Reader(languages, gpu=gpu, verbose=False)
        except ValueError:
            return easyocr.Reader(["en"], gpu=gpu, verbose=False)

    def _clean_text(self, text: str) -> str:
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
