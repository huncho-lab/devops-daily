#!/usr/bin/env python3
"""Which packages does a change affect? (criteria 1, 2). Move to scripts/changed.py.

Usage:  git diff --name-only A B | python3 scripts/changed.py packages.json

Stdlib only. The rules are in days/2026-12-13/TASK.md ("The rules"); the expected
answers for fixtures/changes.json are in the brief too.
"""
# TODO: imports (json, sys ... stdlib only)


def load_graph(path):
    """Read packages.json and validate it.

    TODO: raise ValueError("unknown dependency: <pkg> -> <dep>") for a dep that isn't a package.
    TODO: raise ValueError("dependency cycle: a -> b -> a") when the deps contain a cycle.
    TODO: return the parsed dict.
    """
    raise NotImplementedError


def affected(files, graph):
    """Return the sorted list of affected package names.

    TODO: normalise each path (strip spaces, skip blanks, drop a leading './').
    TODO: ignore suffixes first (case-insensitive), then global entries (exact file, or prefix
          when the entry ends with '/') -> every package, then <root>/<package>/ prefixes.
    TODO: add every package that depends on an affected one, transitively.
    TODO: never mutate the inputs.
    """
    raise NotImplementedError


def to_matrix(packages, graph):
    """TODO: {"include": [{"package", "path", "slug"}, ...], "count": n} in the order given."""
    raise NotImplementedError


def main(argv):
    """TODO: 1 arg (packages.json) else exit 2; read stdin; print the matrix as ONE line of JSON;
    print 'changed: <n> of <total> packages affected' to stderr; exit 0.
    Bad JSON / missing file / ValueError -> 'changed: error: <message>' on stderr, exit 2."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))  # noqa: F821  (TODO: import sys)
