#!/usr/bin/env python3
"""Export sampled CSVs into OCSF-inspired JSONL files."""

from __future__ import annotations

import csv
import json
from pathlib import Path


def to_int(value: str) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except ValueError:
        return None


def event_activity_name(event_id: str) -> str:
    mapping = {
        "4688": "Process Created",
        "4689": "Process Terminated",
        "4624": "Logon",
        "4625": "Failed Logon",
        "4634": "Logoff",
        "4647": "User Initiated Logoff",
        "4648": "Logon With Explicit Credentials",
        "4672": "Special Privileges Assigned",
    }
    return mapping.get(event_id, "Unknown")


def write_jsonl(csv_path: Path, jsonl_path: Path, row_mapper) -> int:
    count = 0
    with (
        csv_path.open("r", newline="", encoding="utf-8") as csv_handle,
        jsonl_path.open("w", encoding="utf-8") as jsonl_handle,
    ):
        reader = csv.DictReader(csv_handle)
        for row in reader:
            record = row_mapper(row)
            jsonl_handle.write(json.dumps(record, ensure_ascii=True) + "\n")
            count += 1
    return count


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    output_dir = project_root / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    netflow_csv = output_dir / "netflow_sample.csv"
    process_csv = output_dir / "wls_process_sample.csv"
    auth_csv = output_dir / "wls_auth_sample.csv"

    if not netflow_csv.exists() or not process_csv.exists() or not auth_csv.exists():
        print("Expected sampled CSV files were not found in output/.")
        print("Run sample_netflow.py and sample_wls.py first.")
        return 1

    network_jsonl = output_dir / "ocsf_network_activity.jsonl"
    process_jsonl = output_dir / "ocsf_process_activity.jsonl"
    auth_jsonl = output_dir / "ocsf_authentication.jsonl"

    network_count = write_jsonl(
        netflow_csv,
        network_jsonl,
        lambda row: {
            "time": to_int(row["time"]),
            "duration": to_int(row["duration"]),
            "class_name": "Network Activity",
            "activity_name": "Traffic",
            "src_endpoint": {
                "hostname": row["src_host"],
                "port": row["src_port"],
            },
            "dst_endpoint": {
                "hostname": row["dst_host"],
                "port": row["dst_port"],
            },
            "protocol_name": row["protocol"],
            "traffic": {
                "src_packets": to_int(row["src_packets"]),
                "dst_packets": to_int(row["dst_packets"]),
                "src_bytes": to_int(row["src_bytes"]),
                "dst_bytes": to_int(row["dst_bytes"]),
            },
            "metadata": {
                "source_name": "LANL Unified Host and Network Dataset 2017",
                "log_type": "netflow",
            },
        },
    )

    process_count = write_jsonl(
        process_csv,
        process_jsonl,
        lambda row: {
            "time": to_int(row["time"]),
            "class_name": "Process Activity",
            "activity_name": event_activity_name(row["event_id"]),
            "device": {
                "hostname": row["host"],
            },
            "actor": {
                "user": {
                    "name": row["user"],
                }
            },
            "process": {
                "name": row["process_name"],
                "pid": row["process_id"],
                "parent_process": {
                    "name": row["parent_process_name"],
                    "pid": row["parent_process_id"],
                },
            },
            "logon_id": row["logon_id"],
            "metadata": {
                "event_code": row["event_id"],
                "source_name": "LANL Unified Host and Network Dataset 2017",
                "log_type": "wls_process",
                "domain": row["domain"],
            },
        },
    )

    auth_count = write_jsonl(
        auth_csv,
        auth_jsonl,
        lambda row: {
            "time": to_int(row["time"]),
            "class_name": "Authentication",
            "activity_name": event_activity_name(row["event_id"]),
            "actor": {
                "user": {
                    "name": row["user"],
                }
            },
            "device": {
                "hostname": row["host"],
            },
            "src_endpoint": {
                "hostname": row["source"],
            },
            "dst_endpoint": {
                "hostname": row["destination"],
            },
            "logon_type": to_int(row["logon_type"]),
            "auth_protocol": row["auth_package"],
            "status": row["status"],
            "logon_id": row["logon_id"],
            "metadata": {
                "event_code": row["event_id"],
                "source_name": "LANL Unified Host and Network Dataset 2017",
                "log_type": "wls_auth",
                "domain": row["domain"],
            },
        },
    )

    print(f"Wrote {network_count} records to {network_jsonl}")
    print(f"Wrote {process_count} records to {process_jsonl}")
    print(f"Wrote {auth_count} records to {auth_jsonl}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
