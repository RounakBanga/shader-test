#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../evaluation"

python3 -m py_compile \
  render.py \
  compare.py \
  metrics.py \
  evaluate.py \
  renderer/gl.py

python3 ../benchmark/sample_generator.py --viewpoints 2 --frames 3 --duration 1.5 >/tmp/shader-task-samples.json

