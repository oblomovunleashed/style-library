# Working with the Style Library

The [gallery](index.html) and [catalogue](CATALOG.md) work without setup. If someone wants to browse, point them to the [style families](README.md#style-families) or a few relevant entries. If they name a direction, go straight to its folder.

## Choose a direction

Start with a visual family, then choose a technique. For example, open [Paint & wash](families/paint-and-wash.md) and compare Watercolour, Gouache and Oils. Look for light passing through the paint, an opaque matte edge or a ridge of pigment that catches light. Open a specific style before drafting the brief.

In [the browsing index](gallery/categories.json), the first entry in `looks` is the primary family. A second entry means the direction shares traits with another family. The catalogue lists each direction once. Family pages, the gallery and `--look` include both entries.

Read `techniques` by family. A style can have a different technique in each family. Use the [technique index](gallery/techniques.json) for the visual cue and representative style ID. If a family has no technique assigned for a style, inspect the studies before narrowing the selection.

Use movement and colour to narrow the selection. A movement label describes how to direct it. Colour matches an accent or a dominant hue among the six proposed swatches. The neutral range is called Monochrome. Look at the actual studies before choosing.

Try `python3 library.py list --look ink --movement flow --json` or `python3 library.py list --colour blue --movement "Quiet holds"`. The filters combine. Remove the least important constraint if nothing matches.

Only apply a theme when the brief calls for it. The optional gallery filter **Theme** maps to `collection` in the browsing index and `--collection` on the command line. A chapter narrows a theme further.

For example, use `--collection "Video Games"` for a game-themed selection. Look for how the camera follows the action, which surfaces interrupt the path and how light or colour marks the next point of interest. Apply those choices to the new subject. Leave game interfaces, characters and level designs out of the brief.

Start with what the viewer should notice and feel. For an open brief, use `medium`, `family`, `tags` and `suitable` to find two or three candidates. Compare the **same study** in each. Recommend one and explain the choice in terms of the user's scene. For a moment of hesitation, would the audience notice a shifting eye or a pause in a repeated pattern?

## Read the five studies

Open `styles/<id>/style.json`. Resolve `studies.<scene>.file` relative to that folder. Its `README.md` shows the five images together, as in [Black and Bone](styles/black-and-bone/README.md).

| Study | What to look for |
| --- | --- |
| Egret | Follow the contour into empty space. Find the smallest colour accent. |
| Traveller | Check how the face, clothing and light direct the eye. |
| Parade | Trace the main gesture through the crowd. What detail disappears at a distance? |
| Whale | See what happens to edges, shadow and texture on a much larger form. |
| Bread | Inspect the point of contact up close. How few marks describe the material? |

View all five together, then open the extremes of scale at full size. If you only have text access, use the rules and captions and say which visual checks remain open.

## Apply the rules

Keep the user's characters, setting and action. Translate `look` into specific decisions about edges, shapes, colour placement and depth. Treat the palette as a guide. Carry over the relationships that recur across the studies. Leave their props and compositions behind.

Record `id@version` and the chosen rules in the project brief. If a requested version is missing, flag the mismatch before substituting another. For moving work, use `motion` to describe what moves first, where the camera sits and how long the reaction lasts.

If pairing styles, name both revisions and assign each a role. Explain how you will resolve any conflict. For example, keep the photographed setting of **Painted Double** and borrow the delayed third beat of **Wax Interval**. The painted figure pauses while the street behind it keeps moving.

### Example · Black and Bone

> **black-and-bone@v002** · A conductor hears the wrong note. Merge the orchestra into one black mass. Leave a bone-white profile above it and one vermilion cuff button. Keep grey in a distant patch of charcoal. Hold the shoulders still. The pupils shift left, one brow rises, then the baton stops.

Check the result against `avoid` and `test`. Here, the wide view and the close-up should both read as two flat inks and a single accent at thumbnail size. If the close-up gains grey shading, take it out and compare again. Verify timing on moving footage. With stills alone, describe the motion as a proposal.

## Optional command line

From the repository root with Python 3.9 or later, try these read-only commands.

```sh
python3 library.py list --look "Paint and wash" --technique Watercolour --json
python3 library.py list ink
python3 library.py show black-and-bone@v002
python3 library.py brief black-and-bone@v002
python3 library.py brief painted-double@v001 --motion wax-interval@v001
```
