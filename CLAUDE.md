# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

As of the initial setup, this repository has no source code or tests: only a title-only `README.md`, a Python `.gitignore`, and `requirements.txt` (pytest, unpinned). There is no architecture, package layout, linter, or build configuration yet. What "component" means here and how classification should work are not documented, so ask rather than assume. Replace this section with an architecture overview once code exists.

## Commands

Python 3.12, with a virtualenv in `.venv` (gitignored). From PowerShell:

```powershell
python -m venv .venv                                      # only if .venv is missing
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest                            # all tests
.venv\Scripts\python -m pytest path\to\test_file.py::test_name   # single test
```

Running pytest as `python -m pytest` puts the repo root on `sys.path`, which matters because the project is not an installable package.

## Rules

- Use Python 3.12.
- Add type hints to every function.
- Explain any ML concept you use in a code comment.
