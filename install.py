#!/usr/bin/env python3
"""Link the Kagami skill into Claude Code. The check itself also needs an authenticated Codex CLI."""
import argparse
import os
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uninstall", action="store_true")
    args = parser.parse_args()
    target = Path(__file__).resolve().parent / "skills/kagami"
    link = Path(os.getenv("CLAUDE_CONFIG_DIR", "~/.claude")).expanduser() / "skills/kagami"
    if (link.is_symlink() or link.exists()) and not (link.is_symlink() and link.resolve() == target):
        parser.error(f"{link} belongs to another installation. Left untouched.")
    if args.uninstall:
        if link.is_symlink():
            link.unlink()
        print("Kagami unlinked.")
        return
    if not link.is_symlink():
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(target, target_is_directory=True)
    print(f"Kagami available at {link}.")
    codex = os.environ.get("KAGAMI_CODEX") or shutil.which("codex")
    print(f"Codex CLI: {codex}." if codex else "Codex CLI not found. Install it, or set KAGAMI_CODEX, before a check.")


if __name__ == "__main__":
    main()
