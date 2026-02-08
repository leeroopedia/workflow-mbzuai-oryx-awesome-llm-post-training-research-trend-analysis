"""
Publication trend chart generation.

Creates bar charts showing papers published per year for a given research keyword.
"""

import logging
from typing import List

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for server/headless use
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)


def save_trend_chart(
    years: List[int],
    counts: List[int],
    keyword: str,
    category: str,
    output_path: str,
    fig_width: float = 12,
    fig_height: float = 6,
    bar_color: str = "#2c7fb8",
    title_fontsize: int = 14,
    label_fontsize: int = 12,
) -> None:
    """Generate and save a bar chart of publication counts per year.

    Args:
        years: List of years (x-axis).
        counts: Paper counts per year (y-axis).
        keyword: Research keyword for the chart title.
        category: Category label for the chart title.
        output_path: File path to save the PNG image.
        fig_width: Figure width in inches.
        fig_height: Figure height in inches.
        bar_color: Hex color for bars.
        title_fontsize: Font size for the chart title.
        label_fontsize: Font size for axis labels.
    """
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))

    bars = ax.bar(years, counts, color=bar_color)
    ax.set_title(
        f'Publication Trend for "{keyword}" ({category})',
        fontsize=title_fontsize,
        pad=20,
    )
    ax.set_xlabel("Year", fontsize=label_fontsize)
    ax.set_ylabel("Number of Papers", fontsize=label_fontsize)
    ax.set_xticks(years)
    ax.grid(axis="y", linestyle="--", alpha=0.7)

    # Add value labels on top of each bar
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height,
            f"{height:,}",
            ha="center",
            va="bottom",
        )

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    logger.debug("Chart saved to %s", output_path)
