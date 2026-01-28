# CSV Not-In-Both (Symmetric Difference)

This script compares two CSV files and writes out the rows that are **not present in both files** (the symmetric difference).

It supports two comparison modes:
- **Full-row match (default):** rows are considered the same only if all column values match.
- **Key-column match (`-k`):** rows are considered the same if the specified column(s) match.

Duplicates are handled using counts: if a row/key appears more times in one file than the other, the extra occurrences are written to the output.

## Requirements
- Python 3.x
- CSVs must have a header row

## Usage

```bash
python csv_diff_not_in_both.py fileA.csv fileB.csv -o out.csv
```

### Compare by specific columns
Use -k to compare by one or more columns (recommended if the files have different sets of columns or you only care about certain identifiers):

```bash
python csv_diff_not_in_both.py fileA.csv fileB.csv -k id email -o out.csv
```

### Output
Writes a CSV containing rows that appear in only one of the two input files.

Output columns are the union of both input headers (preserving order where possible).

Default output file is not_in_both.csv if -o is not provided.