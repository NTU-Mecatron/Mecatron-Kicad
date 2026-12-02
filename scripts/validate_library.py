#!/usr/bin/env python3
"""Library health checks. Exit code 1 if any ERROR is found.

Usage (repo root):  python -I scripts/validate_library.py [--kicad-cli PATH]
Checks: 3D model references resolve, model-path variable consistency,
file-format version mix, empty descriptions, optional kicad-cli load test.
"""
import argparse, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FP_DIR = ROOT / "footprints" / "mecatron-lib.pretty"
MODEL_DIR = ROOT / "3dmodels"
errors, warns = [], []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kicad-cli", default=shutil.which("kicad-cli"))
    args = ap.parse_args()

    versions, vars_used = Counter(), Counter()
    for p in sorted(FP_DIR.glob("*.kicad_mod")):
        t = p.read_text(encoding="utf-8")
        v = re.search(r"\(version (\d+)\)", t)
        versions[v.group(1) if v else "?"] += 1
        if not re.search(r'\(descr "[^"]+"', t):
            warns.append(f"{p.name}: empty/missing description")
        models = re.findall(r'\(model "([^"]+)"', t)
        if not models:
            warns.append(f"{p.name}: no 3D model")
        for m in models:
            if m.startswith("kicad-embed://"):
                continue
            var = re.match(r"\$\{(\w+)\}", m)
            if var:
                vars_used[var.group(1)] += 1
            if "3dmodels/" in m:
                rel = m.split("3dmodels/", 1)[1]
                if rel.startswith("mecatron-kicad-lib/"):
                    rel = rel.split("/", 1)[1]
                if not (MODEL_DIR / rel).exists():
                    errors.append(f"{p.name}: 3D model not found in repo: {rel}")
            else:
                warns.append(f"{p.name}: model path outside 3dmodels/: {m}")
    if len(vars_used) > 1:
        warns.append(f"mixed 3D path variables: {dict(vars_used)}")
    if len(versions) > 1:
        warns.append(f"mixed footprint file-format versions: {dict(versions)}")

    if args.kicad_cli:
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([args.kicad_cli, "fp", "export", "svg", str(FP_DIR), "-o", d],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            n = len(list(Path(d).glob("*.svg")))
            exp = len(list(FP_DIR.glob("*.kicad_mod")))
            if r.returncode or n != exp:
                errors.append(f"kicad-cli rendered {n}/{exp} footprints: {r.stderr[:200]}")
            for s in (ROOT / "symbols").glob("*.kicad_sym"):
                r = subprocess.run([args.kicad_cli, "sym", "export", "svg", str(s), "-o", d],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
                if r.returncode:
                    errors.append(f"kicad-cli failed on {s.name}: {r.stderr[:200]}")
    else:
        warns.append("kicad-cli not found; skipped load test")

    for w in warns: print("WARN ", w)
    for e in errors: print("ERROR", e)
    print(f"{len(errors)} error(s), {len(warns)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
