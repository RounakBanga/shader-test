#!/usr/bin/env python3
"""Render deterministic reference frames from the shader."""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "evaluation"))

REPO_ROOT = Path(__file__).resolve().parent

from renderer.gl import Camera, render_shader, save_png


def wrapped_sweep(
    rng: random.Random,
    low: float,
    high: float,
    frames: int,
) -> list[float]:
    """Generate a deterministic wrapped sweep in [low, high]."""

    if frames <= 1:
        return [rng.uniform(low, high)]

    span = high - low
    start = rng.uniform(low, high)

    return [
        low + ((start - low) + i * span / (frames - 1)) % span
        for i in range(frames)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--shader",
        type=Path,
        default=REPO_ROOT / "processed_shader" / "processed.frag",
    )
    parser.add_argument("--frames", type=int, default=10)
    parser.add_argument("--duration", type=float, default=6.0)
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "output",
    )
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--seed", type=int, default=1337)
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)

    rng = random.Random(args.seed)

    # ------------------------------------------------------------------
    # Defaults
    # ------------------------------------------------------------------

    DEFAULT_TIME = 0.0
    DEFAULT_ZOOM = 1.0
    DEFAULT_PAN = (0.0, 0.0)
    DEFAULT_ROTATION = 0.0

    # ------------------------------------------------------------------
    # Parameter ranges
    # ------------------------------------------------------------------

    TIME_MIN, TIME_MAX = 0.0, args.duration
    ZOOM_MIN, ZOOM_MAX = 0.9, 1.2
    PAN_MIN, PAN_MAX = -0.1, 0.1
    ROT_MIN, ROT_MAX = -0.1, 0.1

    # ------------------------------------------------------------------
    # Generate sweep values
    # ------------------------------------------------------------------

    time_values = wrapped_sweep(
        rng,
        TIME_MIN,
        TIME_MAX,
        args.frames*2,
    )

    zoom_values = wrapped_sweep(
        rng,
        ZOOM_MIN,
        ZOOM_MAX,
        args.frames,
    )

    pan_values = wrapped_sweep(
        rng,
        PAN_MIN,
        PAN_MAX,
        args.frames,
    )

    rotation_values = wrapped_sweep(
        rng,
        ROT_MIN,
        ROT_MAX,
        args.frames,
    )

    # ------------------------------------------------------------------
    # Construct sweeps
    # ------------------------------------------------------------------

    sweeps = {
        "time_sweep": [
            Camera(
                sceneTime=t,
                zoom=DEFAULT_ZOOM,
                pan=DEFAULT_PAN,
                rotation=DEFAULT_ROTATION,
            )
            for t in time_values
        ],
        "zoom_sweep": [
            Camera(
                sceneTime=DEFAULT_TIME,
                zoom=z,
                pan=DEFAULT_PAN,
                rotation=DEFAULT_ROTATION,
            )
            for z in zoom_values
        ],
        "pan_sweep": [
            Camera(
                sceneTime=DEFAULT_TIME,
                zoom=DEFAULT_ZOOM,
                pan=(p, 0.0),
                rotation=DEFAULT_ROTATION,
            )
            for p in pan_values
        ],
        "rotation_sweep": [
            Camera(
                sceneTime=DEFAULT_TIME,
                zoom=DEFAULT_ZOOM,
                pan=DEFAULT_PAN,
                rotation=r,
            )
            for r in rotation_values
        ],
    }

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------

    total = 0

    for sweep_name, cameras in sweeps.items():
        sweep_dir = args.output / sweep_name
        sweep_dir.mkdir(parents=True, exist_ok=True)

        for i, camera in enumerate(cameras):
            image = render_shader(
                args.shader,
                args.width,
                args.height,
                camera,
            )

            save_png(
                image,
                sweep_dir / f"{sweep_name}_{i:02d}.png",
            )

            total += 1

    print(f"Wrote {total} reference frames to {args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
