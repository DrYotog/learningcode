from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path

from .config import CleanerConfig
from .dedup import Deduplicator
from .nsfw import NSFWDetector
from .watermark import WatermarkDetector


def _iter_images(root: Path, extensions: tuple[str, ...]):
    exts = {e.lower() for e in extensions}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in exts:
            yield p


def clean_dataset(config: CleanerConfig) -> dict:
    input_dir = Path(config.input_dir)
    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    dedup = Deduplicator(config.hash_threshold)
    wm = WatermarkDetector(config.watermark_score_threshold)
    nsfw = NSFWDetector(config.nsfw_threshold)

    report: dict[str, list] = {
        "config": asdict(config),
        "kept": [],
        "removed": [],
        "stats": {
            "total": 0,
            "kept": 0,
            "duplicate": 0,
            "watermark": 0,
            "nsfw": 0,
            "error": 0,
            "nsfw_model_enabled": nsfw.enabled(),
        },
    }

    for img_path in _iter_images(input_dir, config.extensions):
        report["stats"]["total"] += 1
        rel = str(img_path.relative_to(input_dir))
        try:
            if dedup.is_duplicate(img_path):
                report["removed"].append({"path": rel, "reason": "duplicate"})
                report["stats"]["duplicate"] += 1
                continue

            if wm.has_watermark(img_path):
                report["removed"].append({"path": rel, "reason": "watermark"})
                report["stats"]["watermark"] += 1
                continue

            if nsfw.is_nsfw(img_path):
                report["removed"].append({"path": rel, "reason": "nsfw"})
                report["stats"]["nsfw"] += 1
                continue

            dst = output_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(img_path, dst)
            report["kept"].append(rel)
            report["stats"]["kept"] += 1
        except Exception as exc:
            report["removed"].append({"path": rel, "reason": "error", "detail": str(exc)})
            report["stats"]["error"] += 1

    report_path = Path(config.report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
