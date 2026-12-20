"""Exercise the CLI, browser index and illustrated catalogue using the shipped cards."""

import json
import re
import runpy
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def browser_data():
    lines = (ROOT / "gallery/data.js").read_text(encoding="utf-8").splitlines()
    return [json.loads(line.removeprefix(f"const {name} = ").removesuffix(";"))
            for line, name in zip(lines, ("catalogue", "techniqueIndex"))]


class LibraryTests(unittest.TestCase):
    def cli(self, *args, status=0):
        run = subprocess.run(
            [sys.executable, "-B", str(ROOT / "library.py"), *args],
            cwd=ROOT / "tests", capture_output=True, encoding="utf-8"
        )
        self.assertEqual(run.returncode, status, run.stderr)
        if status:
            self.assertEqual(run.stdout, "")
            self.assertNotIn("Traceback", run.stderr)
            return run.stderr
        return run.stdout

    def test_inventory_and_studies(self):
        cards = json.loads(self.cli("list", "--json"))
        self.assertTrue(cards)
        self.assertEqual([c["id"] for c in cards], sorted(p.parent.name for p in (ROOT / "styles").glob("*/style.json")))
        for item in cards:
            with self.subTest(style=item["id"]):
                folder = ROOT / "styles" / item["id"]
                card = json.loads((folder / "style.json").read_text(encoding="utf-8"))
                self.assertEqual(item["version"], card["version"])
                self.assertEqual(set(card["studies"]), {"egret", "traveller", "parade", "whale", "bread"})
                for study in card["studies"].values():
                    self.assertTrue(study["alt"].strip())
                    self.assertTrue((folder / study["file"]).is_file())

    def test_filters_can_be_combined(self):
        labels = json.loads((ROOT / "gallery/categories.json").read_text(encoding="utf-8"))
        results = json.loads(self.cli("list", "--collection", "Video Games", "--look", "ink",
                                      "--movement", "flow", "--json"))
        expected = {k for k, v in labels.items() if v["collection"] == "Video Games"
                    and "Ink and pencil" in v["looks"] and v["movement"] == "Flow and glide"}
        self.assertIn("soot-eddy", expected)
        self.assertEqual(expected, {r["id"] for r in results})
        for result in results:
            self.assertEqual(result["browse"], labels[result["id"]])
        blue = json.loads(self.cli("list", "--colour", "blue", "--json"))
        self.assertEqual({k for k, v in labels.items() if "Blue" in v["colours"]},
                         {r["id"] for r in blue})
        pixels = json.loads(self.cli("list", "--chapter", "Pixels", "--json"))
        self.assertIn("lantern-depth", {r["id"] for r in pixels})
        self.assertTrue(all(r["browse"]["chapter"] == "Pixels" for r in pixels))

    def test_technique_matches_within_the_requested_family(self):
        labels = json.loads((ROOT / "gallery/categories.json").read_text(encoding="utf-8"))
        expected = {slug for slug, record in labels.items()
                    if record.get("techniques", {}).get("Paint and wash") == "Watercolour"}
        self.assertIn("sunlit-storybook", expected)
        for spelling in ("Watercolour", "watercolor"):
            matches = json.loads(self.cli("list", "--look", "paint", "--technique", spelling, "--json"))
            self.assertEqual({c["id"] for c in matches}, expected)
        self.assertEqual(json.loads(self.cli("list", "--look", "ink", "--technique", "Watercolour", "--json")), [])

    def test_family_index(self):
        labels = json.loads((ROOT / "gallery/categories.json").read_text(encoding="utf-8"))
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        catalogue = (ROOT / "CATALOG.md").read_text(encoding="utf-8")
        home = (ROOT / "README.md").read_text(encoding="utf-8")
        covers = re.findall(r'data-look="([^"]+)" data-cover="([\w-]+)".*?<small>(\d+)</small>', html)
        families = {name for card in labels.values() for name in card["looks"]}
        self.assertTrue(families)
        self.assertEqual(len(covers), len(families))
        self.assertEqual({name for name, _, _ in covers}, families)
        for name, cover, count in covers:
            with self.subTest(family=name):
                matches = {k for k, card in labels.items() if name in card["looks"]}
                primary = {k for k in matches if labels[k]["looks"][0] == name}
                self.assertIn(cover, matches)
                self.assertEqual(int(count), len(matches))
                page = "families/" + name.lower().replace(" ", "-") + ".md"
                if (ROOT / page).exists():
                    self.assertIn(f"({count})]({page})", home)
                    self.assertIn(f"styles/{cover}/thumbs/egret.jpg)]({page})", home)
                if primary:
                    section = catalogue.split("## " + name + "\n", 1)[1].split("\n## ", 1)[0]
                    self.assertEqual(set(re.findall(r"styles/([\w-]+)/README\.md", section)), primary)
                    if (ROOT / page).exists():
                        self.assertIn(f"]({page})", section)
                    else:
                        self.assertIn("CATALOG.md#" + name.lower().replace(" ", "-"), home)

    def test_technique_pages_and_browser_agree(self):
        cards, index = browser_data()
        labels = json.loads((ROOT / "gallery/categories.json").read_text(encoding="utf-8"))
        self.assertEqual(index, json.loads((ROOT / "gallery/techniques.json").read_text(encoding="utf-8")))
        self.assertEqual({c["id"]: c["browse"] for c in cards}, labels)
        for family, entries in index.items():
            slug = family.lower().replace(" ", "-")
            page = (ROOT / "families" / f"{slug}.md").read_text(encoding="utf-8")
            members = {k for k, card in labels.items() if family in card["looks"]}
            self.assertIn(f"**{len(entries)} techniques** · **{len(members)} styles**", page)
            self.assertIn("(../README.md#style-families)", page)
            self.assertIn(f"[Back to techniques](#{slug})", page)
            covers, body = page.split("\n## ", 1)
            thumbs = re.findall(r"\(\.\./styles/([\w-]+)/thumbs/egret\.jpg\)", body)
            self.assertCountEqual(thumbs, members)
            for entry in entries:
                name = entry["name"]
                with self.subTest(family=family, technique=name):
                    expected = {k for k in members if labels[k].get("techniques", {}).get(family) == name}
                    anchor = "#" + name.lower().replace(" ", "-")
                    self.assertIn(entry["cover"], expected)
                    self.assertIn(f"[{name} ({len(expected)})]({anchor})", covers)
                    self.assertIn(f"../styles/{entry['cover']}/thumbs/egret.jpg)]({anchor})", covers)
                    section = page.split("## " + name + "\n", 1)[1].split("\n## ", 1)[0]
                    self.assertIn(entry["note"], section)
                    for style in expected:
                        path = f"../styles/{style}"
                        self.assertIn(f"({path}/thumbs/egret.jpg)]({path}/README.md)", section)

    def test_unassigned_and_unknown_techniques(self):
        cards, index = browser_data()
        pages = runpy.run_path(str(ROOT / "tools/build.py"))["technique_pages"]
        pending = dict(cards[0], id="pending", browse={"looks": ["Paint and wash"]})
        page = pages(cards + [pending], index)["families/paint-and-wash.md"]
        self.assertIn("../styles/pending/README.md", page.split("## More styles\n")[1])
        pending["browse"]["techniques"] = {"Paint and wash": "Pencil drawing"}
        with self.assertRaisesRegex(ValueError, "Unknown technique"):
            pages(cards + [pending], index)

    def test_search(self):
        matches = self.cli("list", "Ink", "MONOCHROME")
        self.assertIn("black-and-bone@", matches)
        self.assertNotIn("air-knots@", matches)
        self.assertEqual(self.cli("list", "watercolor"), self.cli("list", "watercolour"))
        self.assertEqual(json.loads(self.cli("list", "zzzzzzzz", "--json")), [])

    def test_show_uses_repository_paths(self):
        card = json.loads(self.cli("show", "black-and-bone"))
        ref = f"{card['id']}@{card['version']}"
        self.assertEqual(card, json.loads(self.cli("show", ref)))
        for study in card["studies"].values():
            path = study["file"]
            self.assertTrue(path.startswith("styles/black-and-bone/"))
            self.assertTrue((ROOT / path).is_file())

    def test_brief_keeps_visual_and_movement_roles_separate(self):
        look = json.loads(self.cli("show", "painted-double"))
        motion = json.loads(self.cli("show", "wax-interval"))
        solo = self.cli("brief", look["id"])
        mix = self.cli("brief", look["id"], "--motion", motion["id"])
        for card in (look, motion):
            self.assertIn(f"{card['id']}@{card['version']}", mix)
        self.assertIn(look["motion"]["timing"], solo)
        self.assertNotIn(look["motion"]["timing"], mix)
        self.assertIn(motion["motion"]["timing"], mix)
        self.assertNotIn(motion["look"]["colour"], mix)
        for text in (solo, mix):
            self.assertIn(look["look"]["colour"], text)
            self.assertIn(look["avoid"][0], text)
            self.assertIn(look["test"], text)
            for study in look["studies"].values():
                self.assertNotIn(study["alt"], text)

    def test_rejects_stale_pins_and_bad_ids(self):
        for args in [("show", "black-and-bone@v000"),
                     ("brief", "painted-double", "--motion", "wax-interval@v000")]:
            self.assertIn("unavailable", self.cli(*args, status=2))
        self.assertIn("black-and-bone", self.cli("show", "black-and-bon", status=2))
        self.assertIn("Expected a style ID", self.cli("show", "../invalid", status=2))


if __name__ == "__main__":
    unittest.main()
