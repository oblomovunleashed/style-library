"""Refresh the static browser index and GitHub pages from the individual cards."""
from pathlib import Path
import argparse
import json
import re
from collections import defaultdict
from html import escape

root = Path(__file__).resolve().parents[1]
scenes = ("egret", "traveller", "parade", "whale", "bread")
family_covers = {
    "Paint and wash": "ink-and-air",
    "Ink and pencil": "black-and-bone",
    "Cel and cartoon": "pepper-pop",
    "Graphic shapes": "jazz-angles",
    "Print and pattern": "illuminated-folklore",
    "Paper and collage": "paper-spring",
    "Models and craft": "patchwork-pulleys",
    "Sculpted 3D": "pocket-chorus",
    "Pixels and voxels": "tile-canopy",
    "Light and shadow": "shutterwell",
    "Live action": "salt-distance",
    "Optical effects": "quicksilver",
}


def looks(card):
    return card["browse"]["looks"] or [card["medium"]]


def families(names):
    return [name for name in family_covers if name in names] + sorted(set(names) - family_covers.keys())


def link(name):
    return name.lower().replace(" ", "-")


def family_path(name):
    return f"families/{link(name)}.md"


def covers(cards):
    """The catalogue lists each direction once. A gallery filter matches either family."""
    buttons, tiles = [], []
    for name in families({label for c in cards for label in looks(c)}):
        matching = [c for c in cards if name in looks(c)]
        primary = [c for c in matching if name == looks(c)[0]]
        cover = next((c for c in matching if c["id"] == family_covers.get(name)), (primary or matching)[0])
        image = f'styles/{cover["id"]}/thumbs/egret.jpg'
        title = name.replace(" and ", " & ")
        buttons.append(f'          <button data-look="{escape(name)}" data-cover="{cover["id"]}">'
                       f'<img src="{image}" alt=""><span>{escape(title)} <small>{len(matching)}</small></span></button>')
        if name in family_covers or primary:
            target = family_path(name) if name in family_covers else "CATALOG.md#" + link(name)
            tiles.append((f"[{title} ({len(matching)})]({target})", f'[![{cover["name"]}]({image})]({target})'))
    return "\n".join(buttons), "\n".join(grid(tiles, 4))


def read(path):
    card = json.loads(path.read_text(encoding="utf-8"))
    slug = path.parent.name
    if card["id"] != slug or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise ValueError(f"Unmatched ID in {path}")
    if not re.fullmatch(r"v\d{3}", card["version"]):
        raise ValueError(f"Check version for {slug}")
    if set(card["studies"]) != set(scenes):
        raise ValueError(f"Check study names for {slug}")
    if len(card["palette"]) != 6 or not all(re.fullmatch(r"#[\dA-Fa-f]{6}", p["hex"]) for p in card["palette"]):
        raise ValueError(f"Check colour swatches for {slug}")
    for scene, entry in card["studies"].items():
        if entry["file"] != scene + ".jpg" or not entry["alt"].strip():
            raise ValueError(f"Check {slug} {scene}")
        for folder in (path.parent, path.parent / "thumbs"):
            with (folder / entry["file"]).open("rb") as image:
                if image.read(3) != b"\xff\xd8\xff":
                    raise ValueError(f"Check image for {slug} {scene}")
    return card


def table(heads, values):
    return ["| " + " | ".join(row) + " |" for row in (heads, ["---"] * len(heads), values)]


def grid(tiles, columns):
    lines = []
    for start in range(0, len(tiles), columns):
        row = tiles[start:start + columns]
        row += [(" ", " ")] * (columns - len(row))
        lines += table(*zip(*row)) + [""]
    return lines


def style_grid(cards, prefix="", columns=3):
    tiles = []
    for c in cards:
        folder = prefix + "styles/" + c["id"]
        page = folder + "/README.md"
        alt = c["studies"]["egret"]["alt"].replace("|", "·")
        tiles.append((f"[{c['name']}]({page})", f"[![{alt}]({folder}/thumbs/egret.jpg)]({page})"))
    return grid(tiles, columns)


