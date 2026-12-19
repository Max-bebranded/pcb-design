# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.4,<3", "pyyaml>=6", "jsonschema>=4.18"]
# ///
"""MCP server over the component library. Read-only, no network, no key.   uv run server/parts_server.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import yaml
from mcp.server.mcpserver import MCPServer
from check_part import MAKERS, PARTS, check, load

RANK = {"extracted": 0, "reviewed": 1, "tested": 2}
WARNING = {
    "extracted": "NOT REVIEWED. Read from the datasheet but not confirmed by a second reader. Check every value used against the cited page.",
    "reviewed": "Reviewed by a second reader, not yet proven on a real board.",
    "tested": "Reviewed and used on a real board. Check that the datasheet revision is still current.",
}
mcp = MCPServer("open-parts", instructions=(
    "Component cards where every value cites a datasheet page. Always tell the user the card status. "
    "If a part is missing, say so: never fill the gap from memory. No stock or price here."))


def cards():
    """Valid cards only: a broken card must never reach a design."""
    return [c for c in map(load, sorted(PARTS.rglob("*.yaml"))) if not check(c)]


def key(text):
    return "".join(c for c in text.upper() if c.isalnum())


@mcp.tool()
def search_parts(query: str = "", category: str = "", min_status: str = "extracted") -> list[dict]:
    """Find cards. All words of query must match the reference, maker, description or package.
    min_status: extracted, reviewed or tested. An empty list means the library has no such card."""
    if min_status not in RANK:
        raise ValueError(f"min_status must be one of {list(RANK)}")
    found = []
    for c in cards():
        maker = MAKERS[c["manufacturer"]]
        text = " ".join([c["mpn"], maker["name"], *maker["aliases"], c["description"], c["category"], c["package"]["name"]]).lower()
        if (all(w in text for w in query.lower().split()) and category in ("", c["category"])
                and RANK[c["status"]] >= RANK[min_status]):
            found.append({"mpn": c["mpn"], "manufacturer": maker["name"], "description": c["description"],
                          "category": c["category"], "package": c["package"]["name"], "status": c["status"]})
    return found


@mcp.tool()
def get_part(mpn: str) -> dict:
    """Full card for one exact orderable reference: pins, limits, external parts, layout rules, KiCad names, sources.
    A different suffix can mean a different package and pinout, so near matches are only suggested."""
    all_cards = cards()
    for c in all_cards:
        if key(c["mpn"]) == key(mpn):
            return {"warning": WARNING[c["status"]], **c, "manufacturer_name": MAKERS[c["manufacturer"]]["name"]}
    near = [c["mpn"] for c in all_cards if key(mpn)[:6] and key(c["mpn"]).startswith(key(mpn)[:6])]
    return {"error": f"No card for {mpn}", "similar_but_not_equivalent": near}


@mcp.tool()
def validate_card(card_yaml: str) -> dict:
    """Check a draft card before proposing it. Does not save anything and does not compare with KiCad."""
    try:
        errors = check(yaml.safe_load(card_yaml) or {})
    except yaml.YAMLError as e:
        errors = [f"invalid YAML: {e}"]
    return {"valid": not errors, "errors": errors}


if __name__ == "__main__":
    mcp.run()
