[All styles](../../CATALOG.md) · [Agent instructions](../../AGENTS.md) · [JSON card](style.json)

# Circuit Rust

Pixel textures on industrial 3D surfaces  ·  `circuit-rust@v001`

*A stripe of cold light picks out every chip. A red flash compresses the space behind it.*

[![A white egret investigates a red paper boat on a flooded industrial dock between red floodlights and cyan strips.](egret.jpg)](egret.jpg)

| Traveller | Parade |
| --- | --- |
| [![A woman in a yellow coat runs across a wet steel street, looking back towards a red lamp beneath heavy cables.](thumbs/traveller.jpg)](traveller.jpg) | [![A drummer with raised mallet leads brass players through a red and turquoise passage lined with pipes and vents.](thumbs/parade.jpg)](parade.jpg) |

| Whale | Bread |
| --- | --- |
| [![A great whale surfaces between dock cranes beside a lantern boat, blue moonlight picking out its back.](thumbs/whale.jpg)](whale.jpg) | [![Two hands break a steaming loaf over a steel deck lit by red and cyan strips.](thumbs/bread.jpg)](bread.jpg) |

## Art direction

A close escape through machinery, a failing power grid or a precarious repair.

| Plum | Steel | Rust | Alarm | Oxide | Strip |
| --- | --- | --- | --- | --- | --- |
| `#1C1424` | `#3D3946` | `#853832` | `#FC412A` | `#13525B` | `#7BE4E9` |

### Look

- **Line** — Build bevels into the geometry. Map patches of square colour onto the solid so that they follow perspective. Keep the grime uneven and the long rim sharp.
- **Shape** — Repeat thick slabs with clipped corners. Cut narrow recesses into the slabs and lead a bundle of curved lines across them. Leave a clean patch around the gesture.
- **Colour** — Push one side towards hot red and the opposite rim towards cyan. Keep the midtones dark purple. Let small pale edges pick up whichever light they face.
- **Space** — Set a broad plane close to a low lens. Separate near and far with alternating light strips and a few soft pockets of vapour. Keep the texture shrinking into the distance.

### Proposed movement

- **Performance** — Plant the weight against a heavy surface. Lever away, brush a loose fitting and let the fitting vibrate after the body clears it.
- **Camera** — Travel low past the seams. Pitch up as the weight releases to expose a second line of light, then settle back behind the nearest edge.
- **Timing** — Start with a slow load, move sharply through the brightest patch and leave a few uneven aftershocks in the smaller parts.

### Avoid

- Applying a pixel grid over the entire view
- Lighting the walls and the action equally
- Polishing away the stepped patches of wear

### Style check

Do the square marks shrink and turn with their surfaces when the camera travels past?

---

Get a brief from the repository root with `python3 library.py brief circuit-rust@v001`.
