#!/usr/bin/env python3
"""Run one Kagami check. Kurama and Shinobi call this path; the helper is skills/kagami/scripts/kagami.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "skills/kagami/scripts"))
import kagami  # noqa: E402

if __name__ == "__main__":
    sys.exit(kagami.main(["verify", *sys.argv[1:]]))
