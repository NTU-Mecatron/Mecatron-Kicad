"""Parts database access (parts-db/parts.csv)."""
import csv
from pathlib import Path


def default_path():
    here = Path(__file__).resolve()
    for cand in (here.parents[1] / "data" / "parts.csv",          # installed plugin
                 here.parents[3] / "parts-db" / "parts.csv"):      # repo checkout
        if cand.exists():
            return cand
    return None


def load(path=None):
    p = Path(path) if path else default_path()
    if not p or not p.exists():
        return []
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def search(rows, text="", mounting="", status=""):
    t = text.lower().strip()
    out = []
    for r in rows:
        if mounting and r["mounting"] != mounting:
            continue
        if status and r["status"] != status:
            continue
        hay = " ".join(r.get(k, "") for k in ("id", "value", "description", "mpn", "manufacturer",
                                                "lcsc", "package", "footprint", "category")).lower()
        if t in hay:
            out.append(r)
    return out


def problems(row):
    """Human-readable gaps in a row according to the component rules."""
    out = []
    if row["mounting"] == "tht":
        if not (row["supplier"] and row["supplier_url"]):
            out.append("THT part has no sourcing (supplier + URL required)")
    else:
        if not row["lcsc"]:
            out.append("SMD part has no LCSC number")
        if row["jlc_class"] in ("unverified", ""):
            out.append("Basic/Extended not verified")
    return out
