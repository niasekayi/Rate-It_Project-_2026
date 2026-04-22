"""
Run PawPal+ from the Desktop project folder:

    cd "C:\\Users\\niase\\OneDrive\\Desktop\\AI PROJECT_NIA GREENE"
    python main.py
"""

import runpy
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parent / "rateit-ai" / "pawpal" / "main.py"
if not _SCRIPT.is_file():
    raise SystemExit(f"Missing PawPal+ entrypoint: {_SCRIPT}")
_ROOT = _SCRIPT.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
runpy.run_path(str(_SCRIPT), run_name="__main__")
