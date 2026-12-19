# Contributing a component

One pull request per part, or per small family.

1. `python3 scripts/new_part.py <datasheet url> <MPN> --maker <key> --by <you>` downloads the datasheet **from the manufacturer**, renders its pages and creates the draft card. Never commit the PDF.
2. Use the official KiCad symbol and footprint. If one is missing: `make_symbol.py`, or `make_footprint.py` from `templates/footprint.yaml`.
3. Fill it from the page **images**: text extraction mixes up table columns. Use the PDF page number, and your own words.
4. Run `python3 scripts/check_part.py library/parts/<manufacturer>/<MPN>.yaml --kicad`.

## Rules
- One card = one **full orderable reference**. A different suffix is a different card: the pinout may change.
- No value without a page. Unknown means absent, never guessed.
- If the datasheet contradicts itself, write it in `notes`.
- Pin names as in the datasheet. If KiCad spells one differently, explain it with `kicad.pin_aliases` after checking that it is the same pin.
- The same reference can be sold by several makers. A card covers one maker, and the distributor code must be that maker's part.
- No price, no stock: they change every day.
- Using an AI is fine. Put its name in `extracted_by`.

## Reviewing
The reviewer is a person, and not the one who extracted the data. Open the same PDF (compare the hash), check **every pin and limit** without looking at the card first, search for errata, confirm the lifecycle. Then add yourself to `reviews` and set the status to `reviewed`.

`tested` also needs a `tested_on` entry: board, date, result.

When a manufacturer publishes a new revision, redo the card and set it back to `extracted`.

Contributions to `library/` are released under CC0 1.0, everything else under MIT.
