"""Data check 3.5.0: what aviation datasets does data.transportation.gov (Socrata) offer?
Usage: python scripts/check_socrata.py "search words" """
import sys
import requests

query = sys.argv[1] if len(sys.argv) > 1 else "T-100"
r = requests.get("https://api.us.socrata.com/api/catalog/v1",
                 params={"domains": "data.transportation.gov", "q": query, "limit": 25}, timeout=30)
r.raise_for_status()
for item in r.json()["results"]:
    res = item["resource"]
    print(f'{res["id"]} | {res["name"][:90]} | updated {res.get("data_updated_at", "?")[:10]} | cols: {len(res.get("columns_name", []))}')
