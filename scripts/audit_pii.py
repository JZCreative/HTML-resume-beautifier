#!/usr/bin/env python3
"""Scan files for likely private information before publishing a resume skill repo."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


DATE_RANGE = re.compile(r"^\d{4}(?:\.\d{1,2})?\s*-\s*(?:\d{4}(?:\.\d{1,2})?|至今)$")
EXAMPLE_US_555 = re.compile(r"^\+?1[\s().-]*555(?:[\s().-]*\d+)+$")
BASE64_EDGE = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")


PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "phone": re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)"),
    "china_mobile": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "id_like": re.compile(r"(?<![A-Za-z0-9])\d{6}[- ]?\d{4,}(?![A-Za-z0-9])"),
}

DEFAULT_EXTS = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".html", ".css", ".js", ".py"
}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts:
            continue
        if path.suffix.lower() not in DEFAULT_EXTS:
            continue
        yield path


def scan_text(text: str, denylist: list[str]):
    findings = []
    for name, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            value = match.group(0)
            normalized = re.sub(r"\D", "", value)
            prev_char = text[match.start() - 1] if match.start() > 0 else ""
            next_char = text[match.end()] if match.end() < len(text) else ""
            if name == "email" and value.lower().endswith("@example.com"):
                continue
            if name in {"phone", "china_mobile"} and DATE_RANGE.fullmatch(value.strip()):
                continue
            if name == "phone" and ("." in value or "\n" in value):
                continue
            if name == "phone" and (len(normalized) < 10 or EXAMPLE_US_555.fullmatch(value.strip())):
                continue
            if name in {"phone", "id_like"} and (prev_char in BASE64_EDGE or next_char in BASE64_EDGE):
                continue
            if name in {"phone", "china_mobile", "id_like"} and normalized and set(normalized) == {"0"}:
                continue
            findings.append((name, value))
    for term in denylist:
        if term and term in text:
            findings.append(("denylist", term))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--deny", action="append", default=[], help="Term that must not appear")
    args = parser.parse_args()

    failed = False
    for path in iter_files(args.root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        findings = scan_text(text, args.deny)
        if not findings:
            continue
        failed = True
        rel = path.relative_to(args.root)
        print(f"{rel}:")
        for kind, value in findings[:20]:
            print(f"  - {kind}: {value}")
        if len(findings) > 20:
            print(f"  - ... {len(findings) - 20} more")
    if failed:
        print("PII audit failed.")
        return 1
    print("PII audit passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
