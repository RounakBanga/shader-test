from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare import compare_images
from render import main as render_main
from sample_generator import generate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shader", required=True, type=Path)
    parser.add_argument("--reference-dir", type=Path, default=Path("reference_frames"))
    parser.add_argument("--workspace", type=Path, default=Path("/tmp/shader-eval"))
    parser.add_argument("--output-json", type=Path, default=None)
    parser.add_argument("--viewpoints", type=int, default=5)
    parser.add_argument("--frames", type=int, default=6)
    parser.add_argument("--duration", type=float, default=6.0)
    args = parser.parse_args()

    seed_file = Path(__file__).resolve().parent / "grading_seed.txt"
    seed = int(seed_file.read_text(encoding="utf-8").strip())

    args.workspace.mkdir(parents=True, exist_ok=True)
    samples = generate(seed, args.viewpoints, args.frames, args.duration)
    results = []
    missing = []
    for sample in samples:
        candidate = args.workspace / f"v{sample.viewpoint:02d}_f{sample.frame:02d}.png"
        render_main_args = [
            "--shader", str(args.shader),
            "--output", str(candidate),
            "--scene-time", str(sample.sceneTime),
            "--zoom", str(sample.zoom),
            "--pan-x", str(sample.pan[0]),
            "--pan-y", str(sample.pan[1]),
            "--rotation", str(sample.rotation),
        ]
        # Reuse the CLI entry point so the same rendering path is exercised.
        old_argv = sys.argv
        try:
            sys.argv = ["render.py", *render_main_args]
            render_main()
        finally:
            sys.argv = old_argv

        reference = args.reference_dir / candidate.name
        if not reference.exists():
            missing.append(reference.name)
            continue
        results.append({"sample": sample.__dict__, "metrics": compare_images(reference, candidate)})

    payload = {
        "count": len(results),
        "missing_reference_frames": missing,
        "results": results,
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True)
    print(rendered)
    if args.output_json is not None:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
