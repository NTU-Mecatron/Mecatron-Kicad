"""Entry point launched by KiCad (see plugin.json). Optional argv[1]: path to a .kicad_pcb (for testing)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mecatron_tools import gui  # noqa: E402

if __name__ == "__main__":
    gui.main(sys.argv[1] if len(sys.argv) > 1 else None)
