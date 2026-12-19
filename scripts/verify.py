"""ERC, DRC avec parité schéma/carte, et images. Code 0 seulement si tout est sans erreur."""
import argparse, sys
from pathlib import Path
from common import project_files, run


def verify(project, out):
    _, sch, pcb = project_files(project)
    out.mkdir(parents=True, exist_ok=True)
    common = ("--format", "json", "--severity-error", "--exit-code-violations")
    results = {
        "ERC": run("sch", "erc", *common, "-o", out / "erc.json", sch),
        "DRC": run("pcb", "drc", *common, "--schematic-parity", "--refill-zones", "-o", out / "drc.json", pcb),
        "Schéma PDF": run("sch", "export", "pdf", "-o", out / "schema.pdf", sch),
    }
    # Rapports complets, avertissements et exclusions compris, pour la relecture.
    results["Rapport ERC"] = run("sch", "erc", "--severity-all", "-o", out / "erc-complet.rpt", sch)
    results["Rapport DRC"] = run("pcb", "drc", "--severity-all", "--schematic-parity", "--refill-zones",
                                 "-o", out / "drc-complet.rpt", pcb)
    for side in ("top", "bottom"):
        results[f"Image {side}"] = run("pcb", "render", "--side", side, "-o", out / f"{side}.png", pcb)
    for name, code in results.items():
        print(f"{'OK   ' if code == 0 else 'ÉCHEC'} {name} (code {code})")
    return not any(results.values())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("project")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    out = a.out or Path(a.project).resolve().parent / "build/verify"
    sys.exit(not verify(a.project, out))
