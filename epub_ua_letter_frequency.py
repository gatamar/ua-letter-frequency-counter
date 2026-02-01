#!/usr/bin/env python3
"""Compute Ukrainian letter frequencies from an EPUB file."""

from __future__ import annotations

import argparse
import json
import logging
import sys
import zipfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable, List

UKRAINIAN_LETTERS = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
UKRAINIAN_SET = set(UKRAINIAN_LETTERS)
WORD_JOINERS = {"'", "’", "ʼ", "-"}
HTML_EXTENSIONS = (".xhtml", ".html", ".htm")
logger = logging.getLogger(__name__)


class TextExtractor(HTMLParser):
    """Extracts visible text from HTML, skipping script/style content."""

    def __init__(self) -> None:
        super().__init__()
        self._parts: List[str] = []
        self._skip = False

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[override]
        if tag.lower() in {"script", "style"}:
            self._skip = True

    def handle_endtag(self, tag: str) -> None:  # type: ignore[override]
        if tag.lower() in {"script", "style"}:
            self._skip = False

    def handle_data(self, data: str) -> None:  # type: ignore[override]
        if not self._skip and data:
            self._parts.append(data)

    def get_text(self) -> str:
        return " ".join(self._parts)


def decode_html(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1251", errors="replace")


def extract_text(html: str) -> str:
    parser = TextExtractor()
    parser.feed(html)
    return parser.get_text()


def iter_tokens(text: str) -> Iterable[str]:
    token_chars: List[str] = []
    for ch in text:
        if ch.isalpha() or ch in WORD_JOINERS:
            token_chars.append(ch)
        else:
            if token_chars:
                yield "".join(token_chars)
                token_chars = []
    if token_chars:
        yield "".join(token_chars)


def update_counts(text: str, counts: dict[str, int], skipped: Counter) -> int:
    total_letters = 0
    for token in iter_tokens(text):
        letters = [ch.lower() for ch in token if ch.isalpha()]
        if not letters:
            continue
        if all(ch in UKRAINIAN_SET for ch in letters):
            for ch in letters:
                counts[ch] += 1
                total_letters += 1
        else:
            skipped[token.lower()] += 1
    return total_letters


def build_output_path(epub_path: Path) -> Path:
    return epub_path.with_suffix(".ua-letter-frequency.json")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute Ukrainian letter frequencies from an EPUB file."
    )
    parser.add_argument("epub_path", help="Path to the EPUB file")
    parser.add_argument(
        "--log-level",
        default="INFO",
        type=str.upper,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO).",
    )
    parser.add_argument(
        "--show-skipped",
        action="store_true",
        help="Log the list of skipped words.",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level, logging.INFO),
        format="%(levelname)s: %(message)s",
    )

    epub_path = Path(args.epub_path)
    if epub_path.suffix.lower() != ".epub":
        logger.error("Input file is not an EPUB (.epub).")
        return 2
    if not epub_path.is_file():
        logger.error("Input file does not exist.")
        return 2
    if not zipfile.is_zipfile(epub_path):
        logger.error("Input file is not a valid EPUB (zip).")
        return 2

    counts = {letter: 0 for letter in UKRAINIAN_LETTERS}
    skipped = Counter()
    total_letters = 0

    with zipfile.ZipFile(epub_path) as zf:
        html_files = [
            name
            for name in zf.namelist()
            if name.lower().endswith(HTML_EXTENSIONS)
        ]
        logger.debug("Found %d HTML files in EPUB.", len(html_files))
        for name in html_files:
            logger.debug("Processing content file: %s", name)
            raw = zf.read(name)
            html = decode_html(raw)
            text = extract_text(html)
            total_letters += update_counts(text, counts, skipped)

    output_path = build_output_path(epub_path)
    frequency = {}
    for letter in UKRAINIAN_LETTERS:
        count = counts[letter]
        percentage = (count / total_letters * 100) if total_letters else 0.0
        frequency[letter] = {"total": count, "percentage": round(percentage, 6)}

    data = {epub_path.stem: {"frequency": frequency}}

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    logger.info("JSON saved to: %s", output_path)
    logger.info("Total letters counted: %d", total_letters)

    if args.show_skipped:
        if skipped:
            logger.info("Skipped words (contain non-Ukrainian letters):")
            for word, count in skipped.most_common():
                logger.info("%s\t%d", word, count)
        else:
            logger.info("Skipped words: none")
    else:
        if skipped:
            logger.info(
                "Skipped words: %d unique (use --show-skipped to list).",
                len(skipped),
            )
        else:
            logger.info("Skipped words: none")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
