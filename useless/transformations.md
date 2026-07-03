# Transformations

This benchmark converts the original Shadertoy-style shader into a conventional GLSL fragment shader that can be compiled and rendered in a standalone evaluator.

## Shader interface changes
- Replaced `mainImage(out vec4, in vec2)` with `main()`
- Replaced `iResolution` with `resolution`
- Replaced `iTime` with `sceneTime`
- Replaced Shadertoy mouse and channel inputs with explicit evaluator-controlled uniforms
- Added `v_uv` as the fragment input coordinate

## Determinism changes
- Removed dependence on wall-clock time
- Removed dependence on frame counters
- Kept animation but routed it through `sceneTime`
- Kept hash/noise functions deterministic and spatially driven

## Modularity changes
- Split camera transform logic into reusable functions
- Grouped major visual regions into named functions:
  - `mountainLayer`
  - `fieldLayer`
  - `cypressTree`
  - `drawSunFlowerField`
  - `composeScene`

## Camera pipeline
The evaluator applies the camera in the following order:
1. normalize coordinates to `[0, 1]`
2. center around the image midpoint
3. apply zoom
4. apply rotation
5. apply pan

## Visual preservation
- Preserved the original sunflower field, cypress tree, mountains, and sun composition
- Preserved the palette and stroke-heavy painterly style
- Preserved scene motion, but made it deterministic through `sceneTime`

