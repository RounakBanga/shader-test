from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np
from skimage.metrics import structural_similarity as ssim


@dataclass(frozen=True)
class ImageMetrics:
    exact_equal: bool
    mse: float
    psnr: float
    ssim: float

    def to_dict(self) -> dict[str, float | bool]:
        return asdict(self)


def mse(a: np.ndarray, b: np.ndarray) -> float:
    diff = a.astype(np.float32) - b.astype(np.float32)
    return float(np.mean(diff * diff))


def psnr(mse_value: float, max_value: float = 255.0) -> float:
    if mse_value == 0.0:
        return float("inf")
    return float(20.0 * np.log10(max_value) - 10.0 * np.log10(mse_value))


def compare_arrays(a: np.ndarray, b: np.ndarray) -> ImageMetrics:
    if a.shape != b.shape:
        raise ValueError(f"shape mismatch: {a.shape} vs {b.shape}")
    mse_value = mse(a, b)
    return ImageMetrics(
        exact_equal=bool(np.array_equal(a, b)),
        mse=mse_value,
        psnr=psnr(mse_value),
        ssim=float(ssim(a, b, channel_axis=-1, data_range=255)),
    )

