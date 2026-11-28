# Installation guide

The current verified local installation instructions are in `README.md`, `OPEN-AND-EDIT.md`, and `deployment/README.md`.

For a future public clean-core release, the minimum supported workflow is:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py init-db
.\.venv\Scripts\python.exe manage.py setup-admin
.\.venv\Scripts\python.exe manage.py serve
```

This draft deliberately does not promise that the pre-license preview is a supported public release. Optional educational content must be installed only after its separate license/attribution requirements are reviewed.
