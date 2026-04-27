"""
Parse doxygen warnings log to CSV.

Doxygen prints warnings in this format:
    file:line: warning: message

This script reads the log and outputs a CSV with 3 columns:
Line, File, Message.

Usage:
    python parser.py warnings.log -o output.csv
"""

import argparse
import csv
import os
import re
import sys


# regex for one warning line: file:line: warning: message
# also accept "error:" instead of "warning:"
WARNING_RE = re.compile(r'^(.+?):(\d+):\s*(?:warning|error)\s*:\s*(.*)$')


def parse_log(log_path):
    rows = []
    with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = WARNING_RE.match(line.rstrip())
            if m:
                file_name = m.group(1)
                line_no = m.group(2)
                message = m.group(3).strip()
                rows.append([line_no, file_name, message])
    return rows


def write_csv(rows, output_path):
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Line', 'File', 'Message'])
        for row in rows:
            writer.writerow(row)


def main():
    p = argparse.ArgumentParser(description='parse doxygen warnings to CSV')
    p.add_argument('log', help='doxygen warnings log file')
    p.add_argument('-o', '--output', default='warnings.csv',
                   help='output CSV file (default: warnings.csv)')
    args = p.parse_args()

    if not os.path.isfile(args.log):
        print('error: log file not found:', args.log)
        sys.exit(1)

    rows = parse_log(args.log)
    write_csv(rows, args.output)
    print('parsed', len(rows), 'warnings ->', args.output)


if __name__ == '__main__':
    main()
