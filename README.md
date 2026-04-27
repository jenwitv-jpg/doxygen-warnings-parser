# Doxygen warnings log parser

A small Python script that turns a doxygen warnings log into a CSV that's
easy to load in a spreadsheet or feed into a dashboard.

It only depends on the Python standard library (`re`, `csv`, `argparse`).
There is no `requirements.txt` for runtime - just Python 3.8+.

## Usage

```bash
python parser.py <warnings.log> [-o output.csv]
```

If `-o` is omitted the result is written to `warnings.csv` in the current
directory.

The output CSV has three columns:

| Column  | Source                              |
|---------|-------------------------------------|
| Line    | line number reported by doxygen     |
| File    | path of the source file             |
| Message | the warning text                    |

## How it parses

Doxygen prints each warning as a single line:

```
<file>:<line>: warning: <message>
```

The script matches that shape with a regex; anything that does not
match - blank lines, banners, multi-line continuation text, doxygen-level
messages with no file - is skipped.

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```
