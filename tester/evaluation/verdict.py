#!/usr/bin/env python3
"""Pass/Fail verdict generator for shader submission evaluation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Add parent directory to sys.path to resolve local imports correctly
sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare import compare_images
from sample_generator import generate
from renderer.gl import Camera, render_shader, save_png, create_context

# Default threshold placeholders (will be calibrated)
PER_SAMPLE_SSIM_MIN = 0.90
MEAN_SSIM_MIN = 0.95


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--shader",
        type=Path,
        default=None,
        help="Path to shader.frag to evaluate",
    )
    parser.add_argument(
        "--reference-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "reference_frames",
        help="Directory containing the target reference frames",
    )
    parser.add_argument(
        "--generate-references",
        action="store_true",
        help="Generate reference frames using the oracle shader",
    )
    parser.add_argument(
        "--oracle-shader",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "processed_shader" / "processed.frag",
        help="Path to the oracle shader for generating references",
    )
    parser.add_argument(
        "--viewpoints",
        type=int,
        default=5,
        help="Number of viewpoints",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=6,
        help="Number of frames per viewpoint",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=6.0,
        help="Scene duration",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1280,
        help="Render width",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=720,
        help="Render height",
    )
    args = parser.parse_args()

    # Load grading seed from grading_seed.txt
    seed_file = Path(__file__).resolve().parent / "grading_seed.txt"
    if not seed_file.exists():
        print(f"Error: {seed_file} not found.", file=sys.stderr)
        return 1
    seed = int(seed_file.read_text(encoding="utf-8").strip())

    # Generate testing viewpoints/frames
    samples = generate(seed, args.viewpoints, args.frames, args.duration)

    # 1. Option: Generate reference frames from the oracle shader
    if args.generate_references:
        args.reference_dir.mkdir(parents=True, exist_ok=True)
        print(f"Generating {len(samples)} references from {args.oracle_shader} using seed {seed}...")
        for i, sample in enumerate(samples):
            try:
                img = render_shader(
                    args.oracle_shader,
                    args.width,
                    args.height,
                    Camera(
                        sceneTime=sample.sceneTime,
                        zoom=sample.zoom,
                        pan=(sample.pan[0], sample.pan[1]),
                        rotation=sample.rotation,
                    ),
                )
                ref_path = args.reference_dir / f"v{sample.viewpoint:02d}_f{sample.frame:02d}.png"
                save_png(img, ref_path)
            except Exception as e:
                print(f"Failed rendering reference for sample {i}: {e}", file=sys.stderr)
                return 1
        print("References generated successfully.")
        return 0

    # 2. Evaluation Mode
    if args.shader is None:
        print("Error: --shader must be specified for evaluation.", file=sys.stderr)
        return 1

    if not args.shader.exists():
        result = {
            "verdict": "FAIL",
            "reason": f"Submitted shader file not found at: {args.shader}",
            "per_sample": [],
            "aggregate": {},
        }
        print(json.dumps(result, indent=2))
        return 0

    # Initialize workspace for candidate renders
    workspace = Path("/tmp/shader-eval-workspace")
    workspace.mkdir(parents=True, exist_ok=True)

    results = []
    has_errors = False
    fail_reason = ""

    for sample in samples:
        candidate_path = workspace / f"v{sample.viewpoint:02d}_f{sample.frame:02d}.png"
        reference_path = args.reference_dir / f"v{sample.viewpoint:02d}_f{sample.frame:02d}.png"

        if not reference_path.exists():
            has_errors = True
            fail_reason = f"Reference frame missing: {reference_path.name}"
            break

        # Render candidate shader
        try:
            img = render_shader(
                args.shader,
                args.width,
                args.height,
                Camera(
                    sceneTime=sample.sceneTime,
                    zoom=sample.zoom,
                    pan=(sample.pan[0], sample.pan[1]),
                    rotation=sample.rotation,
                ),
            )
            save_png(img, candidate_path)
        except Exception as e:
            has_errors = True
            fail_reason = f"Shader rendering or compilation failed: {e}"
            break

        # Compare candidate with reference
        try:
            metrics = compare_images(reference_path, candidate_path)
            results.append({
                "viewpoint": sample.viewpoint,
                "frame": sample.frame,
                "metrics": metrics,
            })
        except Exception as e:
            has_errors = True
            fail_reason = f"Image comparison failed: {e}"
            break

    # If any compiler or render error occurred
    if has_errors:
        result = {
            "verdict": "FAIL",
            "reason": fail_reason,
            "per_sample": [],
            "aggregate": {},
        }
        print(json.dumps(result, indent=2))
        return 0

    # Calculate aggregations
    ssim_vals = [r["metrics"]["ssim"] for r in results]
    mse_vals = [r["metrics"]["mse"] for r in results]
    psnr_vals = [r["metrics"]["psnr"] for r in results]

    mean_ssim = sum(ssim_vals) / len(ssim_vals) if ssim_vals else 0.0
    min_ssim = min(ssim_vals) if ssim_vals else 0.0
    mean_mse = sum(mse_vals) / len(mse_vals) if mse_vals else float("inf")
    mean_psnr = sum(psnr_vals) / len(psnr_vals) if psnr_vals else 0.0

    aggregate = {
        "mean_ssim": mean_ssim,
        "min_ssim": min_ssim,
        "mean_mse": mean_mse,
        "mean_psnr": mean_psnr,
        "num_frames": len(results),
    }

    # Evaluate verdict against thresholds
    verdict = "PASS"
    reason = ""

    if min_ssim < PER_SAMPLE_SSIM_MIN:
        verdict = "FAIL"
        reason = f"Per-sample SSIM {min_ssim:.4f} is below minimum threshold of {PER_SAMPLE_SSIM_MIN:.4f}"
    elif mean_ssim < MEAN_SSIM_MIN:
        verdict = "FAIL"
        reason = f"Mean SSIM {mean_ssim:.4f} is below minimum threshold of {MEAN_SSIM_MIN:.4f}"

    output_payload = {
        "verdict": verdict,
        "per_sample": results,
        "aggregate": aggregate,
    }
    if reason:
        output_payload["reason"] = reason

    print(json.dumps(output_payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
