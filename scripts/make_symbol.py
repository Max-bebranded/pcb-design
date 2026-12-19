"""Build a KiCad symbol from a checked card. Only for parts missing from the official libraries.

  make_symbol.py library/parts/x/Y.yaml        writes library/kicad/OpenParts.kicad_symdir/<MPN>.kicad_sym
"""
import argparse, sys
from pathlib import Path
from check_part import OWN, check, file_name, load

TYPES = {"power-in": "power_in", "ground": "power_in", "power-out": "power_out", "input": "input", "output": "output",
         "bidirectional": "bidirectional", "open-drain": "open_collector", "analog": "passive", "passive": "passive",
         "no-connect": "no_connect"}
SIDE = {"power-in": "top", "ground": "bottom", "input": "left", "analog": "left", "passive": "left"}  # others: right
GRID, PIN = 2.54, 2.54


def quote(text):
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def symbol(card, reference="U"):
    """Supplies on top, grounds at the bottom, inputs left, the rest right; pins on the 2.54 mm grid."""
    sides = {"left": [], "right": [], "top": [], "bottom": []}
    for pin in card["pins"]:
        sides[SIDE.get(pin["type"], "right")].append(pin)
    longest = max(len(p["name"]) for p in card["pins"])
    half_w = GRID * max(3, -(-longest * 1.0 // 2), (max(len(sides["top"]), len(sides["bottom"])) + 1) // 2 + 1)
    half_h = GRID * ((max(len(sides["left"]), len(sides["right"])) + 1) // 2 + 1)
    font = "(effects (font (size 1.27 1.27)))"
    out = []
    for side, pins in sides.items():
        for i, pin in enumerate(pins):
            shift = GRID * (i - (len(pins) - 1) // 2)
            x, y, angle = {"left": (-half_w - PIN, -shift, 0), "right": (half_w + PIN, -shift, 180),
                           "top": (shift, half_h + PIN, 270), "bottom": (shift, -half_h - PIN, 90)}[side]
            out.append(f'(pin {TYPES[pin["type"]]} line (at {x:g} {y:g} {angle}) (length {PIN:g}) '
                       f'(name {quote(pin["name"])} {font}) (number {quote(pin["number"])} {font}))')
    name = card["mpn"]
    footprint = card.get("kicad", {}).get("footprint", "")
    prop = lambda k, v, y, hide="": f"(property {quote(k)} {quote(v)} (at {half_w + GRID:g} {y:g} 0){hide} (effects (font (size 1.27 1.27)) (justify left)))"
    body = "\n    ".join([
        prop("Reference", reference, half_h + 2 * GRID), prop("Value", name, half_h + GRID),
        prop("Footprint", footprint, 0, " (hide yes)"), prop("Datasheet", card["datasheet"]["url"], 0, " (hide yes)"),
        prop("Description", card["description"], 0, " (hide yes)"), prop("Manufacturer", card["manufacturer"], 0, " (hide yes)"),
        f'(symbol {quote(name + "_0_1")} (rectangle (start {-half_w:g} {half_h:g}) (end {half_w:g} {-half_h:g}) '
        f"(stroke (width 0.254) (type default)) (fill (type background))))",
        f'(symbol {quote(name + "_1_1")}\n      ' + "\n      ".join(out) + ")"])
    return (f'(kicad_symbol_lib (version 20251024) (generator "open-parts")\n'
            f"  (symbol {quote(name)} (exclude_from_sim no) (in_bom yes) (on_board yes)\n    {body}))\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("card", type=Path)
    p.add_argument("--reference", default="U", help="U, J, D, Q, K...")
    a = p.parse_args()
    card = load(a.card)
    errors = check(card)
    if errors:
        sys.exit("Fix the card first:\n" + "\n".join(errors))
    out = OWN / "OpenParts.kicad_symdir" / (file_name(card["mpn"]) + ".kicad_sym")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(symbol(card, a.reference), encoding="utf8")
    print(f"{out}\nkicad.symbol: OpenParts:{file_name(card['mpn'])}\nNow run check_part.py --kicad and look at the drawing.")
