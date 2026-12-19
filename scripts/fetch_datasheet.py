"""Télécharge une datasheet (URL ou fichier local), calcule son SHA-256, rend ses pages en image."""
import argparse, hashlib, re, subprocess, sys, urllib.request
from pathlib import Path
from common import ROOT

OUT = ROOT / "library/datasheets"


def fetch(source, mpn, out=OUT, dpi=130):
    """Renvoie (dossier, sha256, nombre de pages)."""
    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
    else:
        data = Path(source).read_bytes()
    if b"%PDF-" not in data[:1024]:
        raise ValueError("ce n'est pas un PDF (page de blocage ou lien expiré ?)")
    sha = hashlib.sha256(data).hexdigest()
    folder = Path(out) / f"{re.sub(r'[^A-Za-z0-9_-]+', '_', mpn)}-{sha[:8]}"
    folder.mkdir(parents=True, exist_ok=True)
    pdf = folder / "datasheet.pdf"
    pdf.write_bytes(data)
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, folder / "page"], check=True)
    return folder, sha, len(list(folder.glob("page-*.png")))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("mpn")
    p.add_argument("--dpi", type=int, default=130)
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args()
    try:
        folder, sha, pages = fetch(a.source, a.mpn, a.out, a.dpi)
    except (ValueError, OSError) as e:
        sys.exit(f"ERREUR {e}")
    print(f"pdf: {folder / 'datasheet.pdf'}\nsha256: {sha}\npages: {pages}")
