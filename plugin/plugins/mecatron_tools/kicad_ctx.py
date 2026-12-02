"""Best-effort discovery of the open board/project through the KiCad IPC API (kicad-python / kipy).

UNVERIFIED against a live KiCad 10: attribute names below follow the kicad-python docs from memory of
the API shape; every access is guarded, and the GUI falls back to a folder chooser.
"""
import os
from pathlib import Path


def open_board_path():
    """Return Path to the open .kicad_pcb, or None."""
    if not os.environ.get("KICAD_API_SOCKET"):
        return None
    try:
        from kipy import KiCad  # provided by the plugin environment
        kicad = KiCad(socket_path=os.environ.get("KICAD_API_SOCKET"),
                      kicad_token=os.environ.get("KICAD_API_TOKEN"))
        board = kicad.get_board()
        for attr in ("name", "document"):
            v = getattr(board, attr, None)
            name = getattr(v, "board_filename", None) or (v if isinstance(v, str) else None)
            if name:
                proj = getattr(getattr(board, "document", None), "project", None)
                base = getattr(proj, "path", None)
                p = Path(base) / name if base else Path(name)
                if p.suffix == ".kicad_pcb" and p.exists():
                    return p
    except Exception:
        return None
    return None


def project_dir_for(pcb_path):
    return Path(pcb_path).resolve().parent
