# Contributing a component

One pull request per part, or per small family.

1. Download the datasheet **from the manufacturer**: `python3 scripts/fetch_datasheet.py <url> <MPN>` gives its SHA-256 and page images. Never commit the PDF.
2. Copy `templates/part.yaml` to `library/parts/<manufacturer>/<MPN>.yaml`.
3. Fill it from the page **images**: text extraction mixes up table columns. Use the PDF page number, and your own words.
4. Run `python3 scripts/check_part.py library/parts/<manufacturer>/<MPN>.yaml --kicad`.

## Rules
- One card = one **full orderable reference**. A different suffix is a different card: the pinout may change.
- No value without a page. Unknown means absent, never guessed.
- If the datasheet contradicts itself, write it in `notes`.
- Pin names as in the datasheet. If KiCad spells one differently, explain it with `kicad.pin_aliases` after checking that it is the same pin.
- No price, no stock: they change every day.
- Using an AI is fine. Put its name in `extracted_by`.

## Reviewing
The reviewer is a person, and not the one who extracted the data. Open the same PDF (compare the hash), check **every pin and limit** without looking at the card first, search for errata, confirm the lifecycle. Then add yourself to `reviews` and set the status to `reviewed`.

`tested` also needs a `tested_on` entry: board, date, result.

When a manufacturer publishes a new revision, redo the card and set it back to `extracted`.

Contributions to `library/` are released under CC0 1.0, everything else under MIT.
