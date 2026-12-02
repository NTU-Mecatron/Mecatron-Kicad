# Parts database

`parts.csv` lists the parts Mecatron uses often, linked to this library's symbols and footprints.
It is plain text so changes are reviewed in PRs. Validate with `python -I scripts/validate_parts_db.py`.

## Rules (org policy)
- **THT** parts are always hand-soldered. They are exempt from JLCPCB availability but **must** have `supplier` + `supplier_url` (Taobao, Element14, Cytron, Shopee, …).
- **SMD** parts are always PCBA and need an `lcsc` number. **Smallest allowed size is 0603.**
- Prefer **JLCPCB Basic** parts. An `extended` part needs a `notes` entry saying why no Basic part works.

## Columns
`id` (`LCSC-C…` for SMD, `LIB-<footprint>` for library-only parts) · `category` · `value` · `description` · `mounting` (`smd`|`tht`) · `package` · `size_code` · `mpn` · `manufacturer` · `lcsc` · `jlc_class` (`basic`|`extended`|`n/a`|`unverified`) · `supplier` · `supplier_url` · `datasheet` · `symbol` · `footprint` (`mecatron-lib:<name>` is checked against this repo) · `status` (`draft`|`active`|`deprecated`) · `orgrepos_seen` · `notes`

`draft` rows only warn; `active` rows must pass every rule.

## Provenance of the seed data (2026-12-02)
29 rows: every LCSC part appearing in BOMs of 2 or more org repos (24), plus 5 library THT parts seen in 2+ repos. Taken from BOM columns only. `jlc_class` is `unverified` for all SMD rows: BOMs don't say Basic vs Extended and no JLCPCB lookup was made. Symbols, categories, descriptions and THT sourcing are blank on purpose — nothing was guessed.
Note: some BOMs reference the old `scottcjx-kicad-lib` footprints; those need re-pointing to `mecatron-lib`.
