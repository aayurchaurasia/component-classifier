# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

`prepare_data.py` splits images of electronic components from `data/raw/<class>/` into `data/split/<train|val|test>/<class>/` (70/15/15, stratified, fixed seed). It deletes and rebuilds `data/split` on each run and must never change `data/raw`. Both `data/` and `models/` are gitignored. There is no model or training code yet.

## Commands

Python 3.12, with a virtualenv in `.venv` (gitignored). From PowerShell:

```powershell
python -m venv .venv                                      # only if .venv is missing
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest                            # all tests
.venv\Scripts\python -m ruff check .                      # lint
.venv\Scripts\python prepare_data.py                      # rebuild data/split
.venv\Scripts\python -m pytest path\to\test_file.py::test_name   # single test
```

`pytest.ini` puts the repo root on `sys.path`, which matters because the project is not an installable package.

## Rules

- Use Python 3.12.
- Add type hints to every function.
- Explain any ML concept you use in a code comment.
