from __future__ import annotations

from pathlib import Path

from PIL import Image


def _fallback_ahash(img: Image.Image, size: int = 8) -> int:
    gray = img.convert("L").resize((size, size))
    pixels = list(gray.getdata())
    mean = sum(pixels) / len(pixels)
    bits = 0
    for idx, px in enumerate(pixels):
        if px >= mean:
            bits |= 1 << idx
    return bits


def _hamming_distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


class Deduplicator:
    """Perceptual-hash based near-duplicate detector."""

    def __init__(self, threshold: int = 5) -> None:
        self.threshold = threshold
        self._known_hashes: list[tuple[str, object]] = []
        self._imagehash = self._load_imagehash()

    @staticmethod
    def _load_imagehash():
        try:
            import imagehash

            return imagehash
        except Exception:
            return None

    def _compute_hash(self, image_path: Path):
        with Image.open(image_path) as img:
            if self._imagehash is not None:
                return self._imagehash.phash(img)
            return _fallback_ahash(img)

    def _distance(self, h1: object, h2: object) -> int:
        if self._imagehash is not None:
            return h1 - h2
        return _hamming_distance(int(h1), int(h2))

    def is_duplicate(self, image_path: Path) -> bool:
        candidate_hash = self._compute_hash(image_path)

        for _, known_hash in self._known_hashes:
            if self._distance(candidate_hash, known_hash) <= self.threshold:
                return True

        self._known_hashes.append((str(image_path), candidate_hash))
        return False
