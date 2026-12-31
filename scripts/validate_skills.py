#!/usr/bin/env python3
"""Validate repository-owned WEBNEXA engineering skill documents."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1] / "docs" / "engineering" / "skills"
SKILLS = ROOT / "skills"
REQUIRED = ("## Purpose", "## Responsibilities", "## Workflow", "## Deliverables", "## Safety")
errors = []
files = sorted(SKILLS.glob("*/SKILL.md")) if SKILLS.exists() else []
if not files:
    print("SKILLS_VALIDATION=SKIPPED: no skill modules imported yet")
    sys.exit(0)

names = {}
for path in files:
    text = path.read_text(encoding="utf-8")
    rel = path.parent.name
    if not text.startswith("---\n"):
        errors.append(f"{path}: missing YAML frontmatter")
    else:
        end = text.find("\n---", 4)
        if end < 0:
            errors.append(f"{path}: unterminated YAML frontmatter")
        else:
            front = text[4:end]
            match = re.search(r"(?m)^name:\\s*([a-z0-9-]+)\\s*$", front)
            if not match:
                errors.append(f"{path}: missing/invalid name")
            else:
                name = match.group(1)
                if name in names:
                    errors.append(f"{path}: duplicate name '{name}' also in {names[name]}")
                names[name] = path
                if name != rel:
                    errors.append(f"{path}: directory '{rel}' does not match name '{name}'")
    for heading in REQUIRED:
        if heading not in text:
            errors.append(f"{path}: missing section {heading}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"SKILLS_VALIDATION=PASS modules={len(files)}")
