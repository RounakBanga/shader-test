from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

try:
    from .metrics import compare_arrays
except ImportError:  # pragma: no cover - supports direct script execution
    from metrics import compare_arrays


def load_image(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"), dtype=np.uint8)


def compare_images(reference: Path, candidate: Path) -> dict[str, float | bool]:
    ref = load_image(reference)
    cand = load_image(candidate)
    return compare_arrays(ref, cand).to_dict()
