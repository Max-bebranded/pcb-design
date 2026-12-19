import os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAC_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"


def kicad_cli():
    found = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli")
    if not found and Path(MAC_CLI).exists():
        found = MAC_CLI
    return found


def run(*args):
    """Lance kicad-cli et renvoie le code de sortie (5 = violations)."""
    cli = kicad_cli()
    if not cli:
        sys.exit("kicad-cli introuvable : installer KiCad 10 ou définir KICAD_CLI")
    cmd = [cli, *map(str, args)]
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd).returncode


def project_files(pro):
    pro = Path(pro).resolve()
    files = pro, pro.with_suffix(".kicad_sch"), pro.with_suffix(".kicad_pcb")
    for f in files:
        if not f.is_file():
            sys.exit(f"Fichier manquant : {f}")
    return files


def secret(name):
    if os.environ.get(name):
        return os.environ[name]
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() == name:
                return value.strip().strip("\"'")
    return None
