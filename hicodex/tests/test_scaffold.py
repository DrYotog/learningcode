from pathlib import Path

from hicodex.scaffold import init_repo


def test_init_repo_creates_structure(tmp_path: Path):
    repo = init_repo(str(tmp_path / "hicodex"), init_git=False)
    assert (repo / "README.md").exists()
    assert (repo / ".gitignore").exists()
    assert (repo / "images").is_dir()
    assert (repo / "cleaned").is_dir()
