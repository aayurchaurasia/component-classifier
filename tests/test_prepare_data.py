from pathlib import Path

import pytest
from PIL import Image

from prepare_data import SPLITS, prepare_data


def snapshot(folder: Path) -> dict[str, bytes]:
    """Map each file's relative path to its contents."""
    return {
        p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()
    }


def make_images(folder: Path, count: int, blue: int) -> None:
    """Create small images that all differ in colour."""
    folder.mkdir(parents=True)
    for i in range(count):
        Image.new("RGB", (8, 8), (i, 0, blue)).save(folder / f"{i:03}.png")


def test_prepare_data(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    raw, out = tmp_path / "raw", tmp_path / "split"
    make_images(raw / "LED", 20, blue=0)
    make_images(raw / "chip", 40, blue=255)
    good = (raw / "LED" / "000.png").read_bytes()
    (raw / "LED" / "copy.png").write_bytes(good)
    (raw / "chip" / "mislabelled.png").write_bytes(good)
    (raw / "LED" / "text.png").write_text("not an image")
    (raw / "LED" / "truncated.png").write_bytes(good[: len(good) // 2])
    (out / "train" / "old").mkdir(parents=True)
    (out / "train" / "old" / "stale.png").write_bytes(good)
    raw_before = snapshot(raw)

    prepare_data(raw, out)

    counts = {
        (s, c): len(list((out / s / c).iterdir())) for s in SPLITS for c in ("LED", "chip")
    }
    assert counts == {
        ("train", "LED"): 14, ("val", "LED"): 3, ("test", "LED"): 3,
        ("train", "chip"): 28, ("val", "chip"): 6, ("test", "chip"): 6,
    }  # fmt: skip
    first = snapshot(out)
    assert len(first) == 60  # also proves the stale file is gone
    assert len(set(first.values())) == 60  # no image appears twice
    assert snapshot(raw) == raw_before

    printed = capsys.readouterr().out
    assert "Skipped 2 unreadable, 2 duplicate" in printed
    assert "WARNING: chip/mislabelled.png" in printed

    prepare_data(raw, out)
    assert snapshot(out) == first  # same seed, same split


def test_overlapping_folders_are_rejected(tmp_path: Path) -> None:
    make_images(tmp_path / "raw" / "LED", 1, blue=0)
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="overlap"):
        prepare_data(tmp_path / "raw", tmp_path)
    assert snapshot(tmp_path) == before


def test_empty_input_keeps_old_split(tmp_path: Path) -> None:
    (tmp_path / "raw").mkdir()
    make_images(tmp_path / "split" / "train" / "LED", 1, blue=0)
    before = snapshot(tmp_path)
    with pytest.raises(SystemExit):
        prepare_data(tmp_path / "raw", tmp_path / "split")
    assert snapshot(tmp_path) == before
