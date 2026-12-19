"""Dossier de fabrication. Refuse d'exporter si la vérification échoue. Ne commande rien."""
import argparse, json, sys
from pathlib import Path
from common import project_files, run
from fab import check, load_fab
from verify import verify

p = argparse.ArgumentParser()
p.add_argument("project")
p.add_argument("--fab", type=Path, required=True)
p.add_argument("--out", type=Path)
a = p.parse_args()
try:
    fab = load_fab(a.fab)
except ValueError as e:
    sys.exit(f"ERREUR {e}")
pro, sch, pcb = project_files(a.project)
problems = check(json.loads(pro.read_text(encoding="utf8")), fab)
if problems:
    sys.exit("Règles du projet trop souples, lancer fab.py apply :\n" + "\n".join(problems))
out = a.out or pcb.parent / "build/fab"
if out.exists() and any(out.iterdir()):
    sys.exit(f"{out} n'est pas vide : choisir un autre dossier pour ne pas mélanger deux versions")
if not verify(a.project, pcb.parent / "build/verify"):
    sys.exit("Vérification en échec : aucun export")
gerbers = out / "gerbers"
gerbers.mkdir(parents=True)
codes = [
    run("pcb", "export", "gerbers", "--check-zones", "-o", f"{gerbers}/", pcb),
    run("pcb", "export", "drill", "--excellon-separate-th", "-o", f"{gerbers}/", pcb),
    run("pcb", "export", "ipcd356", "-o", out / "netlist.d356", pcb),
    run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--exclude-dnp", "-o", out / "placement.csv", pcb),
    run("sch", "export", "bom", "--exclude-dnp", "-o", out / "bom.csv", sch),
    run("pcb", "export", "step", "-o", out / "carte.step", pcb),
]
if any(codes):
    sys.exit("Export incomplet : ne pas utiliser ce dossier")
print(f"""Dossier prêt : {out}
Règles appliquées : {fab['name']}
Restent à contrôler : Gerbers dans un visualiseur, stock, rotations, templates/fabrication.md,
references/review.md,
puis accord de l'utilisateur.""")
