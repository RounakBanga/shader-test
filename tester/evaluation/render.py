from __future__ import annotations

import argparse
from pathlib import Path

from renderer.gl import Camera, render_shader, save_png


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shader", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--scene-time", type=float, default=0.0)
    parser.add_argument("--zoom", type=float, default=1.0)
    parser.add_argument("--pan-x", type=float, default=0.0)
    parser.add_argument("--pan-y", type=float, default=0.0)
    parser.add_argument("--rotation", type=float, default=0.0)
    args = parser.parse_args()

    image = render_shader(
        args.shader,
        args.width,
        args.height,
        Camera(
            sceneTime=args.scene_time,
            zoom=args.zoom,
            pan=(args.pan_x, args.pan_y),
            rotation=args.rotation,
        ),
    )
    save_png(image, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
