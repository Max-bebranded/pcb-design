"""Recherche de composants par l'API Mouser."""
import argparse, json, sys, urllib.error, urllib.request
from common import secret

p = argparse.ArgumentParser()
p.add_argument("keyword")
p.add_argument("--limit", type=int, default=10)
a = p.parse_args()
key = secret("MOUSER_API_KEY") or sys.exit("MOUSER_API_KEY absente")
body = {"SearchByKeywordRequest": {"keyword": a.keyword, "records": a.limit, "startingRecord": 0}}
req = urllib.request.Request(
    f"https://api.mouser.com/api/v1/search/keyword?apiKey={key}",
    json.dumps(body).encode(), {"Content-Type": "application/json"})
try:
    data = json.load(urllib.request.urlopen(req, timeout=30))
except urllib.error.HTTPError as e:  # ne pas afficher l'URL : elle contient la clé
    sys.exit(f"Mouser a répondu HTTP {e.code}")
if data.get("Errors"):
    sys.exit(f"Erreur Mouser : {data['Errors']}")
fields = ("ManufacturerPartNumber", "Manufacturer", "Description", "Availability",
          "LifecycleStatus", "DataSheetUrl", "ProductDetailUrl")
parts = (data.get("SearchResults") or {}).get("Parts") or []
print(json.dumps([{f: x.get(f) for f in fields} for x in parts], ensure_ascii=False, indent=2))
