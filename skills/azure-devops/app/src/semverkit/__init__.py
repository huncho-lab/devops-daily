"""semverkit: parse and bump MAJOR.MINOR.PATCH versions (given code, don't edit)."""

import re

__version__ = "0.3.1"

_SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PARTS = ("major", "minor", "patch")


def parse(version: str) -> tuple[int, int, int]:
    """Return (major, minor, patch) or raise ValueError."""
    match = _SEMVER.match(version.strip())
    if not match:
        raise ValueError(f"not a MAJOR.MINOR.PATCH version: {version!r}")
    major, minor, patch = (int(g) for g in match.groups())
    return major, minor, patch


def bump(version: str, part: str) -> str:
    """Bump one part and reset the lower ones: bump('1.4.2', 'minor') == '1.5.0'."""
    if part not in PARTS:
        raise ValueError(f"part must be one of {', '.join(PARTS)}: {part!r}")
    major, minor, patch = parse(version)
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"
