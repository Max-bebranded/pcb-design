# Library

- `parts/<manufacturer>/<MPN>.yaml`: component cards, format in `schema/part.schema.json`
- `manufacturers.yaml`: manufacturer names, aliases and official domains
- `kicad/`: our own symbols and footprints, only for parts missing from the official libraries
- `blocks/`: reusable sub-circuits (`templates/block.md`); only `tested` ones are proven
- `fabs/`: board manufacturer rules (`templates/fab.yaml`)
- `datasheets/`: local PDFs and page images, never committed
