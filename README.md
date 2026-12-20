# Style Library

**[Browse all 220 styles](CATALOG.md)　·　[Video Games (20)](GAMES.md)　·　[Use with an agent](AGENTS.md)　·　[Open the offline gallery](#find-a-look)**

A white egret bends towards a red paper boat. What happens to the same brushstroke when the bird becomes a whale?

| [Black and Bone](styles/black-and-bone/README.md) | [Painted Double](styles/painted-double/README.md) | [Pocket Lane](styles/pocket-lane/README.md) | [Enamel Stride](styles/enamel-stride/README.md) |
| --- | --- | --- | --- |
| [![An egret cut from white ink](styles/black-and-bone/thumbs/egret.jpg)](styles/black-and-bone/README.md) | [![A patterned bird in photographed reeds](styles/painted-double/thumbs/egret.jpg)](styles/painted-double/README.md) | [![An egret on a miniature wooden pier](styles/pocket-lane/thumbs/egret.jpg)](styles/pocket-lane/README.md) | [![A spotted wing against orange](styles/enamel-stride/thumbs/egret.jpg)](styles/enamel-stride/README.md) |
| [![A bone-white whale in a black sea](styles/black-and-bone/thumbs/whale.jpg)](styles/black-and-bone/README.md) | [![A blue patterned whale beside a fishing boat](styles/painted-double/thumbs/whale.jpg)](styles/painted-double/README.md) | [![A tiny lantern illuminates the whale](styles/pocket-lane/thumbs/whale.jpg)](styles/pocket-lane/README.md) | [![A spotted whale on an orange sea](styles/enamel-stride/thumbs/whale.jpg)](styles/enamel-stride/README.md) |

Five scenes recur across **220 art directions**. Start with the Egret for silhouette, the Traveller for expression, the Parade for crowds, the Whale for scale or Bread for a close study of touch. Each direction includes five original images, six colours, notes on drawing and movement, and a way to check the result.

## Find a look

**On GitHub**, open the [illustrated catalogue](CATALOG.md). Choose an image to see the five studies together. Select any study for the full-size image.

**On your computer**, choose **Code → Download ZIP** on the repository home page and unzip it, or clone the repository. Open `index.html` in a browser. The gallery runs offline without a server or any installation. Switch scenes, search by material or mood, and use **+** on two images to compare them side by side.

**To find a look**, try a collection first. Then combine a drawing treatment with a movement and a palette colour. For example, choose Video Games, then Pixels & voxels. Switch between Whale and Bread to see how the same marks describe scale and texture.

## Take it into a project

Open a style and choose **Copy brief**. Paste it into your agent with a new subject. If the agent accepts images, attach a wide shot and a detail from the same folder. **Copy combined brief** in the comparison view takes the look from one card and the movement from the other.

For an agent that can read this repository, try a request like this one.

> Read [AGENTS.md](AGENTS.md) and use [Black and Bone](styles/black-and-bone/README.md) at `black-and-bone@v002`. A conductor hears a wrong note. Describe the moment from the back row and in close-up. Which marks should stay the same in both shots?

Each folder is self-contained. The [JSON card](styles/black-and-bone/style.json) holds the version, palette, visual rules, proposed movement, pitfalls and a consistency check. Image paths are relative to the card. Keep the ID and version with the project so another agent can pick up the same direction.

### Optional command line

With Python 3.9 or later, run these from the repository root. No packages or keys are required.

```sh
python3 library.py list ink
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
