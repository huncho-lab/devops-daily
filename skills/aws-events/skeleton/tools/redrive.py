"""Move messages from a dead-letter queue back to the source queue (criterion 9).

MOVE TO: skills/aws-events/tools/redrive.py
Usage: python tools/redrive.py --from <dlq-url> --to <queue-url> [--max N] [--dry-run]
"""


def main(argv=None):
    """Return the exit code (tests call main([...]) in-process so moto's mock still applies).

    TODO: argparse; missing --from/--to or --max < 1 -> exit 2 (argparse does 2 for you if you let it)
    TODO: loop: receive up to 10 (short wait), for each: send the SAME body to --to, then delete it from --from
          (send first, delete second: why? one sentence in RUNBOOK.md)
    TODO: stop when a receive returns nothing or --max is reached
    TODO: --dry-run: move nothing; count what is visible (hint: a queue attribute) and print
          "redrive: would move <n> messages"
    TODO: last line printed exactly "redrive: moved <n> messages"; return 0
    """
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
