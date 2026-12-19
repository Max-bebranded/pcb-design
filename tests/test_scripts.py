import copy, importlib.util, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from check_part import PARTS, check, footprint_pads, load, misplaced, symbol_pins
from fab import KICAD, apply, check as check_fab, eurocircuits
from line_check import classify
from make_footprint import footprint, place, problems, silk
from make_symbol import symbol
from new_part import draft
from trace_width import width_mm

CARD = dict(schema_version=1, mpn="X1", manufacturer="ti", description="d", category="ic-power",
            package=dict(name="SOT", page=1), status="extracted", extracted_by="a",
            datasheet=dict(url="https://www.ti.com/x.pdf", revision="A", sha256="0" * 64, pages=9),
            limits=[dict(name="vin", kind="absolute-max", max=5, unit="V", page=3)],
            pins=[dict(number="1", name="VIN", type="power-in", page=2), dict(number="2", name="GND", type="ground", page=2)])
SYM = '''(kicad_symbol_lib (symbol "X1" (symbol "X1_1_1"
 (pin power_in line (at 0 0 0) (name "VIN" (effects)) (number "1" (effects)))
 (pin power_in line (at 0 0 0) (name "GND" (effects)) (number "2" (effects)))))
 (symbol "X1B" (extends "X1")))'''
FP = '(footprint "F" (pad "1" smd rect) (pad "2" smd rect) (pad "" np_thru_hole circle))'
# Faux kicad-cli : échoue sur la commande nommée dans FAIL, et note ses appels.
FAKE = '''#!/bin/sh
echo "$*" >> "$LOG"
[ -n "$FAIL" ] && case "$*" in *"$FAIL"*) exit 5;; esac
exit 0
'''
FAB = {"name": "F", "source": "u", "checked": "d", "layers": 2, **dict.fromkeys(KICAD, 0.2)}


class Parts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        (self.d / "s").write_text(SYM)
        (self.d / "f").write_text(FP)

    def test_valid_and_inherited_symbol(self):
        for name in ("X1", "X1B"):
            self.assertEqual(check(CARD, symbol_pins(self.d / "s", name), footprint_pads(self.d / "f")), [])

    def test_swapped_pins(self):
        card = copy.deepcopy(CARD)
        card["pins"][0]["name"], card["pins"][1]["name"] = "GND", "VIN"
        self.assertEqual(len(check(card, symbol_pins(self.d / "s", "X1"))), 2)

    def broken(self, **changes):
        return check({**copy.deepcopy(CARD), **changes})

    def test_missing_page_duplicate_and_pad(self):
        self.assertTrue(self.broken(limits=[dict(name="vin", kind="absolute-max", max=5, unit="V")]))
        self.assertEqual(len(self.broken(pins=CARD["pins"] + [dict(number="1", name="EN", type="input", page=2)])), 1)
        self.assertEqual(len(check(CARD, footprint={"1", "2", "3"})), 1)

    def test_source_rules(self):
        sheet = CARD["datasheet"]
        self.assertTrue(self.broken(datasheet={**sheet, "url": "https://ti.com.example.org/x.pdf"}))
        self.assertTrue(self.broken(datasheet={**sheet, "pages": 2}))
        self.assertTrue(self.broken(manufacturer="unknown"))
        self.assertTrue(self.broken(limits=[dict(name="v", kind="recommended", min=5, max=3, unit="V", page=1)]))

    def test_review_needs_someone_else(self):
        done = dict(status="reviewed", errata=dict(checked="2026-01-01", result="none"), kicad=dict(symbol="A:B", footprint="A:B", libraries="10.0.9"),
                    lifecycle=dict(state="active", checked="2026-01-01", source="u"))
        review = lambda who: [dict(by=who, date="2026-01-01", scope="all")]
        self.assertEqual(self.broken(**done, reviews=review("b")), [])
        self.assertEqual(len(self.broken(**done, reviews=review("a"))), 1)
        self.assertTrue(self.broken(status="reviewed", reviews=review("b")))

    def test_empty_template_is_rejected(self):
        import yaml
        self.assertTrue(check(yaml.safe_load((ROOT / "templates/part.yaml").read_text())))


