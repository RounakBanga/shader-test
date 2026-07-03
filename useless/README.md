# Shader Task

This directory contains a benchmark package built from `van-gogh.txt`.

Contents:
- `processed_shader/processed.frag`: deterministic GLSL rewrite
- `benchmark/`: public specification, camera config, sample generator, reference generation, and mutation notes
- `evaluation/`: renderer, comparison, and evaluation pipeline
- `docker/`: CPU-only Docker setup for headless rendering

The processed shader keeps the original visual structure while replacing Shadertoy-specific inputs with a conventional shader interface.

## Reference Frames

Generate deterministic reference frames with:

```bash
python shader-task/benchmark/create_references.py
```

This writes the PNGs to both:
- `shader-task/benchmark/reference_frames/`
- `shader-task/evaluation/reference_frames/`

## Docker Evaluation

The Docker image runs the evaluator and writes the test summary JSON to:

- `shader-task/evaluation/test_results.json`

Because the repository is mounted into the container, that JSON is saved on the host filesystem.
