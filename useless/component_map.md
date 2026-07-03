# Component Map

| Component | Function / Area | Responsibility |
| --- | --- | --- |
| Coordinate normalization | `normalizeCoords`, `centerCoords` | Convert fragment coordinates into scene space |
| Camera controls | `zoomCoords`, `rotateCoords`, `panCoords`, `applyCamera` | Apply evaluator-provided camera parameters |
| Hashing | `hash12`, `hash22`, `randOneD` | Deterministic pseudo-random values |
| Noise | `noise`, `s_noise`, `fbm` | Procedural grain and paint texture |
| Line primitives | `drawHalfVectorWithLength`, `drawStemLeave` | Build stems, leaves, and strokes |
| Petals | `drawPetals` | Form the sunflower petal ring |
| Flower head | `drawSunFlower` | Compose stem, petals, and center spiral |
| Repeated flowers | `drawSunFlowerField` | Place many flowers with deterministic variation |
| Mountains | `mountainLayer` | Render distant mountain bands |
| Field | `fieldLayer` | Create foreground color and ground texture |
| Cypress tree | `cypressTree` | Render the dark tree silhouette |
| Final output | `main` | Write the final fragment color |

