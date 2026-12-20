#!/usr/bin/env python3
"""Browse the local style library and prepare art direction for a new subject."""

import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent
STYLES = ROOT / "styles"


def read(path):
    card = json.loads(path.read_text(encoding="utf-8"))
    if card["id"] != path.parent.name:
        raise ValueError(f"Folder and style ID disagree in {path.relative_to(ROOT)}.")
    return card


def pin(card):
    return f"{card['id']}@{card['version']}"


def resolve(ref):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*(?:@v[0-9]{3})?", ref):
        raise ValueError(f"Expected a style ID or ID@vNNN, got {ref!r}.")
    slug, _, version = ref.partition("@")
    path = STYLES / slug / "style.json"
    if not path.is_file():
        ids = sorted(p.parent.name for p in STYLES.glob("*/style.json"))
        match = difflib.get_close_matches(slug, ids, n=1)
        hint = f"Did you mean {match[0]}?" if match else "Use list to find a style ID."
        raise ValueError(f"Unknown style {slug!r}. {hint}")
    card = read(path)
    if version and version != card["version"]:
        raise ValueError(f"{ref} is unavailable. This library contains {pin(card)}.")
    return card


def normalize(text):
    chars = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in chars if not unicodedata.combining(c)).replace("colour", "color")


def add_filters(parser):
    for field in ("look", "technique", "movement", "colour", "collection", "chapter"):
        parser.add_argument("--" + field, help="Match a " + field + " label, e.g. a word in its name.")


def matches_categories(data, args):
    def contains(needle, label):
        def tokens(value):
            return set(re.findall(r"\w+", value.casefold().replace("watercolor", "watercolour")))
        return tokens(needle) <= tokens(label)
    technique = getattr(args, "technique", None)
    if technique:
        family = getattr(args, "look", None)
        if not any((not family or contains(family, parent)) and contains(technique, name)
                   for parent, name in data.get("techniques", {}).items()):
            return False
    for key, field in (("looks", "look"), ("movement", "movement"), ("colours", "colour"),
                       ("collection", "collection"), ("chapter", "chapter")):
        value = getattr(args, field, None)
        if value:
            labels = data.get(key, [])
            if isinstance(labels, str):
                labels = [labels]
            if not any(contains(value, label) for label in labels):
                return False
    return True
INDEX = json.loads((ROOT / "gallery/categories.json").read_text(encoding="utf-8"))


def search(query, args=None):
    # Match the start of each word so "ink" finds "inked" but skips "blink".
    terms = [re.compile(r"(?<!\w)" + re.escape(t)) for t in normalize(query).split()]
    for path in sorted(STYLES.glob("*/style.json")):
        card = read(path)
        labels = INDEX.get(card["id"], {})
        if not matches_categories(labels, args):
            continue
        words = normalize(" ".join([
            json.dumps(list(labels.values())),
            pin(card), card["name"], card["medium"], card["family"],
            *card["tags"], card["tagline"], card["suitable"],
        ]))
        if all(term.search(words) for term in terms):
            summary = {k: card[k] for k in ("id", "version", "name", "medium", "family", "tagline")}
            yield dict(summary, browse=labels)


def show(card):
    """Make each image path usable from the root of a checkout."""
    folder = Path("styles") / card["id"]
    studies = {k: dict(v, file=(folder / v["file"]).as_posix()) for k, v in card["studies"].items()}
    print(json.dumps(dict(card, studies=studies), ensure_ascii=False, indent=2))


def brief(look, motion):
    lines = [
        "Apply these directions to my own subject. Keep the examples' characters, props and staging out of the new scene.",
        "",
        f"Look — {look['name']} ({pin(look)})",
        "Suggested palette — " + ", ".join(f"{p['name']} {p['hex']}" for p in look["palette"]),
    ]
    lines.extend(f"{k.title()} — {v}" for k, v in look["look"].items())
    lines.extend(["", f"Proposed movement — {motion['name']} ({pin(motion)})"])
    lines.extend(f"{k.title()} — {v}" for k, v in motion["motion"].items())
    if pin(look) != pin(motion):
        lines.append("Borrow only the action, camera and rhythm from the second style. "
                     "Use the first style's materials and palette throughout.")
    lines.extend(["", "Avoid"])
    lines.extend(f"- {item}" for item in look["avoid"])
    lines.extend(["", "Style check — " + look["test"],
                  "Compare the widest view and a close detail. Keep edges, shading, colour accents and texture consistent."])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="Find styles matching every search term.")
    add_filters(listing)
    listing.add_argument("terms", nargs="*", help="Words in the name, tags, medium or direction.")
    listing.add_argument("--json", action="store_true", help="Return a JSON array of summaries.")
    for name, help_text in [("show", "Print a JSON card with repository-relative image paths."),
                            ("brief", "Write a reusable direction for a new scene.")]:
        cmd = commands.add_parser(name, help=help_text, description=help_text)
        cmd.add_argument("style", metavar="ID[@vNNN]", help="Style ID, optionally pinned to a version.")
        if name == "brief":
            cmd.add_argument("--motion", metavar="ID[@vNNN]", help="Take movement from a second style.")

    args = parser.parse_args()
    try:
        if args.command == "list":
            results = list(search(" ".join(args.terms), args))
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                for card in results:
                    print(pin(card), card["name"], card["medium"], card["family"], sep="\t")
        elif args.command == "show":
            show(resolve(args.style))
        else:
            card = resolve(args.style)
            print(brief(card, resolve(args.motion) if args.motion else card))
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
