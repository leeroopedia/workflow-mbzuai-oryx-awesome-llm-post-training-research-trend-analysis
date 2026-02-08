# LLM Post-Training Research Trend Analysis

> Analyze and visualize publication trends for LLM post-training research topics using the Semantic Scholar API.

## Overview

### What is this?

A pipeline that measures how research interest in specific LLM post-training topics has evolved over time. It reads a set of categorized research keywords, queries Semantic Scholar for yearly publication counts, and produces bar charts alongside structured data exports (JSON and Excel).

### Why use this?

Manually tracking how many papers appear each year across dozens of research keywords is tedious and error-prone. This workflow automates the data collection and visualization, giving you quantitative evidence of emerging trends, peak interest periods, and declining topics -- useful for survey paper introductions, literature reviews, or research planning.

### When to use this?

Use this when you have a set of research keywords (e.g., "RLHF", "Direct Preference Optimization", "Monte Carlo Tree Search for LLM Reasoning") and want to understand how publication volume has changed year-over-year.

**Example use cases:**

- Building the "research trends" section of a survey paper
- Identifying which sub-topics within LLM post-training are gaining momentum
- Comparing publication volume across different research categories over time

---

## Quick Start

### Prerequisites

- Python 3.10+
- Internet access (for Semantic Scholar API calls)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-mbzuai-oryx-awesome-llm-post-training-research-trend-analysis.git
cd workflow-mbzuai-oryx-awesome-llm-post-training-research-trend-analysis
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run with default settings and sample keywords
python scripts/run_analysis.py

# Use a custom keywords CSV
python scripts/run_analysis.py --keywords path/to/your_keywords.csv

# Specify a different year range
python scripts/run_analysis.py --year-start 2018 --year-end 2025

# Use a custom config file
python scripts/run_analysis.py --config config/default.yaml
```

Results are written to the `results/` directory by default.

---

## Project Structure

```
workflow-mbzuai-oryx-awesome-llm-post-training-research-trend-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Pipeline configuration (API, chart, year range)
├── data/
│   └── sample_keywords.csv       # Sample input: categorized research keywords
├── src/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── semantic_scholar.py   # Rate-limit-aware Semantic Scholar client
│   ├── analysis/
│   │   ├── __init__.py
│   │   └── trend_analyzer.py     # Pipeline orchestrator (load → query → chart → export)
│   ├── visualization/
│   │   ├── __init__.py
│   │   └── charts.py             # Bar chart generation with matplotlib
│   └── export/
│       ├── __init__.py
│       └── writers.py            # JSON and Excel export utilities
└── scripts/
    └── run_analysis.py           # CLI entry point
```

**Why this structure?** The workflow is a data pipeline with distinct stages: API querying, analysis orchestration, visualization, and export. Separating these into their own modules makes it straightforward to modify one stage (e.g., swap the chart style) without touching the others.

---

## Configuration

All settings are controlled through `config/default.yaml`. CLI flags override config values.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `keywords_csv` | Path to the input CSV of research keywords | `data/sample_keywords.csv` |
| `year_start` | First year in the analysis range | `2020` |
| `year_end` | Last year in the analysis range | `2025` |
| `output_dir` | Directory for results (charts, JSON, Excel) | `results` |
| `api.request_delay` | Seconds between API requests (polite throttling) | `1.0` |
| `api.rate_limit_delay` | Seconds to wait on HTTP 429 before retrying | `10` |
| `api.max_retries` | Maximum retries per rate-limited request | `10` |
| `chart.bar_color` | Hex color for chart bars | `#2c7fb8` |
| `chart.fig_width` / `fig_height` | Chart dimensions in inches | `12` / `6` |

### Keywords CSV Format

The input CSV must have two columns:

```csv
Category,Research Keyword
Advanced RL for LLMs,RLHF Scalability
Reward Modeling & Optimization,Process Reward Modeling
```

- **Category**: Grouping label (used in chart titles and for organization)
- **Research Keyword**: The exact query string sent to Semantic Scholar

---

## Detailed Usage

### Step-by-Step Guide

1. **Prepare keywords**: Create or edit a CSV file with your research keywords. See `data/sample_keywords.csv` for the format.

2. **Configure the pipeline** (optional): Edit `config/default.yaml` to adjust year range, API throttling, or chart styling.

3. **Run the analysis**:
   ```bash
   python scripts/run_analysis.py --keywords data/sample_keywords.csv
   ```

4. **Review outputs** in the `results/` directory:
   - `research_trends.json` -- structured data with yearly counts per keyword
   - `research_trends.xlsx` -- Excel workbook with one sheet per keyword
   - `Publication_Trend_*.png` -- one bar chart per keyword

### Outputs

| File | Description |
|------|-------------|
| `results/research_trends.json` | JSON mapping each keyword to its category and yearly paper counts |
| `results/research_trends.xlsx` | Multi-sheet Excel workbook (one sheet per keyword, columns: Year, Papers Published) |
| `results/Publication_Trend_<keyword>.png` | Bar chart showing papers published per year |

### Advanced Options

```bash
# Override output directory
python scripts/run_analysis.py --output-dir /tmp/my_results

# Combine multiple overrides
python scripts/run_analysis.py \
    --keywords data/sample_keywords.csv \
    --year-start 2018 \
    --year-end 2025 \
    --output-dir results_extended
```

---

## References

- [Awesome-LLM-Post-training](https://github.com/mbzuai-oryx/Awesome-LLM-Post-training) -- Source repository with curated LLM post-training resources
- [Semantic Scholar API](https://api.semanticscholar.org/) -- Free academic paper search API
- [A Survey on Post-training of Large Language Models](https://arxiv.org/abs/2502.21321) -- Companion survey paper

---

## License

This project is provided for academic and research purposes. See the source repository for licensing details.
