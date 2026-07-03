# Implementation Plan - Shader Test Repo Restructuring & Verifier

Restructure the shader-test repository into three strictly separated trees (`agent-sees/`, `tester/`, `useless/`), fix paths and dependencies in scripts and Docker container, set up two distinct sample generators, calibrate SSIM verifier thresholds using a negative control, and build an automated verifier script.

## User Review Required

> [!IMPORTANT]
> **Optional Component Inclusion in `agent-sees/`**
> As per Step 1, the agent can optionally have access to `render.py` and `renderer/gl.py` inside `agent-sees/` to allow compiling and rendering the submission locally.
> **Recommendation**: We recommend including a copy of `render.py` and `renderer/` in `agent-sees/` so the agent has a self-check tool. The script will be modified to only render arbitrary parameters and not contain any generator logic or grading seeds.
> *Please confirm if you want us to include these render tools in `agent-sees/`.*

## Open Questions

> [!NOTE]
> None at the moment. If you approve the recommendation for the optional render tools, we will proceed with that configuration.

---

## Proposed Changes

### Top-Level Restructuring

We will create three top-level directories:
- `agent-sees/`
- `tester/`
- `useless/`

All existing files will be moved into these folders without deletion.

```mermaid
graph TD
    Root[Repository Root] --> AgentSees[agent-sees/]
    Root --> Tester[tester/]
    Root --> Useless[useless/]
```

#### [NEW] [MANIFEST.md](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/MANIFEST.md)
Contains a complete index of all original files and which directory they landed in.

---

### Component: `agent-sees/`

This folder contains files visible to the agent.

#### [NEW] [task.md](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/agent-sees/task.md)
Rewritten to match the actual state and shader parameters:
- Mentions static PNG reference frames (not videos).
- Specifies the target path for the submission: `shader.frag` at the root of the directory.
- Clearly states that grading uses an automated quantitative image similarity check against a hidden set of camera angles drawn from `camera_config.json`.
- Explains that the public seed is 1337 and provides the sweep configuration.

#### [NEW] [public_spec.txt](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/agent-sees/public_spec.txt)
Rewritten to describe the actual shader uniforms (`resolution`, `sceneTime`, `zoom`, `pan`, `rotation`) and GLSL version (`#version 330 core`), as well as procedural drawing logic.

#### [NEW] [camera_config.json](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/agent-sees/camera_config.json)
Canonical camera parameter ranges copy.

#### [NEW] [reference_frames/](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/agent-sees/reference_frames)
Folder containing public calibration images generated using `create_references.py` with seed 1337.

---

### Component: `tester/`

This folder contains all testing, evaluation, and build infrastructure.

#### [NEW] [camera_config.json](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/camera_config.json)
Canonical copy of camera settings.

#### [NEW] [create_references.py](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/create_references.py)
Fixed import script:
- Adds its own `evaluation` directory dynamically to Python path so `from renderer.gl import ...` works as-is.
- Uses seed 1337 to generate public sweep calibration frames.

#### [NEW] [evaluation/grading_seed.txt](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/evaluation/grading_seed.txt)
Contains the new hidden seed value (e.g., `847120`), completely isolated from other scripts.

#### [NEW] [evaluation/sample_generator.py](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/evaluation/sample_generator.py)
Re-implemented to have a genuinely different sampling algorithm than `create_references.py`:
- Modifies draw order of random parameters.
- Replaces standard wrap/modulo interpolation with a bouncing triangle-wave wrap function.

#### [NEW] [evaluation/verdict.py](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/evaluation/verdict.py)
The unified pass/fail verifier:
- Runs evaluation using the hidden seed.
- Computes SSIM, MSE, PSNR, exact match for each sample.
- Validates against `PER_SAMPLE_SSIM_MIN` and `MEAN_SSIM_MIN`.
- Gracefully catches compilation/run failures and shape mismatches, returning `FAIL` with details instead of crashing.
- Supports a `--generate-references` flag to create/update the target hidden references from the oracle shader.

#### [NEW] [docker/Dockerfile](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/docker/Dockerfile)
- Copies `.` (which will be `tester/` build context) to `/workspace/tester/`.
- Installs pinned dependency versions.
- CMD runs `verdict.py` on `/workspace/shader.frag` mounted at runtime.

#### [NEW] [docker/run_tests.sh](file:///c:/Users/rouna/Downloads/shader-task-20260703T105610Z-3-001/shader-task/tester/docker/run_tests.sh)
Invokes `verdict.py` instead of just running compilation tests.

---

### Component: `useless/`

Contains all stale, redundant, or developer-only files.

- `component_map.md`, `safe_mutations.md`, `transformations.md`
- `thinking_of_dev.md`, `next-steps.md`, `README.md` (original root)
- `.deadcode_before/`, `.deadcode_after/`
- `.sunflower_check*.png`
- Stale reference frames: `benchmark/reference_frames/`, `evaluation/reference_frames/`
- `task.json` (redundant)

---

## Verification Plan

### Threshold Calibration (Step 4)
1. Write a flat-color shader (`flat_sky.frag`) as a negative control.
2. Generate hidden reference frames from the oracle shader using `verdict.py --generate-references`.
3. Evaluate the negative control using `verdict.py --shader flat_sky.frag`. Record the per-sample and mean SSIM.
4. Evaluate the oracle shader to confirm it scores 1.0.
5. Set thresholds:
   - `PER_SAMPLE_SSIM_MIN`: calibrated comfortably above control but below 1.0 (e.g., 0.85).
   - `MEAN_SSIM_MIN`: calibrated similarly (e.g., 0.90).
6. Document these values and their reasoning in `tester/evaluation/threshold_calibration.md`.

### Verification Steps (Step 6)
1. Build the Docker image from `tester/` with an arbitrary folder context.
2. Run `verdict.py` with `processed.frag` (should `PASS`).
3. Run `verdict.py` with `flat_sky.frag` (should `FAIL` gracefully).
4. Verify no leaks of hidden seed or generator files in `agent-sees/`.
5. Check rewritten `task.md` claims.
6. Verify distinct generator implementations.