class Library(unittest.TestCase):
    def test_every_card_is_valid_and_in_place(self):
        paths = list(PARTS.rglob("*.yaml"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path.name):
                self.assertEqual(check(load(path)) + misplaced(path, load(path)), [])


MCP2 = importlib.util.find_spec("mcp") and importlib.util.find_spec("mcp.server.mcpserver")


@unittest.skipUnless(MCP2, "needs mcp 2.x")
class Server(unittest.TestCase):
    def test_over_stdio(self):
        import asyncio
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        async def talk():
            params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server/parts_server.py")])
            async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
                await s.initialize()
                call = lambda name, **args: s.call_tool(name, args)
                return [(await c).content[0].text for c in (
                    call("get_part", mpn="tlv75533pdbvr"), call("get_part", mpn="TLV75533PDRVR"),
                    call("search_parts", query="temperature i2c"), call("validate_card", card_yaml="mpn: X"))]

        exact, other_package, found, invalid = asyncio.run(talk())
        self.assertIn("NOT REVIEWED", exact)
        self.assertIn("No card", other_package)
        self.assertNotIn('"pins"', other_package)
        self.assertIn("TMP102AIDRLR", found)
        self.assertIn('"valid":false', invalid)


class Component(unittest.TestCase):
    spec = load(ROOT / "templates/footprint.yaml")

    def read(self, text, reader, *args):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "f"
            path.write_text(text)
            return reader(path, *args)

    def test_draft_is_filled_but_not_valid(self):
        import yaml
        card = yaml.safe_load(draft("A-1", "ti", "https://ti.com/x.pdf", "0" * 64, 12, "me"))
        self.assertEqual((card["mpn"], card["datasheet"]["pages"], card["extracted_by"]), ("A-1", 12, "me"))
        self.assertTrue(check(card))

    def test_symbol_matches_every_card(self):
        for path in PARTS.rglob("*.yaml"):
            card = load(path)
            pins = self.read(symbol(card), symbol_pins, card["mpn"])
            self.assertEqual(pins, {p["number"]: p["name"] for p in card["pins"]})

    def test_footprint_follows_the_drawing(self):
        pads = {p["n"]: (p["x"], p["y"]) for p in place(self.spec)}
        self.assertEqual((pads["1"], pads["3"], pads["4"], pads["5"]), ((-1.3, -0.95), (-1.3, 0.95), (1.3, 0.95), (1.3, -0.95)))
        self.assertEqual(problems(self.spec, place(self.spec)), [])
        self.assertEqual(self.read(footprint(self.spec), footprint_pads), {"1", "2", "3", "4", "5"})

    def test_overlap_and_missing_source_are_refused(self):
        bad = {**self.spec, "source": {}, "rows": [dict(pads=["1", "2"], start=[0, 0], step=[0, 0.6], size=[1, 0.6])]}
        self.assertEqual(len(problems(bad, place(bad))), 4)

    def test_silkscreen_stays_clear_of_pads(self):
        pads = place(self.spec)
        for x1, y1, x2, y2 in silk(self.spec["body"], pads):
            for p in pads:
                dx = max(min(x1, x2) - p["x"] - p["w"] / 2, p["x"] - p["w"] / 2 - max(x1, x2))
                dy = max(min(y1, y2) - p["y"] - p["h"] / 2, p["y"] - p["h"] / 2 - max(y1, y2))
                self.assertGreaterEqual(round(max(dx, dy), 6), 0.2)


class Width(unittest.TestCase):
    def test_reference(self):
        self.assertAlmostEqual(width_mm(1), 0.30, delta=0.02)
        self.assertGreater(width_mm(1, inner=True), width_mm(1))


class Line(unittest.TestCase):
    def test_thresholds(self):
        # 1 ns en stripline : seuils à 25 et 75 mm
        self.assertEqual([classify(x, 1) for x in (24, 26, 74, 76)],
                         ["courte", "à étudier", "à étudier", "longue"])


class Export(unittest.TestCase):
    def launch(self, fail="", fab=FAB, applied=True):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name)
        for ext in ("pro", "sch", "pcb"):
            (d / f"b.kicad_{ext}").touch()
        project = {}
        if applied:
            apply(project, FAB)
        (d / "b.kicad_pro").write_text(json.dumps(project))
        (d / "cli").write_text(FAKE)
        (d / "cli").chmod(0o755)
        (d / "fab.yaml").write_text(json.dumps(fab))
        log = d / "log"
        log.touch()
        env = {**os.environ, "KICAD_CLI": str(d / "cli"), "LOG": str(log), "FAIL": fail}
        r = subprocess.run([sys.executable, ROOT / "scripts/export.py", d / "b.kicad_pro", "--fab", d / "fab.yaml"],
                           env=env, capture_output=True, text=True)
        return r.returncode, log.read_text()

    def test_success(self):
        code, log = self.launch()
        self.assertEqual(code, 0)
        self.assertIn("export gerbers", log)
        self.assertIn("export ipcd356", log)

    def test_drc_failure_blocks_export(self):
        code, log = self.launch("pcb drc")
        self.assertNotEqual(code, 0)
        self.assertNotIn("export gerbers", log)

    def test_incomplete_fab_blocks_everything(self):
        code, log = self.launch(fab={"name": "F"})
        self.assertNotEqual(code, 0)
        self.assertEqual(log, "")

    def test_rules_not_applied_blocks_everything(self):
        code, log = self.launch(applied=False)
        self.assertNotEqual(code, 0)
        self.assertEqual(log, "")


class Fab(unittest.TestCase):
    def test_6c_uses_finished_hole(self):
        r = eurocircuits("6C")
        # pastille >= 0.25 fini + 0.10 surcote + 2 x 0.125 OAR
        self.assertEqual(r["min_via_diameter_mm"], 0.6)
        self.assertEqual(r["min_annular_ring_mm"], 0.175)
        self.assertEqual(r["min_edge_clearance_mm"], 0.25)

    def test_inner_layers(self):
        r = eurocircuits("8D", layers=4, copper=18)
        self.assertEqual((r["min_annular_ring_mm"], r["min_edge_clearance_mm"]), (0.175, 0.4))

    def test_impossible_choices(self):
        for args in (("8C",), ("6E", 2, 35, 2.4), ("2C",), ("6C", 3)):
            with self.assertRaises(ValueError):
                eurocircuits(*args)

    def test_apply_keeps_stricter_rules(self):
        fab = eurocircuits("6C")
        project = {"board": {"design_settings": {"rules": {"min_clearance": 0.5, "min_track_width": 0.1},
                                                 "rule_severities": {"clearance": "ignore"}}}, "autre": 1}
        self.assertTrue(check_fab(project, fab))
        apply(project, fab)
        rules = project["board"]["design_settings"]["rules"]
        self.assertEqual((rules["min_clearance"], rules["min_track_width"], project["autre"]), (0.5, 0.15, 1))
        self.assertEqual(check_fab(project, fab), [])


if __name__ == "__main__":
    unittest.main()
