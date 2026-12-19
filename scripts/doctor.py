"""Indique les outils et accès disponibles."""
import importlib.util, shutil, subprocess, sys
from common import kicad_cli, secret

cli = kicad_cli()
version = subprocess.run([cli, "version"], capture_output=True, text=True).stdout.strip() if cli else ""
required = {
    f"kicad-cli {version}".strip(): cli,
    "pdftoppm (poppler)": shutil.which("pdftoppm"),
    "PyYAML": importlib.util.find_spec("yaml"),
    "jsonschema": importlib.util.find_spec("jsonschema"),
}
optional = {
    "ngspice": shutil.which("ngspice"),
    "atopile (ato)": shutil.which("ato"),
    "SKiDL": importlib.util.find_spec("skidl"),
    "MOUSER_API_KEY": secret("MOUSER_API_KEY"),
}
for title, items in (("Requis", required), ("Facultatif", optional)):
    print(title)
    for name, ok in items.items():
        print(f"  {'OK    ' if ok else 'ABSENT'} {name}")
sys.exit(0 if all(required.values()) else 1)
