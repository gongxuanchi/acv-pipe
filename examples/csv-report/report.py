"""Small example app. Usage: python report.py INPUT.csv OUTPUT.json"""

import argparse
import csv
import json
import sys
from pathlib import Path


def summarize(source):
    totals = {}
    with source.open(encoding="utf-8", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != ["name", "quantity"]:
            raise ValueError("expected header: name,quantity")
        for number, row in enumerate(rows, start=2):
            name = (row.get("name") or "").strip()
            quantity = row.get("quantity")
            if (None in row or not name or quantity is None
                    or not quantity or any(c not in "0123456789" for c in quantity)):
                raise ValueError(f"invalid record at line {number}")
            totals[name] = totals.get(name, 0) + int(quantity)
    return totals


def main():
    parser = argparse.ArgumentParser(description="Summarize CSV inventory as JSON.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        same_file = args.source.resolve() == args.output.resolve()
        if args.output.exists():
            same_file = same_file or args.source.samefile(args.output)
        if same_file:
            raise ValueError("input and output must be different files")
        # Complete parsing and validation before opening the destination.
        totals = summarize(args.source)
        args.output.write_text(
            json.dumps(totals, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, csv.Error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
