#!/usr/bin/env python3
"""
Research Trend Analysis - Main entry point.

Analyzes publication trends for LLM post-training research keywords by querying
yearly paper counts from Semantic Scholar and generating bar-chart visualizations.

Usage:
    python scripts/run_analysis.py
    python scripts/run_analysis.py --config config/default.yaml
    python scripts/run_analysis.py --keywords data/sample_keywords.csv
    python scripts/run_analysis.py --year-start 2018 --year-end 2025
    python scripts/run_analysis.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

# Ensure the project root is on sys.path so that `src` is importable.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from src.api.semantic_scholar import SemanticScholarClient
from src.analysis.trend_analyzer import load_keywords, run_analysis

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """Load a YAML configuration file.

    Args:
        config_path: Path to the YAML config file.

    Returns:
        Parsed configuration dictionary.
    """
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Analyze publication trends for research keywords using the "
            "Semantic Scholar API."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--config",
        default="config/default.yaml",
        help="Path to YAML configuration file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--keywords",
        default=None,
        help="Path to keywords CSV (overrides config value)",
    )
    parser.add_argument(
        "--year-start",
        type=int,
        default=None,
        help="Start year for the analysis range (overrides config value)",
    )
    parser.add_argument(
        "--year-end",
        type=int,
        default=None,
        help="End year for the analysis range (overrides config value)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory for results (overrides config value)",
    )
    args = parser.parse_args()

    # Load config
    config_path = Path(args.config)
    if config_path.is_file():
        cfg = load_config(str(config_path))
        logger.info("Loaded configuration from %s", config_path)
    else:
        logger.warning("Config file not found at %s, using defaults", config_path)
        cfg = {}

    # Resolve parameters (CLI flags override config file)
    keywords_csv = args.keywords or cfg.get("keywords_csv", "data/sample_keywords.csv")
    year_start = args.year_start or cfg.get("year_start", 2020)
    year_end = args.year_end or cfg.get("year_end", 2025)
    output_dir = args.output_dir or cfg.get("output_dir", "results")
    years = list(range(year_start, year_end + 1))

    api_cfg = cfg.get("api", {})
    chart_cfg = cfg.get("chart", {})

    logger.info("Keywords CSV: %s", keywords_csv)
    logger.info("Year range: %d - %d", year_start, year_end)
    logger.info("Output directory: %s", output_dir)

    # Load keywords
    keywords_df = load_keywords(keywords_csv)

    # Build API client
    client = SemanticScholarClient(
        base_url=api_cfg.get(
            "base_url",
            "https://api.semanticscholar.org/graph/v1/paper/search",
        ),
        user_agent=api_cfg.get(
            "user_agent",
            "ResearchTrendAnalysis/1.0 (mailto:user@example.com)",
        ),
        request_delay=api_cfg.get("request_delay", 1.0),
        rate_limit_delay=api_cfg.get("rate_limit_delay", 10),
        max_retries=api_cfg.get("max_retries", 10),
    )

    # Run analysis
    results = run_analysis(
        keywords_df=keywords_df,
        years=years,
        client=client,
        output_dir=output_dir,
        chart_config=chart_cfg,
    )

    logger.info(
        "Done. Processed %d keywords. Results saved to %s/",
        len(results),
        output_dir,
    )


if __name__ == "__main__":
    main()
