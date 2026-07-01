#!/usr/bin/env python3
"""Copy PNG sprites into the SpriteKit SwiftPM resource folder.

Expected names:
  character_form.png
  character_form_state_frame.png
Examples:
  goku_base_idle_0.png
  goku_ssj4_attack_0.png
  piccolo_huge_orange_piccolo_charge_1.png

Usage:
  python3 tools/import_sprites.py ../assets
  python3 tools/import_sprites.py /path/to/ready-made-sprites --clear
"""
from __future__ import annotations
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "Sources" / "DragonFightersSpriteKit" / "Resources" / "Sprites"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Folder containing ready-to-use PNG sprites")
    parser.add_argument("--clear", action="store_true", help="Remove existing SpriteKit sprites first")
    args = parser.parse_args()

    if not args.source.exists():
        raise SystemExit(f"source folder not found: {args.source}")
    if args.clear and DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir(parents=True, exist_ok=True)

    copied = 0
    for png in sorted(args.source.glob("*.png")):
        # Skip contact sheets/previews; keep runtime sprite convention only.
        if "contact" in png.name or "reference" in png.name or "sample" in png.name:
            continue
        shutil.copy2(png, DEST / png.name)
        copied += 1
    print(f"copied {copied} PNG sprites to {DEST}")


if __name__ == "__main__":
    main()
