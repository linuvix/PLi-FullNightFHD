#!/usr/bin/env python3
"""Validate the XML structure of the PLi-FullNightFHD Enigma2 skin.

This checks XML well-formedness, screen-name collisions within each file,
include targets, and reports unresolved skin-local image references. It does
not replace loading the skin in a real Enigma2/OpenPLi image.
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


SKIN_RELATIVE = Path("usr/share/enigma2/PLi-FullNightFHD")
IMAGE_SUFFIXES = {".png", ".svg", ".jpg", ".jpeg", ".bmp"}


def find_skin_root(repo_root: Path) -> Path:
    candidate = repo_root / SKIN_RELATIVE
    if not (candidate / "skin.xml").is_file():
        raise FileNotFoundError(f"Skin entry point not found: {candidate / 'skin.xml'}")
    return candidate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="repository root (defaults to current directory)")
    parser.add_argument("--strict-assets", action="store_true",
                        help="fail when a skin-local image reference is missing")
    args = parser.parse_args()

    try:
        skin_root = find_skin_root(args.root.resolve())
    except FileNotFoundError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    xml_files = sorted(skin_root.glob("*.xml"))
    if not xml_files:
        print("ERROR: no skin XML files found", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []

    for xml_file in xml_files:
        try:
            tree = ET.parse(xml_file)
        except ET.ParseError as error:
            errors.append(f"{xml_file}: malformed XML: {error}")
            continue

        root = tree.getroot()
        screen_names = [
            element.get("name")
            for element in root.iter("screen")
            if element.get("name")
        ]
        duplicates = sorted({
            name for name in screen_names if screen_names.count(name) > 1
        })
        for name in duplicates:
            errors.append(f"{xml_file}: duplicate screen name {name!r}")

        for element in root.iter("include"):
            target = element.get("filename")
            if target and not (skin_root / target).is_file():
                errors.append(f"{xml_file}: missing include target {target!r}")

        for element in root.iter():
            for attribute in ("pixmap", "filename"):
                value = element.get(attribute)
                if not value or Path(value).suffix.lower() not in IMAGE_SUFFIXES:
                    continue
                if value.startswith(("/", "~/", "skin_default/", "../")):
                    continue
                if not (skin_root / value).is_file():
                    warnings.append(f"{xml_file.name}: unresolved image reference {value!r}")

    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARNING: {message}")

    if errors or (args.strict_assets and warnings):
        print(f"Validation failed: {len(errors)} error(s), {len(warnings)} image warning(s).")
        return 1

    print(
        f"XML validation passed for {len(xml_files)} files "
        f"({len(warnings)} unresolved image reference warning(s))."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
