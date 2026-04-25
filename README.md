# CS Demo Analyzer

An automated CS (Counter-Strike) demo data analysis and match report generation tool.

## Overview

This project parses `.dem` files using the `awpy` library, breaking down every single metric into independent Python scripts. Each script executes independently and returns standardized dictionary data. A main controller aggregates all outputs into a complete JSON, which is then fed to a Large Language Model (LLM) API to generate natural language match reports.

## Architecture

The project follows a **highly granular micro-module design**:

- **core/**: Core logic - parser (demo parsing via awpy) and aggregator (dynamic module loading)
- **metrics/**: Independent metric algorithms, each as a separate Python file
  - `team/`: Team-level metrics (map control, advantage conversion, eco win rate, etc.)
  - `player/`: Player-level metrics (K/D, ADR, KAST, clutch win rate, etc.)
  - `utility/`: Utility effectiveness (blind time, area denial, entry conversion, etc.)
  - `tactical/`: Tactical effectiveness (zone control, default vs execute, fake attacks, etc.)
- **llm_generator.py**: Reads aggregated JSON and calls LLM API for report generation
- **main.py**: Entry point orchestrating the full pipeline

## Quick Start

```bash
pip install -r cs_demo_analyzer/requirements.txt
python cs_demo_analyzer/main.py --demo path/to/demo.dem
```

## Module Contract

Each metric script must expose an `analyze(parsed_data: dict) -> dict` function. The input is a dictionary of Pandas DataFrames (kills, rounds, damages, etc.) from awpy parsing. Output must be a pure Python dictionary with native types (no `np.float64` or `pd.Series`).

## Tech Stack

- Python 3.10+
- [awpy](https://github.com/pnxenopoulos/awpy) - Demo parsing
- pandas / numpy - Data processing
- OpenAI / Anthropic / Gemini API - Report generation
