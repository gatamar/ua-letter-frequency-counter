#!/usr/bin/env python3
"""Render a histogram from Ukrainian letter frequency JSON files."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import List, Tuple

import matplotlib.pyplot as plt
import numpy as np

UKRAINIAN_LETTERS = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
logger = logging.getLogger(__name__)


def load_frequency(path: Path) -> Tuple[str, List[float]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        logger.error("Invalid JSON in %s: %s", path, exc)
        raise

    if not isinstance(data, dict) or not data:
        raise ValueError(f"JSON root must be a non-empty object: {path}")

    if len(data) != 1:
        raise ValueError(
            f"JSON must contain exactly one book entry (found {len(data)}): {path}"
        )

    book_name, payload = next(iter(data.items()))
    if not isinstance(payload, dict) or "frequency" not in payload:
        raise ValueError(f"Missing 'frequency' key for book '{book_name}': {path}")

    frequency = payload["frequency"]
    if not isinstance(frequency, dict):
        raise ValueError(f"'frequency' must be an object for book '{book_name}': {path}")

    values: List[float] = []
    for letter in UKRAINIAN_LETTERS:
        entry = frequency.get(letter)
        if isinstance(entry, dict) and "percentage" in entry:
            values.append(float(entry["percentage"]))
        else:
            values.append(0.0)

    return book_name, values


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a histogram image from Ukrainian frequency JSON files."
    )
    parser.add_argument(
        "json_paths",
        nargs="+",
        help="Path(s) to JSON files produced by epub_ua_letter_frequency.py",
    )
    parser.add_argument(
        "--output",
        default="ua-frequency-histogram.png",
        help="Output image path (default: ua-frequency-histogram.png)",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Optional chart title",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        type=str.upper,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level, logging.INFO),
        format="%(levelname)s: %(message)s",
    )

    paths = [Path(path) for path in args.json_paths]
    for path in paths:
        if not path.is_file():
            logger.error("JSON file does not exist: %s", path)
            return 2

    series: List[Tuple[str, List[float]]] = []
    for path in paths:
        try:
            series.append(load_frequency(path))
        except (ValueError, json.JSONDecodeError) as exc:
            logger.error("Failed to load %s: %s", path, exc)
            return 2

    letters = list(UKRAINIAN_LETTERS)
    x = np.arange(len(letters))
    num_books = len(series)
    width = 0.8 / num_books

    fig_width = max(10, len(letters) * 0.35)
    fig, ax = plt.subplots(figsize=(fig_width, 6))

    cmap = plt.get_cmap("tab10")
    for idx, (book_name, values) in enumerate(series):
        offset = (idx - (num_books - 1) / 2) * width
        color = cmap(idx % cmap.N)
        ax.bar(x + offset, values, width=width, label=book_name, color=color)

    ax.set_xticks(x)
    ax.set_xticklabels(letters, fontsize=10)
    ax.set_ylabel("Percentage")
    ax.set_xlabel("Letter")
    if args.title:
        ax.set_title(args.title)
    ax.legend()
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", linestyle="--", alpha=0.3)

    output_path = Path(args.output)
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    logger.info("Histogram saved to: %s", output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
