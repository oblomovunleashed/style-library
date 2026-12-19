[All styles](../../CATALOG.md) · [Agent instructions](../../AGENTS.md) · [JSON card](style.json)

# Terminal Tide

Monospaced ASCII animation  ·  `terminal-tide@v001`

*A whole figure can turn inside a page of symbols without a single row moving.*

[![A pale egret made of luminous symbols lowers its bill towards a small red boat on rows of dark water.](egret.jpg)](egret.jpg)

| Traveller | Parade |
| --- | --- |
| [![Pale blue symbols form a woman looking back through rain at a bright streetlamp. Dense yellow marks shape her coat.](thumbs/traveller.jpg)](traveller.jpg) | [![Rows of glowing punctuation trace a drum and brass instruments against a dark background.](thumbs/parade.jpg)](parade.jpg) |

| Whale | Bread |
| --- | --- |
| [![Rows of teal keyboard characters form a rising humpback and a tiny fishing boat. Pale symbols trace the moon and its reflection on the black sea.](thumbs/whale.jpg)](whale.jpg) | [![Rows of glowing turquoise symbols form hands and a torn loaf against black. A sparse trail of marks curls upwards like steam.](thumbs/bread.jpg)](bread.jpg) |

## Art direction

Early computing, graphic music sequences, signal transmissions and stories told through changing silhouettes.

| Screen black | Dim teal | Sea glass | Aquamarine | Ice | Phosphor white |
| --- | --- | --- | --- | --- | --- |
| `#030A0C` | `#103438` | `#277376` | `#67BEBC` | `#AFF0EB` | `#EEFFFA` |

### Look

- **Line** — Fix every mark to a cell of the same size. Step from a full, dense glyph through a cross to a fine dot at an edge. Leave enough black between marks for individual rows to remain visible.
- **Shape** — Draw the gesture first as a broad silhouette. Cut in the smallest possible gaps for a joint or an expression, then translate each change of density into a choice of character.
- **Colour** — Use a dark field and one cool luminous ink. Change brightness by varying the amount of ink inside each cell. For an inversion, turn the background into a dense field and leave the figure empty.
- **Space** — Preserve one continuous screen grid through every depth. Leave a quiet area beside the silhouette for the next shape to enter. Overlap subjects by interrupting rows cleanly.

### Proposed movement

- **Performance** — Lead with one protruding part of the silhouette. Advance its tip one cell at a time, then replace a broader swathe of symbols as the rest of the form catches up.
- **Camera** — Keep the grid still. To move closer, rebuild the image with a larger share of the available cells, keeping the symbols at their original size.
- **Timing** — Hold a legible shape for a beat, make a fast change and let the next pose settle. Reverse the light and dark fields once at a decisive change of direction.

### Avoid

- Characters sliding between cells
- Smooth filled contours
- Words used as labels
- A second grid following the subject

### Style check

Can the silhouette move convincingly while every row and column stays in exactly the same place?

---

Get a brief from the repository root with `python3 library.py brief terminal-tide@v001`.
