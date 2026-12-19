# pcb-design

Two things in one repository:

1. **Two Claude Code skills**, in French: `pcb-design` designs, checks and prepares PCBs for manufacturing with KiCad (`SKILL.md`); `pcb-component` turns a datasheet into a card, a symbol and a footprint (`skills/pcb-component/SKILL.md`).
2. **An open component library** where every value cites a page of the manufacturer datasheet, with an MCP server so that any AI assistant can read it.

> Early stage: 4 cards, none reviewed yet. No board has been built with the skills so far; the first one is being specified in `examples/`.

## Why another component library?
Distributor catalogues and tools such as [jlcparts](https://github.com/yaqwsx/jlcparts) or [pcbparts-mcp](https://github.com/Averyy/pcbparts-mcp) already cover search, stock and prices for hundreds of thousands of parts. This library does not compete with them. It holds fewer parts, with **traceable** data: exact orderable reference, datasheet hash, page for each value, review history, and a pinout compared automatically with the official KiCad symbol and footprint.

| Status | Meaning |
|---|---|
| `extracted` | Read from the datasheet, by a person or an AI. Not confirmed |
| `reviewed` | Confirmed by a second person, errata and lifecycle checked |
| `tested` | Used on a real board, with a recorded result |

## Use the library
With [uv](https://docs.astral.sh/uv/) installed, from a clone:

```bash
claude mcp add open-parts -- uv run "$PWD/server/parts_server.py"
```

Other MCP clients: run the command `uv run <path>/server/parts_server.py` (stdio). Tools: `search_parts`, `get_part`, `validate_card`. Read-only, no network access, no key.

Cards are also plain YAML files in `library/parts/<manufacturer>/<MPN>.yaml`.

## Use the skills
- Install KiCad 10 (`brew install --cask kicad`), `ngspice`, `poppler`, then `pip install -r requirements.txt`
- Optional: `MOUSER_API_KEY` in the environment or in `.env`
- Activate: `ln -s "$PWD" ~/.claude/skills/pcb-design && ln -s "$PWD/skills/pcb-component" ~/.claude/skills/pcb-component`
- Opened in this folder, Claude Code offers two MCP servers: ours, and the third-party [pcbparts](https://pcbparts.dev) catalogue (stock, prices, alternatives). All sources are listed in `references/resources.md`.

## Contribute
See [CONTRIBUTING.md](CONTRIBUTING.md). Tests: `uv run --no-project --with-requirements requirements.txt --with "mcp>=2.4,<3" python -m unittest discover tests`

## License and liability
Code and documentation: [MIT](LICENSE). Component data in `library/`: [CC0 1.0](library/LICENSE).
Datasheets, KiCad symbols and footprints are linked, never copied here. Data may be wrong: always check the manufacturer datasheet before building. Manufacturer names are used for identification only.
