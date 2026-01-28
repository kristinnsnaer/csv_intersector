#!/usr/bin/env python3
"""
csv_diff_not_in_both.py

Find rows that are NOT present in both CSV files (symmetric difference)
and write them to an output CSV.

Examples:
  # Full-row comparison (default)
  python csv_diff_not_in_both.py a.csv b.csv -o out.csv

  # Compare only on certain columns (recommended if CSVs have extra columns)
  python csv_diff_not_in_both.py a.csv b.csv -k id email -o out.csv
"""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path


def read_csv_rows(path: Path):
    """Return (fieldnames, rows_as_dicts)."""
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"{path} appears to have no header row.")
        rows = list(reader)
        return reader.fieldnames, rows


def normalize_key(row: dict, key_fields: list[str] | None, all_fields: list[str]):
    """
    Create a hashable comparison key for a row.
    - If key_fields is provided, compare on those columns only.
    - Otherwise compare on all columns from that file's header.
    """
    fields = key_fields if key_fields else all_fields
    # Use tuple of values, preserving column order. Missing columns become "".
    return tuple((k, (row.get(k) or "").strip()) for k in fields)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv_a", help="First CSV file (must have header)")
    p.add_argument("csv_b", help="Second CSV file (must have header)")
    p.add_argument("-o", "--output", default="not_in_both.csv", help="Output CSV filename")
    p.add_argument(
        "-k",
        "--keys",
        nargs="+",
        default=None,
        help="Column names to compare on (e.g. -k id email). If omitted, compares full rows.",
    )
    args = p.parse_args()

    path_a = Path(args.csv_a)
    path_b = Path(args.csv_b)
    out_path = Path(args.output)
    key_fields = args.keys

    fields_a, rows_a = read_csv_rows(path_a)
    fields_b, rows_b = read_csv_rows(path_b)

    # Validate keys exist (if provided)
    if key_fields:
        missing_a = [k for k in key_fields if k not in fields_a]
        missing_b = [k for k in key_fields if k not in fields_b]
        if missing_a or missing_b:
            msg = []
            if missing_a:
                msg.append(f"Missing in {path_a}: {missing_a}")
            if missing_b:
                msg.append(f"Missing in {path_b}: {missing_b}")
            raise ValueError("Key column(s) not found.\n" + "\n".join(msg))

    # Build counters so duplicates are handled sensibly (multiset behavior)
    counter_a = Counter(normalize_key(r, key_fields, fields_a) for r in rows_a)
    counter_b = Counter(normalize_key(r, key_fields, fields_b) for r in rows_b)

    # Symmetric difference counts: elements not common to both
    # For each key, keep abs(count_a - count_b) occurrences.
    all_keys = set(counter_a) | set(counter_b)

    # We'll output the actual rows, preserving original row data.
    # If comparing on keys, we still output full rows from whichever file
    # contributes the extra occurrences.
    extras = []

    # Map key -> list of rows for reproducible output
    rows_by_key_a = {}
    for r in rows_a:
        k = normalize_key(r, key_fields, fields_a)
        rows_by_key_a.setdefault(k, []).append(r)

    rows_by_key_b = {}
    for r in rows_b:
        k = normalize_key(r, key_fields, fields_b)
        rows_by_key_b.setdefault(k, []).append(r)

    for k in all_keys:
        ca = counter_a.get(k, 0)
        cb = counter_b.get(k, 0)
        if ca > cb:
            extras.extend(rows_by_key_a.get(k, [])[: ca - cb])
        elif cb > ca:
            extras.extend(rows_by_key_b.get(k, [])[: cb - ca])

    # Decide output header:
    # If keys provided, files may have different columns; use union of headers.
    if key_fields:
        out_fields = list(dict.fromkeys(fields_a + fields_b))  # preserve order, dedupe
    else:
        # Full-row compare implies headers should match; still be tolerant.
        out_fields = list(dict.fromkeys(fields_a + fields_b))

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields, extrasaction="ignore")
        writer.writeheader()
        for r in extras:
            # Ensure all output columns exist
            writer.writerow({k: r.get(k, "") for k in out_fields})

    print(f"Wrote {len(extras)} row(s) to: {out_path}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
