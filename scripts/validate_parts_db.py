#!/usr/bin/env python3
"""Check parts-db/parts.csv against the Mecatron component-selection rules.

Rules (org policy):
  * THT parts are hand-soldered: exempt from JLCPCB availability, but must have
    supplier + supplier_url (Taobao, Element14, Cytron, Shopee, ...).
  * SMD parts are PCBA: must have an LCSC number and a size >= 0603.
  * Prefer JLCPCB Basic parts: an 'extended' part needs a note saying why.
  * Library links: a `footprint` of the form mecatron-lib:<name> must exist in this repo.
Rows with status=draft only produce WARNINGs; status=active rows produce ERRORs.
Usage: python -I scripts/validate_parts_db.py
"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "parts-db" / "parts.csv"
FP_DIR = ROOT / "footprints" / "mecatron-lib.pretty"
FORBIDDEN = {"0201", "0402", "01005"}
errs, warns = [], []


def main():
    rows = list(csv.DictReader(DB.open(encoding="utf-8")))
    ids = set()
    for r in rows:
        who = r["id"]
        bad = errs if r["status"] == "active" else warns
        if who in ids:
            errs.append(f"{who}: duplicate id")
        ids.add(who)
        if r["status"] not in ("draft", "active", "deprecated"):
            errs.append(f"{who}: status must be draft|active|deprecated")
        if r["mounting"] == "tht":
            if not (r["supplier"] and r["supplier_url"]):
                bad.append(f"{who}: THT part needs supplier and supplier_url")
        elif r["mounting"] == "smd":
            if not re.fullmatch(r"C\d+", r["lcsc"]):
                bad.append(f"{who}: SMD part needs an LCSC number")
            if r["size_code"] in FORBIDDEN or re.search(r"(?<!\d)(0201|0402|01005)(?!\d)", r["package"]):
                errs.append(f"{who}: package smaller than 0603 is not allowed")
            if r["jlc_class"] == "unverified":
                bad.append(f"{who}: jlc_class unverified (basic|extended)")
            if r["jlc_class"] == "extended" and not r["notes"]:
                bad.append(f"{who}: extended part needs a note on why no Basic alternative")
        else:
            errs.append(f"{who}: mounting must be smd|tht")
        fp = r["footprint"]
        if fp.startswith("mecatron-lib:") and not (FP_DIR / (fp.split(":", 1)[1] + ".kicad_mod")).exists():
            errs.append(f"{who}: footprint not in library: {fp}")
        if r["status"] == "active" and not r["symbol"]:
            errs.append(f"{who}: active part needs a symbol")
    for w in warns: print("WARN ", w)
    for e in errs: print("ERROR", e)
    print(f"{len(rows)} rows, {len(errs)} error(s), {len(warns)} warning(s)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
