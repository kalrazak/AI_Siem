#!/usr/bin/env python3
"""Sample LANL WLS .bz2 files into process and authentication CSVs."""

from __future__ import annotations

import argparse
import bz2
import csv
import json
import os
from pathlib import Path


DEFAULT_MAX_ROWS = 100_000
PROCESS_EVENT_IDS = {4688, 4689}
AUTH_EVENT_IDS = {4624, 4625, 4634, 4647, 4648, 4672}
PROCESS_HEADER = [
    "time",
    "event_id",
    "host",
    "user",
    "domain",
    "process_name",
    "process_id",
    "parent_process_name",
    "parent_process_id",
    "logon_id",
]
AUTH_HEADER = [
    "time",
    "event_id",
    "host",
    "user",
    "domain",
    "source",
    "destination",
    "logon_type",
    "auth_package",
    "status",
    "logon_id",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sample LANL WLS .bz2 files into process and auth CSVs."
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=int(os.environ.get("MAX_ROWS", DEFAULT_MAX_ROWS)),
        help=f"Maximum JSON lines to read across all files (default: {DEFAULT_MAX_ROWS}).",
    )
    return parser.parse_args()


def safe_text(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def main() -> int:
    args = parse_args()
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "raw"
    output_dir = project_root / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    input_files = sorted(raw_dir.glob("wls_day-*.bz2"))
    if not input_files:
        print(f"No WLS files found in {raw_dir}")
        return 1

    process_output = output_dir / "wls_process_sample.csv"
    auth_output = output_dir / "wls_auth_sample.csv"

    total_read = 0
    process_written = 0
    auth_written = 0
    skipped_json = 0
    ignored_events = 0

    print(f"Sampling up to {args.max_rows} WLS rows from {len(input_files)} file(s).")
    print(f"Writing process CSV to {process_output}")
    print(f"Writing auth CSV to {auth_output}")

    with (
        process_output.open("w", newline="", encoding="utf-8") as process_handle,
        auth_output.open("w", newline="", encoding="utf-8") as auth_handle,
    ):
        process_writer = csv.writer(process_handle)
        auth_writer = csv.writer(auth_handle)
        process_writer.writerow(PROCESS_HEADER)
        auth_writer.writerow(AUTH_HEADER)

        for input_path in input_files:
            file_read = 0
            file_process = 0
            file_auth = 0
            print(f"Reading {input_path.name} ...")

            with bz2.open(input_path, "rt", encoding="utf-8") as in_handle:
                for line in in_handle:
                    if total_read >= args.max_rows:
                        break

                    total_read += 1
                    file_read += 1

                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        skipped_json += 1
                        continue

                    event_id = event.get("EventID")
                    common = {
                        "time": safe_text(event.get("Time")),
                        "event_id": safe_text(event_id),
                        "host": safe_text(event.get("LogHost")),
                        "user": safe_text(event.get("UserName")),
                        "domain": safe_text(event.get("DomainName")),
                        "logon_id": safe_text(event.get("LogonID")),
                    }

                    if event_id in PROCESS_EVENT_IDS:
                        process_writer.writerow(
                            [
                                common["time"],
                                common["event_id"],
                                common["host"],
                                common["user"],
                                common["domain"],
                                safe_text(event.get("ProcessName")),
                                safe_text(event.get("ProcessID")),
                                safe_text(event.get("ParentProcessName")),
                                safe_text(event.get("ParentProcessID")),
                                common["logon_id"],
                            ]
                        )
                        process_written += 1
                        file_process += 1
                    elif event_id in AUTH_EVENT_IDS:
                        auth_writer.writerow(
                            [
                                common["time"],
                                common["event_id"],
                                common["host"],
                                common["user"],
                                common["domain"],
                                safe_text(event.get("Source")),
                                safe_text(event.get("Destination")),
                                safe_text(event.get("LogonType")),
                                safe_text(event.get("AuthenticationPackage")),
                                safe_text(event.get("Status") or event.get("FailureReason")),
                                common["logon_id"],
                            ]
                        )
                        auth_written += 1
                        file_auth += 1
                    else:
                        ignored_events += 1

            print(
                f"  read {file_read} rows, wrote {file_process} process rows "
                f"and {file_auth} auth rows from {input_path.name}"
            )
            if total_read >= args.max_rows:
                print("Reached MAX_ROWS limit; stopping early.")
                break

    print(f"Done. Read {total_read} WLS rows")
    print(f"Wrote {process_written} process rows to {process_output}")
    print(f"Wrote {auth_written} auth rows to {auth_output}")
    print(f"Skipped {skipped_json} invalid JSON row(s)")
    print(f"Ignored {ignored_events} non-target event(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
