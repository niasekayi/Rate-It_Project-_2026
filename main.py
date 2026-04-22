"""
Repo entrypoint for PawPal AI.

Student note:
This file exists mostly for convenience (and to fix the deleted `main.py` in the repo root).
The real UI is Streamlit (`pawpal/app.py`).
"""

from __future__ import annotations

import sys


def main() -> None:
    print("PawPal AI")
    print("-" * 60)
    print("To run the UI:")
    print("  cd pawpal")
    print("  streamlit run app.py")
    print()
    print("To run tests:")
    print("  cd pawpal")
    print("  python -m pytest")
    print()
    print("To run the eval harness:")
    print("  cd pawpal")
    print("  python -m eval.run_eval")


if __name__ == "__main__":
    sys.exit(main())

