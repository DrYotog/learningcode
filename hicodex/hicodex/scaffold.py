from __future__ import annotations

import subprocess
from pathlib import Path

README_TEMPLATE = """# {name}\n\n基于 hicodex 的图像清洗项目。\n\n## 快速开始\n\n```bash\npip install hicodex\nhicodex clean ./images --output ./cleaned --report ./report.json\n```\n"""


def init_repo(path: str, init_git: bool = True) -> Path:
    repo_path = Path(path).resolve()
    repo_path.mkdir(parents=True, exist_ok=True)

    (repo_path / "images").mkdir(exist_ok=True)
    (repo_path / "cleaned").mkdir(exist_ok=True)

    readme = repo_path / "README.md"
    if not readme.exists():
        readme.write_text(
            README_TEMPLATE.format(name=repo_path.name),
            encoding="utf-8",
        )

    gitignore = repo_path / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("__pycache__/\n*.pyc\nreport.json\n", encoding="utf-8")

    if init_git and not (repo_path / ".git").exists():
        subprocess.run(["git", "init", str(repo_path)], check=False)

    return repo_path
