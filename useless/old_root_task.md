# Task

Reconstruct the provided shader from the benchmark samples.

## Goal
Produce a fragment shader that matches the visual behavior of the reference sunflower-field scene.

## Expected interface
- Fragment shader entry point: `main()`
- Required uniforms:
  - `resolution`
  - `sceneTime`
  - `zoom`
  - `pan`
  - `rotation`
- Required varying:
  - `v_uv`

## Output
- A single RGBA image per evaluation sample
- Deterministic output for identical uniform inputs

## What is provided
- Short rendered video samples from the hidden reference shader
- Camera/time samples generated deterministically

## What you must recreate
- The overall composition
- The sunflower field
- The mountain band
- The sun and cypress tree silhouette
- The painterly, stroke-based look

