# Offline research environment

The Windows x64 research interpreter lives in the ignored project directory `.venv`. It uses CPython 3.13. Run from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe -I -B scripts/offline_research.py check
.\.venv\Scripts\python.exe -I -B scripts/offline_research.py test
```

The check verifies interpreter and package locations, pinned versions, imports, the live trading flag and rejection of Python socket creation. The test command runs a focused offline suite. It does not connect to a broker, install scheduled tasks or qualify a strategy.

For a fresh environment, use a trusted CPython 3.13 x64 installation, create a virtual environment with pip and place the ten matching wheel archives in `.venv/wheelhouse`. Keep an external copy of the wheelhouse for offline rebuilds. The lock records SHA-256 hashes from this machine's wheel cache. They identify the exact archives used locally and do not independently authenticate their publishers.

```powershell
.\.venv\Scripts\python.exe -I -B scripts/offline_research.py install
```

Installation uses the local wheelhouse only, rejects mismatched hashes, and skips source builds, dependency discovery and pip version checks. The launcher disables user-site packages, automatic pytest plugin loading and broker vault access. The Python audit hook rejects socket operations and external process launches during the guarded command. This does not cover native extensions, operating-system processes, editor telemetry or interpreter startup. Enforce any system-wide network restrictions separately. The broker collector and frozen evaluator keep their existing environments and configurations.
