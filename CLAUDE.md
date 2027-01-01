# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

This project classifies photos of electronic components into five classes: LED, microchip, solenoid, step-down-transformer and transistor.

- `prepare_data.py` splits images of electronic components from `data/raw/<class>/` into `data/split/<train|val|test>/<class>/` (70/15/15, stratified, fixed seed). It deletes and rebuilds `data/split` on each run and must never change `data/raw`.
- `notebooks/train.ipynb` fine-tunes a pretrained ResNet-18 in Google Colab and evaluates it on the test set.
- `model.pt` holds the trained weights (a state dict), and `class_names.json` holds the class names in the model's output order.
- `app.py` is the Gradio app. Its `preprocess` must match `eval_transform` in the notebook.
- `examples/` holds the app's example images, which come from the test set.
- `tests/` covers the data split and the app. CI runs ruff and pytest.
- `README.md` and `MODEL_CARD.md` report the results and known issues, and `NOTES.md` holds the author's notes.

Both `data/` and `models/` are gitignored. Keep the `torch` and `torchvision` versions the same in `requirements.txt`, `.github/workflows/ci.yml` and the README's CPU-only command.

## Commands

Python 3.12, with a virtualenv in `.venv` (gitignored). From PowerShell:

```powershell
python -m venv .venv                                      # only if .venv is missing
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest                            # all tests
.venv\Scripts\python -m ruff check .                      # lint
.venv\Scripts\python prepare_data.py                      # rebuild data/split
.venv\Scripts\python app.py                               # run the app
.venv\Scripts\python -m pytest path\to\test_file.py::test_name   # single test
```

`pytest.ini` puts the repo root on `sys.path`, which matters because the project is not an installable package.

## Rules

- Use Python 3.12.
- Add type hints to every function.
- Explain any ML concept you use in a code comment.
