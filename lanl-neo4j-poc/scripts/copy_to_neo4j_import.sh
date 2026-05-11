#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
OUTPUT_DIR="${PROJECT_ROOT}/output"
IMPORT_DIR="${PROJECT_ROOT}/neo4j_import"

mkdir -p "${IMPORT_DIR}"

shopt -s nullglob
csv_files=("${OUTPUT_DIR}"/*.csv)

if [ "${#csv_files[@]}" -eq 0 ]; then
  echo "No CSV files found in ${OUTPUT_DIR}"
  exit 1
fi

copied=0
for file_path in "${csv_files[@]}"; do
  file_name="$(basename "${file_path}")"
  cp "${file_path}" "${IMPORT_DIR}/${file_name}"
  echo "Copied ${file_name} -> ${IMPORT_DIR}"
  copied=$((copied + 1))
done

echo "Done. Copied ${copied} CSV file(s) to ${IMPORT_DIR}"
