"""Refresh the static browser index and GitHub pages from the individual cards."""
from pathlib import Path
import argparse
import json
import re
from collections import defaultdict

root = Path(__file__).resolve().parents[1]
scenes = ("egret", "traveller", "parade", "whale", "bread")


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
        family = (labels["looks"] or [c["medium"]])[0]
        groups[(labels["chapter"] if games else "") or family].append(c)
    title = "Video Games" if games else "Style Library"
    lines = ["# " + title, "", f"{len(cards)} directions · {len(cards) * len(scenes):,} original studies",
             "", "Choose an image to see the full set and its art direction. [How to work with an agent](AGENTS.md)", ""]
    if games:
        lines += ["[All styles](CATALOG.md) · [Home](README.md)", "",
                  "Browse by chapter or open the offline gallery to combine a look, a movement and a palette colour. Try the parade for rhythm, the whale for distance and the bread for texture.", ""]
    else:
        lines += ["Each style appears under its primary look. The offline gallery also finds secondary looks and lets you filter by collection, movement and colour.", ""]
        count = sum("Video Games" in c["tags"] for c in cards)
        if count:
            lines += [f"**[Video Games ({count})](GAMES.md)**", ""]
    link = lambda name: name.lower().replace(" ", "-")
    lines += [" · ".join(f"[{name} ({len(groups[name])})](#{link(name)})" for name in sorted(groups)), ""]
    for name in sorted(groups):
        lines += [f"## {name}", ""]
        items = groups[name]
        for start in range(0, len(items), 3):
            headings, pics = [], []
            for c in items[start:start + 3]:
                folder = "styles/" + c["id"]
                page = folder + "/README.md"
                headings.append(f"[{c['name']}]({page})")
                alt = c["studies"]["egret"]["alt"].replace("|", "·")
                pics.append(f"[![{alt}]({folder}/thumbs/egret.jpg)]({page})")
            while len(headings) < 3:
                headings.append(" ")
                pics.append(" ")
            lines += table(headings, pics) + [""]
        lines += [f"[Back to the top](#{link(title)})", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated pages without writing changes")
    args = parser.parse_args()
    cards = sorted((read(p) for p in (root / "styles").glob("*/style.json")), key=lambda c: c["name"].casefold())
    if not cards:
        raise SystemExit("No cards found.")
    categories = json.loads((root / "gallery/categories.json").read_text(encoding="utf-8"))
    for card in cards:
        card["browse"] = categories.get(card["id"], dict(looks=[], movement="", colours=[], collection="", chapter=""))
    outputs = {"styles/" + c["id"] + "/README.md": details(c) for c in cards}
    # A local script also works when the gallery is opened directly from disk.
    data = json.dumps(cards, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    outputs["gallery/data.js"] = "const catalogue = " + data + ";"
    outputs["CATALOG.md"] = catalogue(cards)
    games = [c for c in cards if "Video Games" in c["tags"]]
    if games:
        outputs["GAMES.md"] = catalogue(games, games=True)
    # Keep the landing pages in step with the catalogue, even before JS runs.
    count = str(len(cards))
    front = (root / "README.md").read_text(encoding="utf-8")
    front = re.sub(r"　·　\[Video Games \([0-9,]+\)\]\(GAMES.md\)", "", front)
    if games:
        front = front.replace("](CATALOG.md)　", f"](CATALOG.md)　·　[Video Games ({len(games)})](GAMES.md)　", 1)
    front = re.sub(r"Browse all [0-9,]+ styles", f"Browse all {count} styles", front)
    outputs["README.md"] = re.sub(r"[0-9,]+ art directions", f"{count} art directions", front)
    page = (root / "index.html").read_text(encoding="utf-8")
    page = re.sub(r'(?<=id="ways">)[0-9,]+', count, page)
    outputs["index.html"] = re.sub(r'(?<=id="size">)[0-9,]+', f"{len(cards) * len(scenes):,}", page)
    for name, body in outputs.items():
        dest = root / name
        content = body.rstrip() + "\n"
        if args.check:
            if not dest.is_file() or dest.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with python3 tools/build.py")
        else:
            dest.write_text(content, encoding="utf-8")
    print(f"{len(cards)} styles, {len(scenes) * len(cards)} studies.")


if __name__ == "__main__":
    main()
