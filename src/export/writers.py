"""
Data export utilities for JSON and Excel formats.

Provides functions to persist trend analysis results as structured JSON
and as a multi-sheet Excel workbook.
"""

import json
import logging
from typing import Any, Dict

import pandas as pd

logger = logging.getLogger(__name__)


def save_json(results: Dict[str, Any], path: str) -> None:
    """Write the results dictionary to a JSON file.

    Args:
        results: Mapping of keyword -> {"Category": str, "Data": list[dict]}.
        path: Output file path.
    """
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)


def save_excel(results: Dict[str, Any], path: str) -> None:
    """Export results to a multi-sheet Excel workbook.

    Each keyword becomes a separate worksheet with columns ``Year`` and
    ``Papers Published``. Sheet names are truncated to 31 characters
    (Excel's limit).

    Args:
        results: Mapping of keyword -> {"Category": str, "Data": list[dict]}.
        path: Output .xlsx file path.
    """
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for keyword, info in results.items():
            df = pd.DataFrame(info["Data"])
            sheet_name = keyword[:31]
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    logger.info("Excel workbook written to %s (%d sheets)", path, len(results))
