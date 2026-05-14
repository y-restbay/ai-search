from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {
    ".git",
    ".venv",
    ".firecrawl",
    "node_modules",
    "dist",
    "__pycache__",
}
SKIP_FILES = {
    "package-lock.json",
    "secret_guard.py",
}
PATTERNS = {
    "DeepSeek/OpenAI-style key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "Tavily key": re.compile(r"\btvly-[A-Za-z0-9_-]{20,}\b"),
    "Generic assignment secret": re.compile(
        r"(?i)\b(api[_-]?key|secret|token|password)\s*=\s*['\"][A-Za-z0-9_./+=-]{24,}['\"]"
    ),
}


def should_skip(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in SKIP_DIRS for part in relative.parts):
        return True
    if path.name in SKIP_FILES:
        return True
    if path.name == ".env" or path.name.endswith(".env"):
        return True
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf"}:
        return True
    return False


def scan_file(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []

    findings: list[str] = []
    for label, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append(f"{path.relative_to(ROOT)}:{line}: possible {label}")
    return findings


def main() -> int:
    findings: list[str] = []
    for path in ROOT.rglob("*"):
        if path.is_file() and not should_skip(path):
            findings.extend(scan_file(path))

    if findings:
        print("Potential secrets found:")
        for finding in findings:
            print(f"  - {finding}")
        return 1

    print("No obvious secrets found in scannable project files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
