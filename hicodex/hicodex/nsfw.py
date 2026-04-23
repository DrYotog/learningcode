from __future__ import annotations

from pathlib import Path

from PIL import Image


class NSFWDetector:
    """NSFW detector with optional NudeNet backend.

    If NudeNet is unavailable, detector returns score 0.0 and never filters.
    """

    def __init__(self, threshold: float = 0.6) -> None:
        self.threshold = threshold
        self._backend = self._build_backend()

    @staticmethod
    def _build_backend():
        try:
            from nudenet import NudeClassifier

            return NudeClassifier()
        except Exception:
            return None

    def score(self, image_path: Path) -> float:
        if self._backend is not None:
            pred = self._backend.classify(str(image_path))
            # NudeNet 返回 {'path': {'safe': x, 'unsafe': y}}
            unsafe = list(pred.values())[0].get("unsafe", 0.0)
            return float(unsafe)

        # Fallback: no backend -> skip filtering
        return 0.0

    def is_nsfw(self, image_path: Path) -> bool:
        return self.score(image_path) >= self.threshold

    def enabled(self) -> bool:
        return self._backend is not None
