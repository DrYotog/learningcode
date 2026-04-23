from hicodex.config import CleanerConfig


def test_default_extensions():
    cfg = CleanerConfig(input_dir="in", output_dir="out")
    assert ".jpg" in cfg.extensions
