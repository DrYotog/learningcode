from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class CleanerConfig:
    input_dir: str
    output_dir: str
    report_path: str = "report.json"
    hash_threshold: int = 5
    watermark_score_threshold: float = 0.35
    nsfw_threshold: float = 0.6
    extensions: tuple[str, ...] = field(
        default_factory=lambda: (".jpg", ".jpeg", ".png", ".webp", ".bmp")
    )
