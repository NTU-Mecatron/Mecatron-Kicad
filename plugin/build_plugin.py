#!/usr/bin/env python3
"""Build the PCM zip for the Mecatron EE tools plugin (does NOT touch generateLib.py / pcm/).

Run from repo root:  python -I plugin/build_plugin.py
Outputs: dist/mecatron-ee-tools-<version>.zip and dist/mecatron-ee-tools-package.json (preview of the
packages.json entry). Bundles parts-db/parts.csv and the rules repo's mecatron.kicad_dru into plugins/data/.
"""
import hashlib, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
DIST = ROOT / "dist"


def main():
    meta = json.loads((PLUGIN / "metadata.json").read_text(encoding="utf-8"))
    ver = meta["versions"][0]["version"]
    dru = ROOT / "ee-rules" / "template" / "mecatron.kicad_dru"
    parts = ROOT / "parts-db" / "parts.csv"
    for need in (dru, parts):
        if not need.exists():
            raise SystemExit(f"missing {need} (run `git submodule update --init`?)")
    DIST.mkdir(exist_ok=True)
    zp = DIST / f"mecatron-ee-tools-{ver}.zip"
    size = 0
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        def add(src, arc):
            nonlocal size
            z.write(src, arc)
            size += Path(src).stat().st_size
        add(PLUGIN / "metadata.json", "metadata.json")
        add(PLUGIN / "resources" / "icon.png", "resources/icon.png")
        for f in sorted((PLUGIN / "plugins").rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
                add(f, "plugins/" + f.relative_to(PLUGIN / "plugins").as_posix())
        add(parts, "plugins/data/parts.csv")
        add(dru, "plugins/data/mecatron.kicad_dru")
    sha = hashlib.sha256(zp.read_bytes()).hexdigest()
    entry = json.loads(json.dumps(meta))
    entry["versions"][0].update({
        "download_url": f"https://ntu-mecatron.github.io/Mecatron-Kicad/dist/{zp.name}",
        "download_sha256": sha, "download_size": zp.stat().st_size, "install_size": size})
    (DIST / "mecatron-ee-tools-package.json").write_text(json.dumps(entry, indent=2), encoding="utf-8")
    print(f"built {zp.name}: {zp.stat().st_size} bytes, sha256 {sha[:12]}...")


if __name__ == "__main__":
    main()
