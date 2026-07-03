#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

docker run --rm \
  -v "$ROOT_DIR/..:/workspace" \
  -w /workspace/shader-task/evaluation \
  shader-task-test \
  python ../benchmark/create_references.py --output ../evaluation/reference_frames/
