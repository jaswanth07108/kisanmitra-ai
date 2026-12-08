"""
Prepare PlantVillage (or custom crop-leaf dataset) with strict train/val/test splitting
and leakage prevention (removes duplicate hashes & groups augmented variants by stem).
"""
import argparse
import hashlib
import re
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from sklearn.model_selection import train_test_split


TARGET_PREFIXES = ("Tomato", "Potato", "Rice", "Cotton", "Chilli", "Pepper")


def extract_group_key(filename: str) -> str:
    """
    Prevent data leakage: PlantVillage often contains multiple augmented/rotated
    variants sharing a base UUID/ID. Group variants together before splitting.
    """
    stem = Path(filename).stem.lower()
    stem = re.sub(r"(_flip|_rot\d+|_aug\d+|_bright|_zoom|_crop\d+)$", "", stem)
    return stem


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def split_dataset(
    raw_dir: Path,
    output_dir: Path,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
) -> None:
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw dataset directory not found: {raw_dir}")

    seen_hashes = set()
    class_dirs = [d for d in sorted(raw_dir.iterdir()) if d.is_dir()]
    if not class_dirs:
        raise ValueError(f"No class folders found in {raw_dir}")

    summary: Dict[str, Dict[str, int]] = {}

    for class_dir in class_dirs:
        groups: Dict[str, List[Path]] = defaultdict(list)
        for img_path in sorted(class_dir.rglob("*")):
            if img_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
                continue
            digest = md5_file(img_path)
            if digest in seen_hashes:
                continue
            seen_hashes.add(digest)
            groups[extract_group_key(img_path.name)].append(img_path)

        group_keys = list(groups.keys())
        if len(group_keys) < 3:
            raise ValueError(f"Class '{class_dir.name}' needs at least 3 distinct groups for train/val/test split.")

        train_keys, temp_keys = train_test_split(
            group_keys, test_size=(val_ratio + test_ratio), random_state=seed
        )
        relative_test = test_ratio / (val_ratio + test_ratio)
        val_keys, test_keys = train_test_split(temp_keys, test_size=relative_test, random_state=seed)

        splits = {"train": train_keys, "val": val_keys, "test": test_keys}
        summary[class_dir.name] = {}

        for split_name, keys in splits.items():
            dest_dir = output_dir / split_name / class_dir.name
            dest_dir.mkdir(parents=True, exist_ok=True)
            count = 0
            for key in keys:
                for src in groups[key]:
                    shutil.copy2(src, dest_dir / src.name)
                    count += 1
            summary[class_dir.name][split_name] = count

    print("Leakage-safe dataset split complete:")
    for cls_name, counts in summary.items():
        print(f"  {cls_name}: train={counts['train']}, val={counts['val']}, test={counts['test']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Leakage-safe PlantVillage train/val/test splitter")
    parser.add_argument("--raw-dir", type=Path, required=True, help="Directory with one folder per disease class")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "processed")
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    split_dataset(args.raw_dir, args.output_dir, args.val_ratio, args.test_ratio, args.seed)
