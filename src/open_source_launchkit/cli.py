from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Check:
    path: str
    points: int
    reason: str


CHECKS = [
    Check("README.md", 25, "front page for the project"),
    Check("LICENSE", 15, "legal permission to use the code"),
    Check("CONTRIBUTING.md", 10, "contributor onboarding"),
    Check("SECURITY.md", 10, "responsible disclosure guidance"),
    Check(".github/workflows/ci.yml", 15, "automated verification"),
    Check(".github/ISSUE_TEMPLATE/bug_report.md", 5, "structured bug reports"),
    Check(".github/ISSUE_TEMPLATE/feature_request.md", 5, "structured feature requests"),
    Check(".github/pull_request_template.md", 5, "consistent pull requests"),
    Check(".gitignore", 5, "keeps local noise out of git"),
    Check("pyproject.toml", 5, "Python packaging metadata"),
]


TEMPLATES = {
    "README.md": """# {name}

One sentence explaining what this project does.

## Install

```bash
pip install -e .
```

## Usage

```bash
{name} --help
```

## License

MIT. See [LICENSE](LICENSE).
""",
    "LICENSE": """MIT License

Copyright (c) 2026 Debraj Mukherjee

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""",
    "CONTRIBUTING.md": """# Contributing

Thanks for considering a contribution.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Pull Requests

- Keep changes focused.
- Add or update tests when behavior changes.
- Do not commit secrets, tokens, logs, or local environment files.
""",
    "SECURITY.md": """# Security Policy

Please do not post secrets, tokens, private logs, or customer data in public
issues.

If you find a vulnerability, open a private security advisory or contact the
maintainer directly.
""",
    ".github/workflows/ci.yml": """name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install
        run: python -m pip install -e .
      - name: Tests
        run: python -m unittest discover -s tests
""",
    ".github/ISSUE_TEMPLATE/bug_report.md": """---
name: Bug report
about: Report something broken
title: "[Bug]: "
labels: bug
---

## What happened?

## Expected behavior

## Reproduction

## Environment
""",
    ".github/ISSUE_TEMPLATE/feature_request.md": """---
name: Feature request
about: Suggest an improvement
title: "[Feature]: "
labels: enhancement
---

## Problem

## Proposed solution

## Alternatives
""",
    ".github/pull_request_template.md": """## Summary

## Testing

## Checklist

- [ ] No secrets, tokens, or private data committed
- [ ] Docs updated if behavior changed
""",
    ".gitignore": """.venv/
__pycache__/
*.pyc
*.egg-info/
dist/
build/
.env
.DS_Store
""",
    "pyproject.toml": """[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "{slug}"
version = "0.1.0"
description = "Describe this project."
readme = "README.md"
requires-python = ">=3.10"
license = {{ file = "LICENSE" }}
""",
}


def project_name(root: Path) -> str:
    return root.resolve().name


def render(template: str, root: Path) -> str:
    name = project_name(root)
    slug = name.lower().replace(" ", "-").replace("_", "-")
    return template.format(name=name, slug=slug)


def audit(path: str | Path) -> dict[str, Any]:
    root = Path(path)
    missing = []
    present = []
    score = 0
    for check in CHECKS:
        if (root / check.path).exists():
            present.append(check.path)
            score += check.points
        else:
            missing.append(
                {"path": check.path, "points": check.points, "reason": check.reason}
            )
    return {
        "path": str(root.resolve()),
        "score": score,
        "max_score": sum(check.points for check in CHECKS),
        "present": present,
        "missing": missing,
    }


def init(path: str | Path, force: bool = False) -> dict[str, Any]:
    root = Path(path)
    root.mkdir(parents=True, exist_ok=True)
    written = []
    skipped = []
    for rel, template in TEMPLATES.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and not force:
            skipped.append(rel)
            continue
        target.write_text(render(template, root), encoding="utf-8")
        written.append(rel)
    result = audit(root)
    result["written"] = written
    result["skipped"] = skipped
    return result


def print_audit(result: dict[str, Any]) -> None:
    print(f"score: {result['score']}/{result['max_score']}")
    if not result["missing"]:
        print("missing: none")
        return
    print("missing:")
    for item in result["missing"]:
        print(f"  - {item['path']} ({item['points']} pts): {item['reason']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Make any repository launch-ready for open source."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser("audit", help="Score launch readiness.")
    audit_parser.add_argument("path", nargs="?", default=".")
    audit_parser.add_argument("--json", action="store_true")

    init_parser = subparsers.add_parser("init", help="Create missing launch files.")
    init_parser.add_argument("path", nargs="?", default=".")
    init_parser.add_argument("--force", action="store_true", help="Overwrite files.")
    init_parser.add_argument("--json", action="store_true")

    args = parser.parse_args()
    result = audit(args.path) if args.command == "audit" else init(args.path, args.force)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_audit(result)
        if args.command == "init":
            print("written:", ", ".join(result["written"]) or "none")
            print("skipped:", ", ".join(result["skipped"]) or "none")


if __name__ == "__main__":
    main()
