"""Command line: `semverkit bump 1.4.2 minor` prints 1.5.0 (given code, don't edit)."""

import argparse
import sys

from . import __version__, PARTS, bump


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="semverkit", description=__doc__)
    parser.add_argument("--version", action="version", version=f"semverkit {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    p_bump = sub.add_parser("bump", help="bump a version")
    p_bump.add_argument("version")
    p_bump.add_argument("part", choices=PARTS)
    args = parser.parse_args(argv)
    try:
        print(bump(args.version, args.part))
    except ValueError as exc:
        print(f"semverkit: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
