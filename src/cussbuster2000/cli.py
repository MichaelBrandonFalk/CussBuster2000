from __future__ import annotations

import argparse
import sys

from .core import scan_file
from .gui import launch_gui


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Scan subtitle files for flagged language.")
    parser.add_argument("path", nargs="?", help="Input .srt or .vtt subtitle file")
    parser.add_argument("--gui", action="store_true", help="Launch the desktop app")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.gui or not args.path:
        launch_gui()
        return 0

    try:
        _, _, report = scan_file(args.path)
    except Exception as exc:  # pragma: no cover
        print(f"Failed to scan file: {exc}", file=sys.stderr)
        return 1

    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

