#!/usr/bin/env python3
"""Deterministic sample generator for camera/time evaluation."""

from __future__ import annotations

import argparse
import json
import random
from dataclasses import dataclass, asdict
from pathlib import Path


#SEED = 1337


@dataclass(frozen=True)
class Sample:
    viewpoint: int
    frame: int
    sceneTime: float
    zoom: float
    pan: list[float]
    rotation: float


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def generate(seed: int, viewpoints: int, frames: int, duration: float) -> list[Sample]:
    rng = random.Random(seed)
    samples: list[Sample] = []

    # Target parameter ranges
    ZOOM_MIN, ZOOM_MAX = 0.9, 1.2
    PAN_X_MIN, PAN_X_MAX = -0.1, 0.1
    PAN_Y_MIN, PAN_Y_MAX = 0.0, 0.0
    ROT_MIN, ROT_MAX = -0.1, 0.1

    zoom_span = ZOOM_MAX - ZOOM_MIN
    pan_x_span = PAN_X_MAX - PAN_X_MIN
    pan_y_span = PAN_Y_MAX - PAN_Y_MIN
    rot_span = ROT_MAX - ROT_MIN

    for viewpoint in range(viewpoints):
        # Same RNG behaviour: one random base per viewpoint
        base_zoom = rng.uniform(ZOOM_MIN, ZOOM_MAX)
        base_pan_x = rng.uniform(PAN_X_MIN, PAN_X_MAX)
        base_pan_y = rng.uniform(PAN_Y_MIN, PAN_Y_MAX)
        base_rot = rng.uniform(ROT_MIN, ROT_MAX)

        for frame in range(frames):
            alpha = 0.0 if frames <= 1 else frame / (frames - 1)

            # Same RNG behaviour: one time jitter per frame
            time_jitter = (rng.random() - 0.5) * 0.015

            samples.append(
                Sample(
                    viewpoint=viewpoint,
                    frame=frame,
                    sceneTime=round(
                        (0.0 if frames <= 1 else duration * alpha) + time_jitter,
                        6,
                    ),
                    zoom=round(
                        ZOOM_MIN
                        + (((base_zoom - ZOOM_MIN) + alpha * zoom_span) % zoom_span if zoom_span != 0.0 else 0.0),
                        6,
                    ),
                    pan=[
                        round(
                            PAN_X_MIN
                            + (((base_pan_x - PAN_X_MIN) + alpha * pan_x_span) % pan_x_span if pan_x_span != 0.0 else 0.0),
                            6,
                        ),
                        round(
                            PAN_Y_MIN
                            + (((base_pan_y - PAN_Y_MIN) + alpha * pan_y_span) % pan_y_span if pan_y_span != 0.0 else 0.0),
                            6,
                        ),
                    ],
                    rotation=round(
                        ROT_MIN
                        + (((base_rot - ROT_MIN) + alpha * rot_span) % rot_span if rot_span != 0.0 else 0.0),
                        6,
                    ),
                )
            )

    return samples


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--viewpoints", type=int, default=3)
    parser.add_argument("--frames", type=int, default=5)
    parser.add_argument("--duration", type=float, default=6.0)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    seed_file = Path(__file__).resolve().parent / "grading_seed.txt"
    seed = int(seed_file.read_text(encoding="utf-8").strip())

    samples = [asdict(sample) for sample in generate(seed, args.viewpoints, args.frames, args.duration)]
    payload = {
        "seed": seed,
        "viewpoints": args.viewpoints,
        "frames": args.frames,
        "duration": args.duration,
        "samples": samples,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True)
    if args.output is None:
        print(rendered)
    else:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

