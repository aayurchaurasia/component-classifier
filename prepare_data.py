"""Split data/raw/<class>/ images into data/split/<train|val|test>/<class>/.

Run with: python prepare_data.py
"""

import hashlib
import random
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
SPLIT_DIR = ROOT / "data" / "split"

# Train/val/test split: the model learns from "train", we compare settings on
# "val", and "test" is kept aside for one final, unbiased accuracy estimate.
SPLITS = ("train", "val", "test")
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15  # test gets whatever remains (about 15%)

# Random seed: fixes the shuffle so every run produces the same split, which
# keeps results from different training runs comparable.
SEED = 42


@dataclass
class ScanResult:
    """Usable images per class, plus the files that were skipped."""

    images: dict[str, list[Path]] = field(default_factory=dict)
    unreadable: list[Path] = field(default_factory=list)
    # Pairs of (skipped file, identical file that was kept).
    duplicates: list[tuple[Path, Path]] = field(default_factory=list)


def is_readable(path: Path) -> bool:
    """Return whether the image can be fully decoded, not just opened."""
    try:
        with Image.open(path) as image:
            image.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return False
    return True


def scan_images(raw_dir: Path) -> ScanResult:
    """Find usable images, skipping unreadable files and exact duplicates."""
    result = ScanResult()
    # Data leakage: if the same image were in both train and test, the model
    # could score well by memorising it. Duplicates are therefore removed
    # before splitting, and across all classes. "Exact" means identical bytes.
    seen: dict[str, Path] = {}
    class_dirs = sorted((p for p in raw_dir.iterdir() if p.is_dir()), key=lambda p: p.name)
    for class_dir in class_dirs:
        kept = result.images.setdefault(class_dir.name, [])
        # Sort because directory order varies between operating systems.
        for path in sorted((p for p in class_dir.iterdir() if p.is_file()), key=lambda p: p.name):
            if not is_readable(path):
                result.unreadable.append(path)
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in seen:
                result.duplicates.append((path, seen[digest]))
                continue
            seen[digest] = path
            kept.append(path)
    return result


def split_images(
    images: dict[str, list[Path]], seed: int = SEED
) -> dict[str, dict[str, list[Path]]]:
    """Return {split: {class: paths}} using a stratified random split."""
    result: dict[str, dict[str, list[Path]]] = {split: {} for split in SPLITS}
    # Stratified split: each class is divided 70/15/15 separately, so every
    # split has the same class balance as the full dataset, even for rare classes.
    for class_name, paths in images.items():
        shuffled = list(paths)
        # Seeding per class means changing one class does not reshuffle others.
        random.Random(f"{seed}-{class_name}").shuffle(shuffled)
        train_end = round(len(shuffled) * TRAIN_RATIO)
        val_end = train_end + round(len(shuffled) * VAL_RATIO)
        result["train"][class_name] = shuffled[:train_end]
        result["val"][class_name] = shuffled[train_end:val_end]
        result["test"][class_name] = shuffled[val_end:]
    return result


def write_split(split: dict[str, dict[str, list[Path]]], split_dir: Path) -> None:
    """Replace split_dir with fresh copies of the images."""
    if split_dir.exists():
        shutil.rmtree(split_dir)
    for split_name, classes in split.items():
        for class_name, paths in classes.items():
            target_dir = split_dir / split_name / class_name
            target_dir.mkdir(parents=True)
            for path in paths:
                shutil.copyfile(path, target_dir / path.name)


def print_summary(split: dict[str, dict[str, list[Path]]], scan: ScanResult) -> None:
    """Print counts per class per split, then the skipped files."""
    width = max(len(name) for name in [*scan.images, "class", "total"])
    print(f"{'class':<{width}}" + "".join(f"{s:>7}" for s in (*SPLITS, "total")))
    rows = {name: [len(split[s][name]) for s in SPLITS] for name in scan.images}
    rows["total"] = [sum(column) for column in zip(*rows.values(), strict=True)]
    for name, counts in rows.items():
        print(f"{name:<{width}}" + "".join(f"{n:>7}" for n in (*counts, sum(counts))))

    print(f"\nSkipped {len(scan.unreadable)} unreadable, {len(scan.duplicates)} duplicate")
    for path in scan.unreadable:
        print(f"  unreadable: {path.parent.name}/{path.name}")
    for path, original in scan.duplicates:
        # The same image under two classes means one of the labels is wrong.
        if path.parent != original.parent:
            print(
                f"  WARNING: {path.parent.name}/{path.name} is identical to "
                f"{original.parent.name}/{original.name} (kept); check the label"
            )


def prepare_data(raw_dir: Path = RAW_DIR, split_dir: Path = SPLIT_DIR) -> None:
    """Scan raw_dir, split its images, and write them to split_dir."""
    raw, out = raw_dir.resolve(), split_dir.resolve()
    # split_dir gets deleted, so it must never contain or sit inside raw_dir.
    if raw == out or raw in out.parents or out in raw.parents:
        raise ValueError(f"{split_dir} and {raw_dir} must not overlap")
    if not raw_dir.is_dir():
        raise SystemExit(f"Folder not found: {raw_dir}")
    scan = scan_images(raw_dir)
    # Check before clearing, so a bad input does not wipe the previous split.
    if not any(scan.images.values()):
        raise SystemExit(f"No usable images found in {raw_dir}")
    split = split_images(scan.images)
    write_split(split, split_dir)
    print_summary(split, scan)


if __name__ == "__main__":
    prepare_data()
