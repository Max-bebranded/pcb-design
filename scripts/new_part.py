"""Start a component card: downloads the datasheet and fills in what can be filled without reading it.

  new_part.py <datasheet url> <MPN> --maker ti --by <github login or AI model>
"""
import argparse, re, subprocess, sys
from urllib.parse import urlparse
from check_part import MAKERS, card_path
from common import ROOT
from fetch_datasheet import fetch

# Where to look first. Hints only: the page image decides.
HINTS = {"pinout": r"pin (configuration|functions|assignment|description)|pinout",
         "limits": r"absolute maximum|recommended operating",
         "land pattern": r"land pattern|recommended (footprint|pcb|solder)|pcb layout|board layout",
         "layout": r"layout (guidelines|example|considerations)", "ordering": r"order(ing|able)"}


def draft(mpn, maker, url, sha, pages, by):
    text = (ROOT / "templates/part.yaml").read_text(encoding="utf8")
    for old, new in (('mpn: ""  ', f'mpn: "{mpn}"  '), ('manufacturer: ""', f"manufacturer: {maker}"),
                     ('extracted_by: ""', f"extracted_by: {by}"),
                     ('url: "", revision: "", sha256: "", pages: null', f'url: "{url}", revision: "", sha256: {sha}, pages: {pages}')):
        if text.count(old) != 1:
            raise ValueError(f"templates/part.yaml changed, cannot find {old!r}")
        text = text.replace(old, new)
    return text


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("url")
    p.add_argument("mpn")
    p.add_argument("--maker", required=True, help="key in library/manufacturers.yaml")
    p.add_argument("--by", required=True)
    a = p.parse_args()
    host = urlparse(a.url).hostname or ""
    if a.maker not in MAKERS:
        sys.exit(f"{a.maker} missing: add it to library/manufacturers.yaml first")
    if not any(host == d or host.endswith("." + d) for d in MAKERS[a.maker]["domains"]):
        sys.exit(f"{host} is not an official domain of {MAKERS[a.maker]['name']}")
    path = card_path(a.maker, a.mpn)
    if path.exists():
        sys.exit(f"{path} already exists")
    try:
        folder, sha, pages = fetch(a.url, a.mpn)
    except (ValueError, OSError) as e:
        sys.exit(f"ERROR {e}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(draft(a.mpn, a.maker, a.url, sha, pages, a.by), encoding="utf8")
    print(f"card : {path}\npages: {folder}\n\nRead these page images first:")
    texts = subprocess.run(["pdftotext", "-layout", folder / "datasheet.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
    for topic, rx in HINTS.items():
        hits = [i for i, t in enumerate(texts, 1) if re.search(rx, t, re.I)]
        print(f"  {topic:13} {', '.join(map(str, hits[:10])) or 'not found, look by eye'}")
