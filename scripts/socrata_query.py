"""Data check 3.5.0: run one SoQL query on data.transportation.gov and print the rows.
Usage: python scripts/socrata_query.py <dataset_id> "<$query SoQL>" """
import sys, time, json
import requests

dataset, soql = sys.argv[1], sys.argv[2]
start = time.perf_counter()
r = requests.get(f"https://data.transportation.gov/resource/{dataset}.json", params={"$query": soql}, timeout=60)
print(f"HTTP {r.status_code} in {time.perf_counter() - start:.1f}s")
rows = r.json()
if isinstance(rows, dict):
    print(json.dumps(rows)[:500]); sys.exit(1)
for row in rows[:40]:
    print(row)