def technique_pages(cards, index):
    """Keep the complete family visible as new styles await a technique label."""
    if set(index) != set(family_covers):
        raise ValueError("Check families in gallery/techniques.json")
    groups = defaultdict(list)
    for c in cards:
        labels = c["browse"].get("techniques", {})
        for family, label in labels.items():
            if family not in looks(c) or not any(t["name"] == label for t in index.get(family, [])):
                raise ValueError(f"Unknown technique {label!r} in {family} for {c['id']}")
        for family in looks(c):
            groups[family, labels.get(family)].append(c)

    pages = {}
    for family, entries in index.items():
        tiles, sections = [], []
        anchors = {link(family), "more-styles"}
        for entry in entries:
            name, cover = entry["name"], entry["cover"]
            members = groups[family, name]
            anchor = link(name)
            if anchor in anchors or not re.fullmatch(r"[\w-]+", anchor):
                raise ValueError(f"Check technique heading {name!r} in {family}")
            anchors.add(anchor)
            example = next((c for c in members if c["id"] == cover), None)
            if not example:
                raise ValueError(f"Check cover {cover} for {family} / {name}")
            image = f"../styles/{cover}/thumbs/egret.jpg"
            tiles.append((f"[{name} ({len(members)})](#{anchor})",
                          f'[![{example["name"]}]({image})](#{anchor})'))
            sections.append((name, entry["note"], members))
        if groups[family, None]:
            sections.append(("More styles", "", groups[family, None]))
        count = sum(len(members) for _, _, members in sections)
        home = "[All families](../README.md#style-families)"
        lines = [f"# {family}", "", f"{home} · [All styles](../CATALOG.md) · [Use with an agent](../AGENTS.md)", "",
                 f"**{len(tiles)} techniques** · **{count} styles**", "",
                 "Choose a technique to compare the egret studies. Open any style to see all five scenes.", ""]
        lines += grid(tiles, 4 if len(tiles) in (4, 7, 8) else 3)
        if groups[family, None]:
            lines += [f"[More styles ({len(groups[family, None])})](#more-styles)", ""]
        for name, note, members in sections:
            lines += [f"## {name}", ""]
            if note:
                lines += [f"*{note.rstrip('.')}.*", ""]
            lines += style_grid(members, "../", columns=2 if len(members) in (2, 4) else 3)
            lines += [f"[Back to techniques](#{link(family)}) · {home}", ""]
        pages[family_path(family)] = "\n".join(lines)
    return pages


def details(c):
    pin = c["id"] + "@" + c["version"]
    lines = ["[All styles](../../CATALOG.md) · [Agent instructions](../../AGENTS.md) · [JSON card](style.json)",
             "", "# " + c["name"], "", c["family"] + "  ·  `" + pin + "`", "", "*" + c["tagline"] + "*", ""]
    def image(scene, thumbnail=True):
        alt = c["studies"][scene]["alt"].replace("[", "(").replace("]", ")").replace("|", "·")
        file = c["studies"][scene]["file"]
        return f"[![{alt}]({'thumbs/' if thumbnail else ''}{file})]({file})"
    lines += [image("egret", False), ""]
    for pair in (scenes[1:3], scenes[3:]):
        lines += table([s.title() for s in pair], [image(s) for s in pair]) + [""]
    lines += ["## Art direction", "", c["suitable"], ""]
    lines += table([p["name"] for p in c["palette"]], ["`" + p["hex"] + "`" for p in c["palette"]]) + [""]
    for key, title in (("look", "Look"), ("motion", "Proposed movement")):
        lines += ["### " + title, ""]
        for prop, words in c[key].items():
            lines += [f"- **{prop.title()}** — {words}"]
        lines += [""]
    lines += ["### Avoid", ""] + ["- " + item for item in c["avoid"]]
    lines += ["", "### Style check", "", c["test"], "", "---", "",
              "Get a brief from the repository root with `python3 library.py brief " + pin + "`."]
    return "\n".join(lines)


