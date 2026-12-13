"""Word counter CLI (given, don't edit). No dependencies."""
import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cli")
    sub = parser.add_subparsers(dest="cmd", required=True)
    count = sub.add_parser("count", help="count words")
    count.add_argument("words", nargs="*")
    args = parser.parse_args(argv)
    if args.cmd == "count":
        print(len(args.words))
    return 0


if __name__ == "__main__":
    sys.exit(main())
