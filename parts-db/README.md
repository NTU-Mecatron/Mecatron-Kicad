# Parts database

`parts.csv` lists the parts that Mecatron uses often. Each row links to a symbol and a footprint of this library.

The file is plain text. Reviewers see each change in a PR. To check it, run `python -I scripts/validate_parts_db.py`.

## Rules
1. THT parts are hand-soldered. They do not need to be on JLCPCB. They must have `supplier` and `supplier_url`. Example suppliers: Taobao, Element14, Cytron, Shopee.
2. SMD parts are assembled by the fab house (PCBA). Each SMD part needs an `lcsc` number. The smallest size is 0603.
3. Use JLCPCB Basic parts when possible. An `extended` part needs a reason in `notes`.

## Columns
- `id`: `LCSC-C…` for SMD parts. `LIB-<footprint>` for library parts.
- `category`, `value`, `description`
- `mounting`: `smd` or `tht`
- `package`, `size_code`
- `mpn`, `manufacturer`
- `lcsc`
- `jlc_class`: `basic`, `extended`, `n/a` or `unverified`
- `supplier`, `supplier_url`, `datasheet`
- `symbol`
- `footprint`: `mecatron-lib:<name>`. The validator checks that the footprint exists in this repo.
- `status`: `draft`, `active` or `deprecated`
- `orgrepos_seen`: number of org repos with this part in a BOM
- `notes`

A `draft` row gives warnings. An `active` row must pass all rules.

## Source of the first data (2026-12-02)
- The file has 29 rows. 24 are LCSC parts that appear in BOMs of 2 or more org repos. 5 are library THT parts.
- All values come from BOM columns only.
- `jlc_class` is `unverified` for all SMD rows. BOMs do not say Basic or Extended. Nobody checked on JLCPCB.
- Symbols, categories, descriptions and THT sourcing are empty on purpose. Nobody guessed them.
- Some BOMs name footprints from the old library `scottcjx-kicad-lib`. Change them to `mecatron-lib`.
