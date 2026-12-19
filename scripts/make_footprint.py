"""Build a KiCad footprint from the land pattern of a datasheet. Only for packages missing from the official libraries.

  make_footprint.py library/kicad/sources/<name>.yaml       format: templates/footprint.yaml
"""
import argparse, sys
from pathlib import Path
from check_part import OWN, load


def place(spec):
    """Every pad as dict(n, x, y, w, h, drill, shape, paste). Top view, mm, y grows downwards as in KiCad."""
    pads = []
    for row in spec["rows"]:
        for i, n in enumerate(row["pads"]):
            x, y = (row["start"][k] + i * row.get("step", [0, 0])[k] for k in (0, 1))
            pads.append(dict(n=str(n), x=round(x, 4), y=round(y, 4), w=row["size"][0], h=row["size"][1], drill=row.get("drill"),
                             shape=row.get("shape", "roundrect"), paste=row.get("paste_grid")))
    return pads


def gap(a, b):
    dx = abs(a["x"] - b["x"]) - (a["w"] + b["w"]) / 2
    dy = abs(a["y"] - b["y"]) - (a["h"] + b["h"]) / 2
    return max(dx, dy)


def problems(spec, pads, min_gap=0.1):
    out = [f"missing: {f}" for f in ("name", "description", "body") if not spec.get(f)]
    source = spec.get("source") or {}
    out += [f"missing: source.{f}" for f in ("url", "sha256", "page") if not source.get(f)]
    for i, a in enumerate(pads):
        if min(a["w"], a["h"]) <= 0 or (a["drill"] and a["drill"] >= min(a["w"], a["h"])):
            out.append(f"pad {a['n']}: impossible size")
        out += [f"pads {a['n']} and {b['n']}: {gap(a, b):.3f} mm apart, less than {min_gap}"
                for b in pads[i + 1:] if a["n"] != b["n"] and gap(a, b) < min_gap]
    return out


def silk(body, pads, width=0.12, clear=0.2):
    """Body outline, cut wherever a pad comes near."""
    hx, hy = body[0] / 2 + width / 2, body[1] / 2 + width / 2
    margin, lines = clear + width / 2, []
    for axis, fixed, half in (("h", -hy, hx), ("h", hy, hx), ("v", -hx, hy), ("v", hx, hy)):
        along, across, size, thick = ("x", "y", "w", "h") if axis == "h" else ("y", "x", "h", "w")
        cuts = sorted((p[along] - p[size] / 2 - margin, p[along] + p[size] / 2 + margin)
                      for p in pads if abs(p[across] - fixed) < p[thick] / 2 + margin)
        at = -half
        for lo, hi in cuts + [(half, half)]:
            if lo - at > 0.2:
                end = min(lo, half)
                lines.append((at, fixed, end, fixed) if axis == "h" else (fixed, at, fixed, end))
            at = max(at, hi)
    return lines


def footprint(spec):
    pads, (bx, by) = place(spec), spec["body"]
    through = any(p["drill"] for p in pads)
    q = lambda s: '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'
    line = lambda a, b, c, d, layer, w: f'(fp_line (start {a:g} {b:g}) (end {c:g} {d:g}) (stroke (width {w:g}) (type solid)) (layer "{layer}"))'
    rect = lambda x, y, layer, w: f'(fp_rect (start {-x:g} {-y:g}) (end {x:g} {y:g}) (stroke (width {w:g}) (type solid)) (fill no) (layer "{layer}"))'
    cx = max([bx / 2] + [abs(p["x"]) + p["w"] / 2 for p in pads]) + 0.25
    cy = max([by / 2] + [abs(p["y"]) + p["h"] / 2 for p in pads]) + 0.25
    cx, cy = (round(-(-v // 0.01) * 0.01, 2) for v in (cx, cy))
    text = lambda kind, value, y, layer: (f'(property "{kind}" {q(value)} (at 0 {y:g} 0) (layer "{layer}") '
                                          "(effects (font (size 1 1) (thickness 0.15))))")
    src = spec["source"]
    out = [text("Reference", "REF**", -cy - 1, "F.SilkS"), text("Value", spec["name"], cy + 1, "F.Fab"),
           f'(attr {"through_hole" if through else "smd"})', rect(cx, cy, "F.CrtYd", 0.05), rect(bx / 2, by / 2, "F.Fab", 0.1)]
    out += [line(*l, "F.SilkS", 0.12) for l in silk(spec["body"], pads)]
    first = pads[0]  # dot beside pad 1, outside the courtyard
    left = abs(first["x"]) * cy >= abs(first["y"]) * cx
    dx, dy = ((-cx - 0.3 if first["x"] <= 0 else cx + 0.3), first["y"]) if left else (first["x"], (-cy - 0.3 if first["y"] <= 0 else cy + 0.3))
    out.append(f'(fp_circle (center {dx:g} {dy:g}) (end {dx + 0.1:g} {dy:g}) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))')
    for p in pads:
        ratio = min(0.25, 0.25 / min(p["w"], p["h"]))
        extra = f" (roundrect_rratio {ratio:.3g})" if p["shape"] == "roundrect" else ""
        where = f'(at {p["x"]:g} {p["y"]:g}) (size {p["w"]:g} {p["h"]:g})'
        if p["drill"]:
            out.append(f'(pad {q(p["n"])} thru_hole {p["shape"]} {where} (drill {p["drill"]:g}) (layers "*.Cu" "*.Mask"){extra})')
        elif p["paste"]:  # large thermal pad: several small paste openings
            nx, ny, cover = p["paste"]
            out.append(f'(pad {q(p["n"])} smd {p["shape"]} {where} (property pad_prop_heatsink) (layers "F.Cu" "F.Mask"){extra})')
            w, h = (p["w"] / nx * cover ** 0.5, p["h"] / ny * cover ** 0.5)
            out += [f'(pad "" smd roundrect (at {p["x"] + p["w"] * ((i + 0.5) / nx - 0.5):g} {p["y"] + p["h"] * ((j + 0.5) / ny - 0.5):g}) '
                    f'(size {w:.3g} {h:.3g}) (layers "F.Paste") (roundrect_rratio 0.2))' for i in range(nx) for j in range(ny)]
        else:
            out.append(f'(pad {q(p["n"])} smd {p["shape"]} {where} (layers "F.Cu" "F.Mask" "F.Paste"){extra})')
    descr = f'{spec["description"]} ({src["url"]}, page {src["page"]})'
    return f'(footprint {q(spec["name"])} (version 20260206) (generator "open-parts") (layer "F.Cu")\n  (descr {q(descr)})\n  ' + "\n  ".join(out) + ")\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("spec", type=Path)
    a = p.parse_args()
    spec = load(a.spec)
    errors = problems(spec, place(spec))
    if errors:
        sys.exit("\n".join(errors))
    out = OWN / "OpenParts.pretty" / f"{spec['name']}.kicad_mod"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(footprint(spec), encoding="utf8")
    print(f"{out}\nkicad.footprint: OpenParts:{spec['name']}\nNow compare it with the drawing: print at 1:1 if in doubt.")
