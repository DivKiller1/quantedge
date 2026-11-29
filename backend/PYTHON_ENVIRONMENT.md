# QuantEdge Python environment

## Supported baseline

QuantEdge backend development and Docker runtime target **CPython 3.13**.

Use newer Python versions for other work if desired, but create the QuantEdge virtual environment explicitly with 3.13 on Windows:

```powershell
py -V:3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Dependency layers

- `requirements/core.txt`: API, database, cache, data connectors, operational utilities.
- `requirements/ml.txt`: core + scientific/quant/ML stack used by current model modules.
- `requirements/nlp.txt`: ML + heavyweight Transformers/PyTorch NLP/deep-learning extras.
- `requirements/dev.txt`: ML + test/lint tooling.
- `requirements.txt`: compatibility entry point; currently installs `requirements/ml.txt`.

This split prevents a basic API/runtime install from requiring PyTorch and Transformers.

## Why Python 3.13

The original dependency set mixed older pins (`numpy<1.24`, `scikit-learn==1.4.0`, `torch==2.2.0`) that predated Python 3.13 support. The V1.1 environment modernizes the scientific baseline while avoiding an unnecessary rewrite of the existing application.

## PyTorch on Windows

For CPU-only local work, prefer the official PyTorch CPU index when installing/reinstalling Torch:

```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
```

The application must not require Torch merely to boot the FastAPI API. Deep-learning features should remain optional/lazy-loaded.
