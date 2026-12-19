"""Check component cards: schema, sources, and pinout against the official KiCad libraries.

  check_part.py                      every card of the library
  check_part.py card.yaml --kicad    one card, compared with KiCad (downloads the pinned version)
  check_part.py card.yaml --symbol f.kicad_sym --name X --footprint f.kicad_mod    local files
"""
import argparse, json, re, sys, urllib.request
from pathlib import Path
from urllib.parse import quote, urlparse
import yaml
from jsonschema import Draft202012Validator
from common import ROOT

PARTS = ROOT / "library/parts"
OWN = ROOT / "library/kicad"  # our own symbols and footprints, library name "OpenParts"
SCHEMA = Draft202012Validator(json.loads((ROOT / "schema/part.schema.json").read_text(encoding="utf8")))
GITLAB = "https://gitlab.com/kicad/libraries"


def load(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf8")) or {}


MAKERS = load(ROOT / "library/manufacturers.yaml")


def parse(text):
    """S-expression KiCad -> listes imbriquées."""
    stack = [[]]
    for quoted, paren, atom in re.findall(r'"((?:\\.|[^"\\])*)"|([()])|([^\s()"]+)', text):
        if paren == "(":
            stack.append([])
        elif paren == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(atom or quoted)
    return stack[0][0]


def walk(node, tag):
    if isinstance(node, list):
        if node and node[0] == tag:
            yield node
        for child in node:
            yield from walk(child, tag)


def symbol_pins(path, name):
    lib = parse(Path(path).read_text(encoding="utf8"))
    symbols = {n[1]: n for n in lib if isinstance(n, list) and n[0] == "symbol"}
    if name not in symbols:
        raise ValueError(f"symbol {name} not found in {path}")
    node = symbols[name]
    parent = next((c[1] for c in node if isinstance(c, list) and c[0] == "extends"), None)
    if parent:
        return symbol_pins(path, parent)
    return {next(walk(pin, "number"))[1]: next(walk(pin, "name"))[1] for pin in walk(node, "pin")}


def footprint_pads(path):
    pads = walk(parse(Path(path).read_text(encoding="utf8")), "pad")
    return {pad[1] for pad in pads if pad[1]}


def official(card):
    """Pins and pads from the official KiCad libraries, at the version named by the card, or from our own."""
    k = card["kicad"]

    def get(project, path):
        if path.startswith("OpenParts."):
            return OWN / path
        cache = ROOT / ".cache/kicad" / k["libraries"] / path
        if not cache.exists():
            url = f"{GITLAB}/{project}/-/raw/{k['libraries']}/{quote(path)}"
            data = urllib.request.urlopen(url, timeout=60).read()
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(data)
        return cache

    lib, name = k["symbol"].split(":")
    while True:
        path = get("kicad-symbols", f"{lib}.kicad_symdir/{name}.kicad_sym")
        parent = next(walk(parse(path.read_text(encoding="utf8")), "extends"), None)
        if not parent:
            break
        name = parent[1]
    flib, fname = k["footprint"].split(":")
    return symbol_pins(path, name), footprint_pads(get("kicad-footprints", f"{flib}.pretty/{fname}.kicad_mod"))


def check(card, symbol=None, footprint=None):
    errors = [f"{'.'.join(map(str, e.absolute_path)) or 'card'}: {e.message}" for e in SCHEMA.iter_errors(card)]
    if errors:
        return errors
    maker, sheet = MAKERS.get(card["manufacturer"]), card["datasheet"]
    if not maker:
        errors.append(f"manufacturer {card['manufacturer']!r} missing from library/manufacturers.yaml")
    else:
        host = urlparse(sheet["url"]).hostname or ""
        if not any(host == d or host.endswith("." + d) for d in maker["domains"]):
            errors.append(f"datasheet must come from the manufacturer, not {host}")
    cited = [("package", card["package"])] + [(g, x) for g in ("limits", "pins", "external_parts", "layout_rules") for x in card.get(g, [])]
    for group, item in cited:
        if item["page"] > sheet["pages"]:
            errors.append(f"{group}: page {item['page']} is beyond the datasheet ({sheet['pages']} pages)")
    for x in card["limits"]:
        numbers = [x[f] for f in ("min", "typ", "max") if isinstance(x.get(f), (int, float))]
        if numbers != sorted(numbers):
            errors.append(f"limit {x['name']}: min, typ and max are out of order")
    if card["status"] != "extracted":
        for f in ("errata", "lifecycle", "kicad"):
            if f not in card:
                errors.append(f"{card['status']}: {f} is required")
        if not any(r["by"] != card["extracted_by"] for r in card.get("reviews", [])):
            errors.append(f"{card['status']}: needs a review by someone other than {card['extracted_by']}")
    if card["status"] == "tested" and not card.get("tested_on"):
        errors.append("tested: tested_on is required")
    numbers = [p["number"] for p in card["pins"]]
    for n in sorted({n for n in numbers if numbers.count(n) > 1}):
        errors.append(f"pin {n} listed twice")
    aliases = card.get("kicad", {}).get("pin_aliases", {})
    pins = {p["number"]: aliases.get(p["number"], p["name"]) for p in card["pins"]}

    def compare(other, label):
        for n in sorted(set(pins) - set(other)):
            errors.append(f"pin {n} missing from the {label}")
        for n in sorted(set(other) - set(pins)):
            errors.append(f"pin {n} only in the {label}")

    if symbol is not None:
        compare(symbol, "symbol")
        norm = lambda s: re.sub(r"[\s~{}]", "", s).upper()
        for n in sorted(set(pins) & set(symbol)):
            if norm(pins[n]) != norm(symbol[n]):
                errors.append(f"pin {n}: card says {pins[n]!r}, symbol says {symbol[n]!r}")
    if footprint is not None:
        compare(footprint, "footprint")
    return errors


def file_name(mpn):
    return re.sub(r"[^A-Za-z0-9._+-]", "_", str(mpn))


def card_path(maker, mpn):
    return PARTS / str(maker) / f"{file_name(mpn)}.yaml"


def misplaced(path, card):
    expected = card_path(card.get("manufacturer"), card.get("mpn"))
    return [] if Path(path).resolve() == expected.resolve() else [f"file should be {expected.relative_to(ROOT)}"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cards", nargs="*", type=Path)
    p.add_argument("--kicad", action="store_true", help="compare with the official KiCad libraries")
    p.add_argument("--symbol")
    p.add_argument("--name", help="symbol name in the library file")
    p.add_argument("--footprint")
    a = p.parse_args()
    local = a.symbol or a.footprint
    if bool(a.symbol) != bool(a.name) or (local and (a.kicad or len(a.cards) != 1)):
        p.error("--symbol goes with --name; local files need exactly one card and no --kicad")
    failed = False
    cards = a.cards or sorted(PARTS.rglob("*.y*ml"))
    for path in cards:
        card = load(path)
        symbol = symbol_pins(a.symbol, a.name) if a.symbol else None
        pads = footprint_pads(a.footprint) if a.footprint else None
        errors = check(card)
        if not errors and a.kicad and "kicad" in card:
            symbol, pads = official(card)
        errors = errors or check(card, symbol, pads)
        if PARTS.resolve() in path.resolve().parents:
            errors += misplaced(path, card)
        failed |= bool(errors)
        skipped = [x for x, v in (("symbol", symbol), ("footprint", pads)) if v is None]
        print(f"{'FAIL' if errors else 'ok'}  {path.name}" + (f"  (not compared: {', '.join(skipped)})" if skipped else ""))
        for e in errors:
            print(f"      {e}")
    print(f"{len(cards)} card(s)")
    sys.exit(failed)
