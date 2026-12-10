"""Builds the release packages you deploy. GIVEN, don't edit.

python app/make_packages.py OUT_DIR [VERSION]
Writes OUT_DIR/fleetweb-<version>.zip and prints "<sha256>  <file name>" per package.
Same bytes on Windows and Linux, so the hashes in the brief always match.
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

# package version -> (version the app reports, mode)
RELEASES = {
    "1.0.0": ("1.0.0", "ok"),
    "1.1.0": ("1.1.0", "ok"),
    "1.2.0": ("1.2.0", "unhealthy"),  # starts, but /healthz answers 503
    "1.3.0": ("1.3.0", "crash"),      # exits with code 3 at startup
    "1.4.0": ("1.1.0", "ok"),         # healthy, but the wrong build is inside
}


def build(out_dir, version):
    reported, mode = RELEASES[version]
    app = (Path(__file__).resolve().parent / "app.py").read_text(encoding="utf-8")
    files = {"app.py": app, "release.json": json.dumps({"version": reported, "mode": mode}) + "\n"}
    target = out_dir / f"fleetweb-{version}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, (2026, 12, 10, 0, 0, 0))
            info.create_system = 0
            z.writestr(info, text.encode("utf-8"))
    print(f"{hashlib.sha256(target.read_bytes()).hexdigest()}  {target.name}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] not in RELEASES):
        sys.exit("usage: make_packages.py OUT_DIR [" + "|".join(RELEASES) + "]")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for v in sys.argv[2:] or RELEASES:
        build(out, v)
