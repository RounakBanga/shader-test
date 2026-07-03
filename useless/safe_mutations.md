# Safe Mutations

## Background and atmospheric layers
- Location: `composeScene`, `mountainLayer`, `fieldLayer`, `cypressTree`
- Purpose: build the sky, mountains, field, and tree silhouette
- Safe modifications:
  - adjust fog strength
  - adjust background contrast
  - change mountain depth or haze
  - tune field noise amplitude
- Unsafe modifications:
  - change layer ordering
  - remove the sun or cypress silhouette
  - replace the scene palette wholesale

## Sun rendering
- Location: `composeScene`
- Purpose: render the sun disk, corona, and radial shimmer
- Safe modifications:
  - tune corona radius
  - change shimmer strength
  - alter sun glow falloff
- Unsafe modifications:
  - move the sun outside the visible composition range
  - replace the sun with a different shape language

## Sunflower stems and leaves
- Location: `drawSunFlower`, `drawSunFlowerField`
- Purpose: generate stalks, leaves, and repeated field structures
- Safe modifications:
  - change stem thickness
  - modify leaf curvature
  - adjust repetition density
  - tune field drift speed
- Unsafe modifications:
  - remove repetition entirely
  - change the flowers into non-floral geometry

## Sunflower petals
- Location: `drawPetals`
- Purpose: build the yellow petal ring and local petal motion
- Safe modifications:
  - adjust petal thickness
  - tweak petal spread
  - change petal wobble amplitude
- Unsafe modifications:
  - eliminate the petal ring
  - change the petal directionality

## Center spiral
- Location: `drawSunFlower`
- Purpose: create the segmented sunflower center
- Safe modifications:
  - adjust dash density
  - tune spiral segmentation
  - adjust center color mixing
- Unsafe modifications:
  - flatten the spiral into a plain disk
  - alter its radial structure

## Camera and global transform
- Location: `normalizeCoords`, `centerCoords`, `zoomCoords`, `rotateCoords`, `panCoords`
- Purpose: standardize the input coordinate frame
- Safe modifications:
  - adjust default camera parameters
  - tune zoom and pan ranges
- Unsafe modifications:
  - change the order of coordinate transforms
  - bypass the camera transform entirely

## Global post processing
- Location: `composeScene`
- Purpose: apply the final canvas grain and finish
- Safe modifications:
  - change film grain amount
  - tune final contrast
- Unsafe modifications:
  - introduce nondeterministic post processing

