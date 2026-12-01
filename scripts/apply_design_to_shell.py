#!/usr/bin/env python3
"""Put the VNext tokens and the product's DESIGN.md into a prototype shell.

  python3 scripts/apply_design_to_shell.py --product partner --target /path/to/PartnerUI-shell
  python3 scripts/apply_design_to_shell.py --product brand   --target /path/to/one-program-1

Copies:
  tokens.css            -> <target>/src/styles/vnext-tokens.css (or src/, or the root)
  DESIGN.<product>.md   -> <target>/guidelines/DESIGN.md       (or the root)

It never edits the shell's own theme or source files. It prints the lines to add.
Standard library only.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site-next" / "styles" / "design-md"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--product", required=True, choices=["partner", "brand"])
    ap.add_argument("--target", required=True, help="path to the prototype shell checkout")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not target.is_dir():
        print(f"Target is not a folder: {target}", file=sys.stderr)
        return 2

    css_src = SRC / "tokens.css"
    md_src = SRC / f"DESIGN.{args.product}.md"
    if not (css_src.exists() and md_src.exists()):
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_design_md.py")], check=True)

    css_dir = target / "src" / "styles"
    if not css_dir.is_dir():
        css_dir = target / "src" if (target / "src").is_dir() else target
    md_dir = target / "guidelines" if (target / "guidelines").is_dir() else target
    css_dst = css_dir / "vnext-tokens.css"
    md_dst = md_dir / "DESIGN.md"

    print(f"{'Would write' if args.dry_run else 'Writing'}:")
    print(f"  {css_dst}")
    print(f"  {md_dst}")
    if not args.dry_run:
        shutil.copyfile(css_src, css_dst)
        shutil.copyfile(md_src, md_dst)

    rel = css_dst.relative_to(target)
    print("\nWire it in (the script does not edit your files):")
    print(f"  1. Import the tokens once, after the shell's own theme so the Styleguide values win: @import \"./{css_dst.name}\";  ({rel})")
    print(f"  2. Set the product on the root element: <html data-product=\"{args.product}\">")
    if args.product == "brand":
        print('     With the navigation collapsed also set data-nav="collapsed".')
    print("  3. For dark mode add class=\"dark\" to the root. For mobile values add data-screen=\"mobile\".")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
