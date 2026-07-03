# Shader Reconstruction Task

## Objective
Reconstruct the original fragment shader by analyzing the provided reference calibration frames.

## Provided Materials
- `reference_frames/` - Static PNG reference frames showing the expected output for specific parameter sweeps
- `camera_config.json` - Camera configuration ranges and parameters
- `public_spec.txt` - Description of the scene elements and GLSL uniforms

## Output
- Write your final reconstructed shader to `shader.frag` at the root of this folder.

## Evaluation and Grading
- Your submission will be evaluated against a hidden grading set of additional camera/scene samples drawn from the parameter ranges defined in `camera_config.json`.
- The evaluation compares your shader's rendered output against the true reference frames using automated, quantitative image similarity metrics (SSIM).
- To pass, your shader must clear a minimum similarity threshold for every individual sample as well as an aggregate mean threshold across the entire hidden set. You should focus on generalizing across the parameter ranges rather than overfitting to the provided calibration frames.
