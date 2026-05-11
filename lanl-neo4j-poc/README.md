# LANL Neo4j PoC

Small proof-of-concept pipeline for graph-based security log correlation using sampled rows from the LANL Unified Host and Network Dataset 2017.

## What this PoC does

- Streams compressed `.bz2` NetFlow and WLS files with Python.
- Samples only the first `MAX_ROWS` rows by default instead of loading the full dataset.
- Normalizes sampled records into CSV and OCSF-inspired JSONL outputs.
- Copies Neo4j import-ready CSV files into `neo4j_import/`.
- Provides Neo4j Cypher scripts for constraints, loading, and basic correlation queries.

## Validation commands

```bash
cd lanl-neo4j-poc
python3 scripts/sample_netflow.py
python3 scripts/sample_wls.py
python3 scripts/export_ocsf_jsonl.py
bash scripts/copy_to_neo4j_import.sh
docker compose up -d
```

You can override the sample size when needed:

```bash
MAX_ROWS=50000 python3 scripts/sample_netflow.py
MAX_ROWS=50000 python3 scripts/sample_wls.py
```

## Manual Neo4j steps

1. Open [http://localhost:7474](http://localhost:7474)
2. Login with `neo4j/password123`
3. Run `cypher/constraints.cypher`
4. Run `cypher/load_netflow.cypher`
5. Run `cypher/load_wls_process.cypher`
6. Run `cypher/load_wls_auth.cypher`
7. Run `cypher/correlation_queries.cypher`

## Notes

- This is only a PoC, so the pipeline starts with `MAX_ROWS=100000`.
- OCSF is used as schema inspiration in version 1, not strict validation.
- Neo4j is used for relationship analysis, not long-term raw log storage.
- Later we can add time-window filtering, red-team window filtering, or upstream storage in ClickHouse, DuckDB, or OpenSearch.
