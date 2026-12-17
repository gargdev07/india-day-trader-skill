# Reproducibility and attribution

This repository is an India-market port of [Jake Schincariol’s day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill). The original workflow and skill structure are credited in the README. The port adapts exchange calendars, symbols, costs, market data and broker interfaces for NSE workflows. The repository’s MIT license and upstream attribution should accompany redistributions.

## Offline checks

Use Python 3.10 or newer from the repository root. The core uses the standard library. Optional research, dashboard and feed dependencies are listed in `pyproject.toml`.

```bash
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -e .
python -m unittest discover -s tests -v
```

The test suite uses synthetic fixtures for many checks. Some research tests require the optional research dependencies, which can be installed with `python -m pip install -e ".[research]"`. Review individual tests before running them in an environment with broker access.

## Components

The skill directories contain the command instructions and entry points. Shared code lives in `india_quant`. Data adapters and calendars support the strategy and research modules. The paper broker and live bridge consume plans and risk checks. The dated rule configuration lives in `config`.

```mermaid
flowchart LR
  Skills[Skill commands] --> Data[Data and calendars]
  Data --> Research[Strategy and research]
  Research --> Risk[Risk checks]
  Risk --> Paper[Paper broker]
  Risk --> Bridge[Live bridge]
```

## Evidence and limits

See `BACKTEST_VALIDATION.md`, `DATA_SOURCE_STATUS.md`, `PAPER_TRADING_STATUS.md` and `SEBI_COMPLIANCE_STATUS.md` for the repository’s current evidence and limitations. Market-data availability and broker access are external dependencies. Offline tests do not establish a profitable strategy or authorize live orders. Keep credentials outside the repository.
