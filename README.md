# Ukrainian Letter Frequency Counter

This repository contains small Python utilities for analyzing Ukrainian letter frequencies in EPUB books and visualizing the results.

## What it does
- Extracts visible text from an EPUB file and counts Ukrainian letters.
- Ignores words that contain non-Ukrainian letters and reports them as skipped.
- Outputs a JSON file with absolute counts and percentages per letter, grouped under the book name.
- Builds a histogram image from one or more JSON files, with a legend for each book.

## Scripts
- `epub_ua_letter_frequency.py`: Parses an EPUB and writes a `*.ua-letter-frequency.json` file.
- `ua_frequency_histogram.py`: Creates a PNG histogram from one or more JSON files. See `example/ua_frequency_histogram.py` for a usage reference.
- `encryption/generate_cipher_mapping.py`: Generates a random one-to-one Ukrainian substitution mapping as JSON.

## Example
```bash
python3 epub_ua_letter_frequency.py /path/to/book.epub
python3 ua_frequency_histogram.py /path/to/book.ua-letter-frequency.json --output /path/to/histogram.png
```

## Encryption

### Cipher mapping
Generate a random one-to-one substitution mapping in JSON format:
```bash
python3 encryption/generate_cipher_mapping.py --output /path/to/mapping.json
```

## Example image
![Histogram example](example/ua-frequency-histogram.png)

## Output format
```json
{
  "BookName": {
    "frequency": {
      "а": { "total": 123, "percentage": 7.89 }
    }
  }
}
```
