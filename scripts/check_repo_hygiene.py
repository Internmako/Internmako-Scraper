"""Cek kebersihan repo: file > 5 MB, notebook berisi output, dan file rahasia."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 5 * 1024 * 1024
SECRET_HINTS = ("service-account", "private_key", ".env")


def tracked_files() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    return [ROOT / line for line in out.splitlines() if line]


def main() -> int:
    errors: list[str] = []
    for f in tracked_files():
        if not f.exists():
            continue
        rel = f.relative_to(ROOT).as_posix()
        if f.stat().st_size > MAX_BYTES:
            errors.append(f"{rel}: lebih dari 5 MB, jangan di-commit")
        if any(h in rel.lower() for h in SECRET_HINTS) and not rel.endswith(".py"):
            errors.append(f"{rel}: nama file seperti rahasia, jangan di-commit")
        if f.suffix == ".ipynb":
            nb = json.loads(f.read_text(encoding="utf-8"))
            if any(c.get("outputs") for c in nb.get("cells", [])):
                errors.append(f"{rel}: notebook masih berisi output (jalankan nbstripout)")
    if errors:
        print("Cek kebersihan GAGAL:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("Cek kebersihan lulus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
