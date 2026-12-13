#!/usr/bin/env python3
"""Check repository metadata. This is NOT a boot/EFI validation."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parent.parent
required = [
    "README.md", "README_RU.md", "COMPATIBILITY.md",
    "ROADMAP.md", "docs/SOURCES.md", "VERSION",
]
missing = [p for p in required if not (root / p).is_file()]
if missing:
    sys.exit("Missing project files: " + ", ".join(missing))
version = (root / "VERSION").read_text(encoding="utf-8").strip()
if version != "0.1.0-dev":
    print("Repository version:", version)
for path in required:
    if not (root / path).read_text(encoding="utf-8").strip():
        sys.exit("Empty project file: " + path)
print("Project metadata validation passed. Boot/EFI NOT validated.")
