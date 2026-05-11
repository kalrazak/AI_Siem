#!/usr/bin/env python3
"""Sample LANL NetFlow .bz2 files into a small CSV for PoC work."""

from __future__ import annotations

import argparse
import bz2
import csv
import os
from pathlib import Path


DEFAULT_MAX_ROWS = 100_000
NETFLOW_HEADER = [
    "time",
    "duration",
    "src_host",
    "dst_host",
    "protocol",
    "src_port",
    "dst_port",
    "src_packets",
    "dst_packets",
    "src_bytes",
    "dst_bytes",
]
PROTOCOL_MAP = {
    "6": "TCP",
    "17": "UDP",
    "1": "ICMP",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sample LANL NetFlow .bz2 files into output/netflow_sample.csv."
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=int(os.environ.get("MAX_ROWS", DEFAULT_MAX_ROWS)),
        help=f"Maximum rows to read across all files (default: {DEFAULT_MAX_ROWS}).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "raw"
    output_dir = project_root / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    input_files = sorted(raw_dir.glob("netflow_day-*.bz2"))
    if not input_files:
        print(f"No NetFlow files found in {raw_dir}")
        return 1

    output_path = output_dir / "netflow_sample.csv"
    total_written = 0
    total_skipped = 0

    print(f"Sampling up to {args.max_rows} NetFlow rows from {len(input_files)} file(s).")
    print(f"Writing sampled CSV to {output_path}")

    with output_path.open("w", newline="", encoding="utf-8") as out_handle:
        writer = csv.writer(out_handle)
        writer.writerow(NETFLOW_HEADER)

        for input_path in input_files:
            file_rows = 0
            print(f"Reading {input_path.name} ...")
            with bz2.open(input_path, "rt", encoding="utf-8") as in_handle:
                reader = csv.reader(in_handle)
                for row in reader:
                    if total_written >= args.max_rows:
                        break
                    if len(row) != len(NETFLOW_HEADER):
                        total_skipped += 1
                        continue

                    protocol = PROTOCOL_MAP.get(row[4], row[4])
                    writer.writerow(
                        [
                            row[0],
                            row[1],
                            row[2],
                            row[3],
                            protocol,
                            row[5],
                            row[6],
                            row[7],
                            row[8],
                            row[9],
                            row[10],
                        ]
                    )
                    total_written += 1
                    file_rows += 1

            print(f"  wrote {file_rows} rows from {input_path.name}")
            if total_written >= args.max_rows:
                print("Reached MAX_ROWS limit; stopping early.")
                break

    print(f"Done. Wrote {total_written} NetFlow rows to {output_path}")
    print(f"Skipped {total_skipped} malformed row(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
