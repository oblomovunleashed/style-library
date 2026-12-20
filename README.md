# Style Library

**[Browse all 250 styles](CATALOG.md)　·　[Use with an agent](AGENTS.md)　·　[Open the offline gallery](#find-a-look)**

## Style families

Follow the same egret and red paper boat across the families. Select an image to browse the styles in that family. Each direction counts once under its primary look.

<!-- family covers -->
| [Paint & wash (21)](CATALOG.md#paint-and-wash) | [Ink & pencil (26)](CATALOG.md#ink-and-pencil) | [Cel & cartoon (22)](CATALOG.md#cel-and-cartoon) | [Graphic shapes (15)](CATALOG.md#graphic-shapes) |
| --- | --- | --- | --- |
| [![Ink & Air](styles/ink-and-air/thumbs/egret.jpg)](CATALOG.md#paint-and-wash) | [![Black and Bone](styles/black-and-bone/thumbs/egret.jpg)](CATALOG.md#ink-and-pencil) | [![Pepper Pop](styles/pepper-pop/thumbs/egret.jpg)](CATALOG.md#cel-and-cartoon) | [![Jazz Angles](styles/jazz-angles/thumbs/egret.jpg)](CATALOG.md#graphic-shapes) |

| [Print & pattern (13)](CATALOG.md#print-and-pattern) | [Paper & collage (14)](CATALOG.md#paper-and-collage) | [Models & craft (36)](CATALOG.md#models-and-craft) | [Sculpted 3D (31)](CATALOG.md#sculpted-3d) |
| --- | --- | --- | --- |
| [![Illuminated Folklore](styles/illuminated-folklore/thumbs/egret.jpg)](CATALOG.md#print-and-pattern) | [![Paper Spring](styles/paper-spring/thumbs/egret.jpg)](CATALOG.md#paper-and-collage) | [![Patchwork Pulleys](styles/patchwork-pulleys/thumbs/egret.jpg)](CATALOG.md#models-and-craft) | [![Pocket Chorus](styles/pocket-chorus/thumbs/egret.jpg)](CATALOG.md#sculpted-3d) |

| [Pixels & voxels (10)](CATALOG.md#pixels-and-voxels) | [Light & shadow (12)](CATALOG.md#light-and-shadow) | [Live action (38)](CATALOG.md#live-action) | [Optical effects (12)](CATALOG.md#optical-effects) |
| --- | --- | --- | --- |
| [![Tile Canopy](styles/tile-canopy/thumbs/egret.jpg)](CATALOG.md#pixels-and-voxels) | [![Shutterwell](styles/shutterwell/thumbs/egret.jpg)](CATALOG.md#light-and-shadow) | [![Salt Distance](styles/salt-distance/thumbs/egret.jpg)](CATALOG.md#live-action) | [![Quicksilver](styles/quicksilver/thumbs/egret.jpg)](CATALOG.md#optical-effects) |
<!-- end family covers -->

Five scenes recur across **250 art directions**. Start with the Egret for silhouette, the Traveller for expression, the Parade for crowds, the Whale for scale or Bread for a close study of touch. Each direction includes five original images, six colours, notes on drawing and movement, and a way to check the result.

## Find a look

**On GitHub**, open the [illustrated catalogue](CATALOG.md). Choose an image to see the five studies together. Select any study for the full-size image.

**On your computer**, choose **Code → Download ZIP** on the repository home page and unzip it, or clone the repository. Open `index.html` in a browser. The gallery runs offline without a server or any installation. Switch scenes, search by material or mood, and use **+** on two images to compare them side by side.

**To find a look**, choose a family such as **Ink & pencil**. Switch between Whale and Bread to see how the same marks describe scale and texture. The offline gallery includes secondary matches, so a style that combines ink and paint can appear in both families.

Choose **Filters** to narrow the results by movement, colour or theme. Choose **All families** to change the look while keeping those filters.

## Take it into a project

Open a style and choose **Copy brief**. Paste it into your agent with a new subject. If the agent accepts images, attach a wide shot and a detail from the same folder. **Copy combined brief** in the comparison view takes the look from one card and the movement from the other.

For an agent that can read this repository, try a request like this one.

> Read [AGENTS.md](AGENTS.md) and use [Black and Bone](styles/black-and-bone/README.md) at `black-and-bone@v002`. A conductor hears a wrong note. Describe the moment from the back row and in close-up. Which marks should stay the same in both shots?

Each folder is self-contained. The [JSON card](styles/black-and-bone/style.json) holds the version, palette, visual rules, proposed movement, pitfalls and a consistency check. Image paths are relative to the card. Keep the ID and version with the project so another agent can pick up the same direction.

### Optional command line

With Python 3.9 or later, run these from the repository root. No packages or keys are required.

```sh
python3 library.py list --look ink --movement flow
python3 library.py list miniature --json
python3 library.py show black-and-bone@v002
python3 library.py brief painted-double@v001 --motion wax-interval@v001
```

`show` returns JSON with image paths relative to the repository root. `brief` prints plain text for any agent.

<details>
<summary>Maintaining the collection</summary>

Edit a style’s `style.json` and update its version when changing direction. Keep the five full-size JPEGs beside the card and the smaller copies in `thumbs/`. Use `gallery/categories.json` for browsing labels, separate from the art direction. Rebuild the catalogue, style pages and browser index, then check the result.

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -m unittest discover -s tests
```

</details>
