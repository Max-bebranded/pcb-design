"""Télécharge une datasheet (URL ou fichier local), calcule son SHA-256, rend ses pages en image."""
import argparse, hashlib, re, subprocess, sys, urllib.request
from pathlib import Path
from common import ROOT

p = argparse.ArgumentParser()
p.add_argument("source")
p.add_argument("mpn")
p.add_argument("--dpi", type=int, default=130)
p.add_argument("--out", type=Path, default=ROOT / "library/datasheets")
a = p.parse_args()
if a.source.startswith(("http://", "https://")):
    req = urllib.request.Request(a.source, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=60).read()
else:
    data = Path(a.source).read_bytes()
if b"%PDF-" not in data[:1024]:
    sys.exit("Ce n'est pas un PDF (page de blocage ou lien expiré ?)")
sha = hashlib.sha256(data).hexdigest()
name = re.sub(r"[^A-Za-z0-9_-]+", "_", a.mpn)
folder = a.out / f"{name}-{sha[:8]}"
folder.mkdir(parents=True, exist_ok=True)
pdf = folder / "datasheet.pdf"
pdf.write_bytes(data)
subprocess.run(["pdftoppm", "-r", str(a.dpi), "-png", pdf, folder / "page"], check=True)
print(f"pdf: {pdf}\nsha256: {sha}\npages: {len(list(folder.glob('page-*.png')))}")
