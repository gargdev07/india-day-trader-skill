# Reproducibility and attribution

This repository is an India-market port of [Jake Schincariol’s day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill). The original workflow and skill structure are credited in the README. The port adapts exchange calendars, symbols, costs, market data and broker interfaces for NSE workflows. The repository’s MIT license and upstream attribution should accompany redistributions.

## Upstream comparison

The upstream tree at [3d0f4ef](https://github.com/Jakeschincariol/day-trader-skill/tree/3d0f4ef6986f4984b7c6bd46f7ff4f87744c3abd) was compared by Git blob hash with the port during the December 2026 review. Of 85 upstream files, 34 shared paths differed and 51 were absent. The port had 670 additional paths. These counts describe the compared trees and do not establish individual authorship.

| Area | Evidence in the port |
|---|---|
| Adapted skill interfaces | `trader-scanner/SKILL.md`, `trader-broker/ticket.py` |
| Exchange and cost configuration | `config/calendar/nse.json`, `config/costs/` |
| Shared research and risk code | `india_quant/research/`, `india_quant/risk/` |
| Validation and safeguards | `BACKTEST_VALIDATION.md`, `RISK_MANAGEMENT.md`, `tests/` |

Individual contributions require confirmation from commit history or the contributor. The comparison establishes differences from upstream only.

## Offline checks

Use Python 3.10 or newer from the repository root. The core uses the standard library. Optional research, dashboard and feed dependencies are listed in `pyproject.toml`.

```bash
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -e .
python -m pip install numpy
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
