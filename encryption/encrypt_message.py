#!/usr/bin/env python3
"""Encrypt a message using a substitution cipher mapping."""

import argparse
import json
import logging
import sys
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Encrypt a message using a substitution mapping JSON."
    )
    parser.add_argument(
        "--input",
        default="plain-message.txt",
        help="Path to the plaintext message (default: plain-message.txt)",
    )
    parser.add_argument(
        "--mapping",
        default="mapping.json",
        help="Path to the JSON mapping file (default: mapping.json)",
    )
    parser.add_argument(
        "--output",
        default="encrypted-message.txt",
        help="Path to the encrypted output (default: encrypted-message.txt)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        type=str.upper,
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO).",
    )
    return parser.parse_args()


def load_mapping(path: Path) -> dict[str, str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        logger.error("Mapping file does not exist: %s", path)
        raise
    except json.JSONDecodeError as exc:
        logger.error("Invalid JSON in mapping file %s: %s", path, exc)
        raise

    if not isinstance(data, dict) or "mapping" not in data:
        raise ValueError("Mapping JSON must contain a top-level 'mapping' object.")

    mapping = data["mapping"]
    if not isinstance(mapping, dict):
        raise ValueError("'mapping' must be an object.")

    normalized: dict[str, str] = {}
    for key, value in mapping.items():
        if not isinstance(key, str) or not isinstance(value, str):
            continue
        if len(key) != 1 or len(value) != 1:
            continue
        normalized[key.lower()] = value.lower()

    return normalized


def encrypt(text: str, mapping: dict[str, str]) -> str:
    result_chars = []
    for ch in text:
        lower = ch.lower()
        if lower in mapping:
            mapped = mapping[lower]
            result_chars.append(mapped.upper() if ch.isupper() else mapped)
        else:
            result_chars.append(ch)
    return "".join(result_chars)


def main() -> int:
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level, logging.INFO),
        format="%(levelname)s: %(message)s",
    )

    input_path = Path(args.input)
    output_path = Path(args.output)
    mapping_path = Path(args.mapping)

    if not input_path.is_file():
        logger.error("Input file does not exist: %s", input_path)
        return 2

    stage_start = time.perf_counter()
    try:
        mapping = load_mapping(mapping_path)
    except (FileNotFoundError, ValueError, json.JSONDecodeError):
        return 2
    logger.info("Loaded mapping: %.3f s", time.perf_counter() - stage_start)

    stage_start = time.perf_counter()
    plaintext = input_path.read_text(encoding="utf-8")
    logger.info("Read plaintext: %.3f s", time.perf_counter() - stage_start)

    stage_start = time.perf_counter()
    ciphertext = encrypt(plaintext, mapping)
    logger.info("Encrypted message: %.3f s", time.perf_counter() - stage_start)

    stage_start = time.perf_counter()
    output_path.write_text(ciphertext, encoding="utf-8")
    logger.info("Wrote output: %.3f s", time.perf_counter() - stage_start)

    logger.info("Encrypted message saved to: %s", output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
