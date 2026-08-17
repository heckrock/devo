#!/usr/bin/env python3
"""Validate the Devo Agent Skill package structure and content."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "references/biblical-methodology.md",
    "references/theological-framework.md",
    "references/bible-canon.md",
    "references/response-patterns.md",
    "references/theological-traditions.md",
    "templates/devotional.md",
    "templates/bible-study.md",
    "templates/verse-study.md",
    "templates/topical-study.md",
    "scripts/validate.py",
    "tests/test_cases.md",
]

PLACEHOLDER_PATTERNS = [
    r"\bTODO\b",
    r"\bFIXME\b",
    r"\bTBD\b",
    r"\[placeholder\]",
    r"lorem ipsum",
    r"your text here",
    r"coming soon",
]

OT_BOOKS = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy",
    "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles",
    "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
    "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah",
    "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
    "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah",
    "Haggai", "Zechariah", "Malachi",
]

NT_BOOKS = [
    "Matthew", "Mark", "Luke", "John", "Acts", "Romans",
    "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians",
    "1 Timothy", "2 Timothy", "Titus", "Philemon", "Hebrews", "James",
    "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude",
    "Revelation",
]


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    block = text[3:end].strip()
    data: dict[str, str] = {}
    for line in block.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def check_placeholders(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    # Allow documenting that TODOs are disallowed / avoided
    for pattern in PLACEHOLDER_PATTERNS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            snippet = text[max(0, match.start() - 40) : match.end() + 40]
            if "Do not leave TODOs" in snippet or "no TODO" in snippet.lower():
                continue
            if path.name == "validate.py" and "PLACEHOLDER" in path.read_text(encoding="utf-8")[:500]:
                # patterns list itself contains TODO tokens as regex — skip self
                if "PLACEHOLDER_PATTERNS" in text[max(0, match.start() - 80) : match.start()]:
                    continue
            # Skip the validator's own pattern definitions
            if path.name == "validate.py" and re.search(
                r'PLACEHOLDER_PATTERNS|r"\\\\bTODO',
                text[max(0, match.start() - 120) : match.start() + 20],
            ):
                continue
            fail(errors, f"Possible placeholder in {path.relative_to(ROOT)}: matched {pattern!r}")


def check_canon(errors: list[str]) -> None:
    canon_path = ROOT / "references" / "bible-canon.md"
    text = canon_path.read_text(encoding="utf-8")
    missing = [b for b in OT_BOOKS + NT_BOOKS if b not in text]
    if missing:
        fail(errors, f"Canon missing books: {', '.join(missing)}")
    if "66" not in text and "sixty-six" not in text.lower():
        fail(errors, "bible-canon.md should mention 66-book canon")
    # Count unique book mentions roughly
    found_ot = sum(1 for b in OT_BOOKS if b in text)
    found_nt = sum(1 for b in NT_BOOKS if b in text)
    if found_ot != 39:
        fail(errors, f"Expected 39 OT books present, found {found_ot}")
    if found_nt != 27:
        fail(errors, f"Expected 27 NT books present, found {found_nt}")


def check_skill_behavior(errors: list[str]) -> None:
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    required_phrases = [
        ("reflective", "Reflective questions should be part of behavior"),
        ("66", "66-book canon should be referenced"),
        ("Scripture", "Scripture primacy should be clear"),
        ("API.Bible", "API.Bible / Composio integration should be documented"),
        ("search_scripture", "Bible tool abstraction should include search_scripture"),
        ("get_passage", "Bible tool abstraction should include get_passage"),
    ]
    for needle, msg in required_phrases:
        if needle.lower() not in skill.lower() and needle not in skill:
            # case-sensitive fallback already handled; try casefold
            if needle.casefold() not in skill.casefold():
                fail(errors, msg)

    banned = [
        "You are an OpenAI model",
        "Use Claude's reasoning",
        "Use Gemini's capabilities",
        "disable-model-invocation: true",
    ]
    for phrase in banned:
        if phrase in skill:
            fail(errors, f"SKILL.md must not contain: {phrase!r}")


def main() -> int:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        path = ROOT / rel
        if not path.is_file():
            fail(errors, f"Missing required file: {rel}")

    skill_path = ROOT / "SKILL.md"
    if skill_path.is_file():
        text = skill_path.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if fm is None:
            fail(errors, "SKILL.md missing valid YAML frontmatter")
        else:
            if fm.get("name") != "devo":
                fail(errors, f"Frontmatter name must be 'devo', got {fm.get('name')!r}")
            if not fm.get("description"):
                fail(errors, "Frontmatter description is missing")
            if "disable-model-invocation" in fm and fm["disable-model-invocation"].lower() == "true":
                fail(errors, "disable-model-invocation must not be true")

    if (ROOT / "references" / "bible-canon.md").is_file():
        check_canon(errors)

    check_skill_behavior(errors)

    # Placeholder scan (skip validate.py pattern list carefully)
    for rel in REQUIRED_FILES:
        path = ROOT / rel
        if not path.is_file():
            continue
        if path.name == "validate.py":
            continue
        text = path.read_text(encoding="utf-8")
        for pattern in PLACEHOLDER_PATTERNS:
            if re.search(pattern, text, flags=re.IGNORECASE):
                # Allow README documenting external API key config
                if pattern.lower() in (r"\btodo\b",) and "API key" in text:
                    # still fail real TODOs
                    for m in re.finditer(pattern, text, flags=re.IGNORECASE):
                        ctx = text[max(0, m.start() - 60) : m.end() + 60]
                        if "Do not leave TODOs" in ctx:
                            continue
                        fail(errors, f"Possible placeholder in {rel}: {pattern}")
                        break
                else:
                    for m in re.finditer(pattern, text, flags=re.IGNORECASE):
                        ctx = text[max(0, m.start() - 60) : m.end() + 60]
                        if "Do not leave TODOs" in ctx:
                            continue
                        fail(errors, f"Possible placeholder in {rel}: matched {pattern}")
                        break

    if errors:
        print("Devo validation FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("Devo validation OK")
    print(f"  Root: {ROOT}")
    print(f"  Files checked: {len(REQUIRED_FILES)}")
    print(f"  Canon: 39 OT + 27 NT = 66")
    return 0


if __name__ == "__main__":
    sys.exit(main())
