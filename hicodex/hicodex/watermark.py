from __future__ import annotations

import re
from pathlib import Path

from PIL import Image

WATERMARK_KEYWORDS = {
    "shutterstock",
    "getty",
    "istock",
    "adobe stock",
    "123rf",
    "alamy",
    "depositphotos",
    "dreamstime",
    "preview",
    "sample",
}


class WatermarkDetector:
    """Detects likely watermarked images.

    Strategy:
    1. OCR text extraction from corners and center.
    2. Keyword matching for common stock-watermark words.
    3. Text-length heuristic (excessive overlay text likely watermark/banner).
    """

    def __init__(self, score_threshold: float = 0.35) -> None:
        self.score_threshold = score_threshold
        self._ocr = self._build_ocr()

    @staticmethod
    def _build_ocr():
        try:
            import pytesseract

            return pytesseract
        except Exception:
            return None

    def score(self, image_path: Path) -> float:
        if self._ocr is None:
            return 0.0

        with Image.open(image_path) as im:
            width, height = im.size
            crops = [
                im.crop((0, 0, width // 2, height // 5)),
                im.crop((width // 2, 0, width, height // 5)),
                im.crop((0, height * 4 // 5, width // 2, height)),
                im.crop((width // 2, height * 4 // 5, width, height)),
                im.crop((width // 4, height // 3, width * 3 // 4, height * 2 // 3)),
            ]

        texts: list[str] = []
        for c in crops:
            text = self._ocr.image_to_string(c)
            if text:
                texts.append(text.lower())

        merged = " ".join(texts)
        if not merged.strip():
            return 0.0

        keyword_hits = sum(1 for kw in WATERMARK_KEYWORDS if kw in merged)
        alnum_tokens = re.findall(r"[a-z0-9]{3,}", merged)

        keyword_score = min(1.0, keyword_hits * 0.35)
        density_score = min(1.0, len(alnum_tokens) / 35.0)
        return min(1.0, keyword_score + density_score * 0.5)

    def has_watermark(self, image_path: Path) -> bool:
        return self.score(image_path) >= self.score_threshold
