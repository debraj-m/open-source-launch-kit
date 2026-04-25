# Open Source Launch Kit

**Make any repository launch-ready in one command.**

Open Source Launch Kit audits a project for the public-facing files that make an
open-source repo feel trustworthy: README, license, contributing guide, security
policy, CI, issue templates, PR template, `.gitignore`, and packaging metadata.

It can also create the missing files for you.

## Why

A lot of useful projects never get traction because the repo looks unfinished.

This tool answers:

> Is this repo ready for strangers to use, trust, and contribute to?

## Install

```bash
git clone https://github.com/debraj-m/open-source-launch-kit.git
cd open-source-launch-kit
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Quick Start

Audit a repo:

```bash
open-source-launch-kit audit .
```

Example output:

```text
score: 65/100
missing:
  - SECURITY.md (10 pts): responsible disclosure guidance
  - .github/pull_request_template.md (5 pts): consistent pull requests
```

Create missing files:

```bash
open-source-launch-kit init .
```

Initialize a new project:

```bash
open-source-launch-kit init my-new-tool
```

JSON output:

```bash
open-source-launch-kit audit . --json
open-source-launch-kit init . --json
```

Overwrite existing generated files:

```bash
open-source-launch-kit init . --force
```

## What It Checks

The launch score is based on:

- `README.md`
- `LICENSE`
- `CONTRIBUTING.md`
- `SECURITY.md`
- `.github/workflows/ci.yml`
- `.github/ISSUE_TEMPLATE/bug_report.md`
- `.github/ISSUE_TEMPLATE/feature_request.md`
- `.github/pull_request_template.md`
- `.gitignore`
- `pyproject.toml`

## Safety

`init` does not overwrite existing files unless you pass `--force`.

That makes it safe to run inside an existing repo:

```bash
open-source-launch-kit init .
```

## Local Checks

```bash
pip install -e .
python -m unittest discover -s tests
open-source-launch-kit audit .
```

## Roadmap

- Repo topic suggestions
- README scoring
- Language-specific templates
- GitHub repo settings checklist
- `--dry-run` mode

## License

MIT. See [LICENSE](LICENSE).
