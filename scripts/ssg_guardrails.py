#!/usr/bin/env python3
"""Diff-only policy and secret scanner. No network calls and no credentials."""
from __future__ import annotations
import argparse
import re
import subprocess
import sys
from pathlib import Path

BANNED_COPY = (
    "electro" + "lysis",
    "h2" + " gas",
    "hydrogen" + " gas",
    "gas to the " + "engine",
    "bub" + "bler",
    "whop" + ".com",
)
LINKEDIN_RESTRICTED = "stanley" + " meyer"
SECRET_PATTERNS = (
    re.compile(r"\bsk_(?:live|test)_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\brk_(?:live|test)_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bwhsec_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bhf_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b"),
    re.compile(r"(?i)\b(?:password|api[_-]?key|service[_-]?role[_-]?key)\s*[:=]\s*['\"][^'\"]{16,}['\"]"),
)
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yml", ".yaml", ".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".css", ".sql", ".toml", ".ini", ".sh"}
SELF_PATH = "scripts/ssg_guardrails.py"

def changed_added_lines(base: str) -> list[tuple[str, str]]:
    if not base or base == "0000000000000000000000000000000000000000":
        raise ValueError("A valid base commit SHA is required.")
    proc = subprocess.run(
        ["git", "diff", "--no-ext-diff", "--unified=0", f"{base}...HEAD", "--"],
        check=False, capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode:
        raise RuntimeError(proc.stderr.strip() or "git diff failed")
    path = ""
    additions: list[tuple[str, str]] = []
    for line in proc.stdout.splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
            continue
        if line.startswith("+++ ") or line.startswith("--- "):
            continue
        if line.startswith("+") and not line.startswith("+++"):
            additions.append((path, line[1:]))
    return additions

def inspect_additions(additions: list[tuple[str, str]]) -> list[str]:
    errors: list[str] = []
    for path, line in additions:
        if path == SELF_PATH or Path(path).suffix.lower() not in TEXT_SUFFIXES:
            continue
        lowered = line.casefold()
        for term in BANNED_COPY:
            if term in lowered:
                errors.append(f"POLICY_COPY_BLOCKED: {path}")
                break
        if path.lower().startswith(("content/linkedin/", "marketing/linkedin/")) and LINKEDIN_RESTRICTED in lowered:
            errors.append(f"LINKEDIN_COPY_BLOCKED: {path}")
        if any(pattern.search(line) for pattern in SECRET_PATTERNS):
            errors.append(f"SECRET_EXPOSURE_BLOCKED: {path}")
    return sorted(set(errors))

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, help="Base commit SHA for the PR/push diff")
    args = parser.parse_args()
    try:
        findings = inspect_additions(changed_added_lines(args.base))
    except Exception as exc:
        print(f"GUARDRAIL_SCAN_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    if findings:
        print("\n".join(findings), file=sys.stderr)
        return 1
    print("SSG guardrails passed: no prohibited copy or credential patterns in added lines.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
