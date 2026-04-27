# Doxygen warnings log parser

A small Python script to convert a doxygen warnings log into a CSV file.

It uses only the Python standard library (`re`, `csv`, `argparse`, `os`).
There is no `requirements.txt` for runtime. Python 3.8 or newer is enough.

## Usage

```bash
python parser.py warnings.log -o output.csv
```

If `-o` is not used, the result is saved to `warnings.csv`.

The output CSV has 3 columns:

| Column  | What it is                          |
|---------|-------------------------------------|
| Line    | line number from doxygen            |
| File    | source file path                    |
| Message | the warning text                    |

## How it works

Doxygen prints each warning as one line:

```
file:line: warning: message
```

The script uses a regex to match this format. Lines that do not match
(empty lines, banners, general messages without a file) are skipped.

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```
