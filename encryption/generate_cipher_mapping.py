#!/usr/bin/env python3
"""Generate a random one-to-one substitution mapping for Ukrainian letters."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

UKRAINIAN_LETTERS = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a random one-to-one substitution mapping."
    )
    parser.add_argument(
        "--seed",
        default=None,
        help="Optional random seed for reproducible mappings.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output path for JSON mapping. Defaults to stdout.",
    )
    return parser.parse_args()


def build_mapping(seed: str | None) -> dict[str, str]:
    rng = random.Random(seed)
    letters = list(UKRAINIAN_LETTERS)
    shuffled = letters[:]
    rng.shuffle(shuffled)
    return dict(zip(letters, shuffled))


def main() -> int:
    args = parse_args()
    mapping = build_mapping(args.seed)
    payload = {"mapping": mapping}
    output = json.dumps(payload, ensure_ascii=False, indent=2)

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
        sys.stdout.write("\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