def catalogue(cards, games=False):
    groups = defaultdict(list)
    for c in cards:
        labels = c["browse"]
        family = looks(c)[0]
        groups[(labels["chapter"] if games else "") or family].append(c)
    title = "Video Games" if games else "Style Library"
    lines = ["# " + title, "", f"{len(cards)} directions · {len(cards) * len(scenes):,} original studies",
             "", "Choose an image to see the full set and its art direction. [How to work with an agent](AGENTS.md)", ""]
    if games:
        lines += ["[All styles](CATALOG.md) · [Home](README.md)", "",
                  "Browse by chapter or open the offline gallery to combine a look, a movement and a palette colour. Try the parade for rhythm, the whale for distance and the bread for texture.", ""]
    else:
        lines += ["Each style appears once in its primary family. Browse the [family pages](README.md#style-families) for techniques and secondary matches.", ""]
    order = sorted(groups) if games else families(groups)
    lines += [" · ".join(f"[{name} ({len(groups[name])})](#{link(name)})" for name in order), ""]
    for name in order:
        lines += [f"## {name}", ""]
        if not games and name in family_covers:
            lines += [f"[Browse {name} by technique]({family_path(name)})", ""]
        lines += style_grid(groups[name])
        lines += [f"[Back to the top](#{link(title)})", ""]
    if not games and any("Video Games" in c["tags"] for c in cards):
        lines += ["For a themed selection, browse [Video Games by chapter](GAMES.md)."]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated pages without writing changes")
    args = parser.parse_args()
    cards = sorted((read(p) for p in (root / "styles").glob("*/style.json")), key=lambda c: c["name"].casefold())
    if not cards:
        raise SystemExit("No cards found.")
    categories = json.loads((root / "gallery/categories.json").read_text(encoding="utf-8"))
    techniques = json.loads((root / "gallery/techniques.json").read_text(encoding="utf-8"))
    for card in cards:
        card["browse"] = categories.get(card["id"], dict(looks=[], techniques={}, movement="", colours=[], collection="", chapter=""))
    outputs = {"styles/" + c["id"] + "/README.md": details(c) for c in cards}
    outputs.update(technique_pages(cards, techniques))
    # A local script also works when the gallery is opened directly from disk.
    def script_data(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    outputs["gallery/data.js"] = f"const catalogue = {script_data(cards)};\nconst techniqueIndex = {script_data(techniques)};"
    outputs["CATALOG.md"] = catalogue(cards)
    games = [c for c in cards if "Video Games" in c["tags"]]
    if games:
        outputs["GAMES.md"] = catalogue(games, games=True)
    # Keep the landing pages in step with the catalogue, even before JS runs.
    count = str(len(cards))
    front = (root / "README.md").read_text(encoding="utf-8")
    buttons, tiles = covers(cards)
    front = re.sub(r"<!-- family covers -->.*?<!-- end family covers -->",
                   lambda _: "<!-- family covers -->\n" + tiles + "<!-- end family covers -->", front, flags=re.S)
    front = re.sub(r"Browse all [0-9,]+ styles", f"Browse all {count} styles", front)
    outputs["README.md"] = re.sub(r"[0-9,]+ art directions", f"{count} art directions", front)
    page = (root / "index.html").read_text(encoding="utf-8")
    page = re.sub(r"<!-- family covers -->.*?<!-- end family covers -->",
                  lambda _: "<!-- family covers -->\n" + buttons + "\n          <!-- end family covers -->", page, flags=re.S)
    page = re.sub(r'(?<=id="ways">)[0-9,]+', count, page)
    outputs["index.html"] = re.sub(r'(?<=id="size">)[0-9,]+', f"{len(cards) * len(scenes):,}", page)
    for name, body in outputs.items():
        dest = root / name
        content = body.rstrip() + "\n"
        if args.check:
            if not dest.is_file() or dest.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with python3 tools/build.py")
        else:
            dest.parent.mkdir(exist_ok=True)
            dest.write_text(content, encoding="utf-8")
    print(f"{len(cards)} styles, {len(scenes) * len(cards)} studies.")


if __name__ == "__main__":
    main()
