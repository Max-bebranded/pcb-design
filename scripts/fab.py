"""Règles de fabrication.
make  : calcule les règles KiCad pour une classe Eurocircuits (ex. 6C)
apply : les inscrit dans un projet KiCad, sans jamais assouplir une règle plus stricte (KiCad fermé)
check : vérifie que le projet les respecte"""
import argparse, json, sys
from pathlib import Path
import yaml
from common import ROOT

KICAD = {
    "min_track_mm": "min_track_width",
    "min_clearance_mm": "min_clearance",
    "min_drill_mm": "min_through_hole_diameter",
    "min_annular_ring_mm": "min_via_annular_width",
    "min_via_diameter_mm": "min_via_diameter",
    "min_hole_to_hole_mm": "min_hole_to_hole",
    "min_hole_clearance_mm": "min_hole_clearance",
    "min_edge_clearance_mm": "min_copper_edge_clearance",
}
# Un contrôle réglé sur « ignorer » ou « avertissement » passerait inaperçu dans le DRC.
MUST_BE_ERROR = ("clearance", "shorting_items", "tracks_crossing", "unconnected_items", "track_width",
                 "annular_width", "drill_out_of_range", "via_diameter", "hole_to_hole", "hole_clearance",
                 "copper_edge_clearance")


def eurocircuits(cls, layers=2, copper=35, thickness=1.6, vcut=False):
    table = yaml.safe_load((ROOT / "library/fabs/eurocircuits.yaml").read_text(encoding="utf8"))
    try:
        pattern, drill, cu = table["pattern"][int(cls[:-1])], table["drill"][cls[-1].upper()], table["copper"][copper]
    except (KeyError, ValueError):
        raise ValueError(f"classe ou cuivre inconnu : {cls}, {copper} µm")
    if layers < 2 or layers % 2:
        raise ValueError("nombre de couches : 2, 4, 6…")
    if pattern["width"] < cu["width"] or pattern["gap"] < cu["gap"]:
        raise ValueError(f"classe {cls} trop fine pour un cuivre de base de {copper} µm")
    if thickness > drill["max_thickness"]:
        raise ValueError(f"perçage {cls[-1]} limité à {drill['max_thickness']} mm d'épaisseur")
    inner = layers > 2
    # Eurocircuits mesure depuis l'outil, KiCad depuis le trou fini : ajouter la moitié de la surcote par bord.
    half = table["plating_allowance"] / 2
    ring = max(pattern["oar"], pattern["iar"] if inner else 0) + half
    edge = table["edge"]["vcut" if vcut else "inner" if inner else "outer"]
    rules = {
        "min_track_mm": pattern["width"],
        "min_clearance_mm": pattern["gap"],
        "min_drill_mm": drill["pth"],
        "min_annular_ring_mm": ring,
        "min_via_diameter_mm": drill["pth"] + 2 * ring,
        "min_hole_to_hole_mm": table["hole_to_hole_tool"] + 2 * half,
        "min_hole_clearance_mm": pattern["ipi"] + half,
        "min_edge_clearance_mm": edge,
    }
    return {
        "name": f"Eurocircuits {cls.upper()}", "source": table["sources"][0], "checked": table["checked"],
        "layers": layers, "base_copper_um": copper, "thickness_mm": thickness, "vcut": vcut,
        **{k: round(v, 3) for k, v in rules.items()},
        "services_pattern": pattern["services"], "services_drill": drill["services"],
        "notes": [f"Trou non métallisé : {drill['npth']} mm minimum, à contrôler à la main.", *table["notes"]],
    }


def load_fab(path):
    fab = yaml.safe_load(Path(path).read_text(encoding="utf8")) or {}
    missing = [k for k in ("name", "source", "checked", "layers", *KICAD) if not fab.get(k)]
    if missing:
        raise ValueError(f"règles du fabricant incomplètes : {', '.join(missing)}")
    return fab


def settings(project):
    return project.setdefault("board", {}).setdefault("design_settings", {})


def check(project, fab):
    ds = settings(project)
    rules, severities = ds.get("rules", {}), ds.get("rule_severities", {})
    problems = [f"{key} = {rules.get(key)} mm, minimum {fab[src]}" for src, key in KICAD.items()
                if (rules.get(key) or 0) < fab[src] - 1e-6]
    return problems + [f"contrôle {k} réglé sur {severities.get(k, 'défaut')}, attendu error"
                       for k in MUST_BE_ERROR if severities.get(k) != "error"]


def apply(project, fab):
    ds = settings(project)
    rules = ds.setdefault("rules", {})
    for src, key in KICAD.items():
        rules[key] = max(rules.get(key) or 0, fab[src])
    ds.setdefault("rule_severities", {}).update(dict.fromkeys(MUST_BE_ERROR, "error"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("cls", help="classe, par exemple 6C")
    m.add_argument("--layers", type=int, default=2)
    m.add_argument("--copper", type=int, default=35, help="cuivre de BASE en µm")
    m.add_argument("--thickness", type=float, default=1.6)
    m.add_argument("--vcut", action="store_true")
    m.add_argument("-o", type=Path)
    for name in ("apply", "check"):
        c = sub.add_parser(name)
        c.add_argument("project", type=Path, help="fichier .kicad_pro")
        c.add_argument("fab", type=Path)
    a = p.parse_args()
    try:
        if a.cmd == "make":
            text = yaml.safe_dump(eurocircuits(a.cls, a.layers, a.copper, a.thickness, a.vcut),
                                  allow_unicode=True, sort_keys=False)
            a.o.write_text(text, encoding="utf8") if a.o else print(text, end="")
            sys.exit()
        fab = load_fab(a.fab)
    except ValueError as e:
        sys.exit(f"ERREUR {e}")
    project = json.loads(a.project.read_text(encoding="utf8"))
    if a.cmd == "apply":
        apply(project, fab)
        a.project.write_text(json.dumps(project, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    problems = check(project, fab)
    print("\n".join(f"ERREUR {x}" for x in problems) or f"OK : règles {fab['name']} en place")
    sys.exit(bool(problems))
