"""
Trend analysis orchestrator.

Coordinates the end-to-end pipeline: loads keywords, queries the API for yearly
publication counts, generates visualizations, and exports results.
"""

import logging
import os
from typing import Any, Dict, List

import pandas as pd

from src.api.semantic_scholar import SemanticScholarClient
from src.export.writers import save_json, save_excel
from src.visualization.charts import save_trend_chart

logger = logging.getLogger(__name__)


def load_keywords(csv_path: str) -> pd.DataFrame:
    """Load research keywords from a CSV file.

    Args:
        csv_path: Path to the CSV with columns ``Category`` and ``Research Keyword``.

    Returns:
        DataFrame with one row per keyword.

    Raises:
        FileNotFoundError: If csv_path does not exist.
        ValueError: If required columns are missing.
    """
    if not os.path.isfile(csv_path):
        raise FileNotFoundError(f"Keywords CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)
    required = {"Category", "Research Keyword"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Keywords CSV is missing columns: {missing}")

    logger.info("Loaded %d keywords from %s", len(df), csv_path)
    return df


def run_analysis(
    keywords_df: pd.DataFrame,
    years: List[int],
    client: SemanticScholarClient,
    output_dir: str,
    chart_config: Dict[str, Any],
) -> Dict[str, Any]:
    """Run the full trend analysis pipeline.

    For each keyword, queries yearly publication counts, generates a bar chart,
    and progressively saves results to JSON. After all keywords are processed,
    exports a consolidated Excel workbook.

    Args:
        keywords_df: DataFrame with ``Category`` and ``Research Keyword`` columns.
        years: List of years to query (e.g., [2020, 2021, ..., 2025]).
        client: Configured Semantic Scholar API client.
        output_dir: Directory to write results into.
        chart_config: Visualization parameters (fig_width, fig_height, bar_color, etc.).

    Returns:
        Dictionary mapping each keyword to its category and yearly data.
    """
    os.makedirs(output_dir, exist_ok=True)
    json_path = os.path.join(output_dir, "research_trends.json")

    results: Dict[str, Any] = {}

    total_keywords = len(keywords_df)
    for idx, (_, row) in enumerate(keywords_df.iterrows(), start=1):
        category = row["Category"]
        keyword = row["Research Keyword"]
        logger.info(
            "[%d/%d] Processing keyword: '%s' (category: '%s')",
            idx, total_keywords, keyword, category,
        )

        # Query yearly counts
        counts: List[int] = []
        for year in years:
            logger.debug("  Fetching count for year=%d keyword='%s'", year, keyword)
            count = client.get_paper_count(keyword, year)
            counts.append(count)
            client.wait()

        # Build structured data for this keyword
        data_for_keyword = [
            {"Year": year, "Papers Published": count}
            for year, count in zip(years, counts)
        ]
        results[keyword] = {
            "Category": category,
            "Data": data_for_keyword,
        }

        # Progressive JSON save
        save_json(results, json_path)
        logger.info("  Saved progressive results to %s", json_path)

        # Generate and save bar chart
        chart_path = os.path.join(
            output_dir,
            f"Publication_Trend_{keyword.replace(' ', '_')}.png",
        )
        save_trend_chart(
            years=years,
            counts=counts,
            keyword=keyword,
            category=category,
            output_path=chart_path,
            **chart_config,
        )
        logger.info("  Saved chart to %s", chart_path)

    # Export consolidated Excel
    excel_path = os.path.join(output_dir, "research_trends.xlsx")
    save_excel(results, excel_path)
    logger.info("Exported Excel workbook to %s", excel_path)

    logger.info(
        "Analysis complete: %d keywords processed, results in %s",
        total_keywords, output_dir,
    )
    return results
