"""Data check 3.5.3: sanity numbers from the sources we CAN reach.
Reads data/raw/ (FAA Excel files, OurAirports CSV) and runs live Socrata queries.
Run from the project root: python scripts/sanity_numbers.py"""
import math
import pandas as pd
import requests

RAW = "data/raw/"
NEW_ENGLAND = ["CT", "MA", "ME", "NH", "RI", "VT"]


def faa(path, year_col):
    df = pd.read_excel(RAW + path, header=0)
    df.columns = [str(c).strip() for c in df.columns]
    return df.set_index("Locid")[[ "ST", "Hub", year_col]]


def soql(dataset, query):
    r = requests.get(f"https://data.transportation.gov/resource/{dataset}.json", params={"$query": query}, timeout=60)
    r.raise_for_status()
    return r.json()


def miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in statute miles (haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dlmb = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * 3958.8 * math.asin(math.sqrt(a))


cy25 = faa("faa_cy2025_cs_enplanements.xlsx", "CY 25 Enplanements")
cy19 = faa("faa_cy2019_cs_enplanements.xlsx", "CY 19 Enplanements")

print("== 1. FAA enplanements (CY2025 vs CY2019)")
for code in ["BOS", "SFO", "LAX", "SNA", "ANC"]:
    a, b = cy25.loc[code, "CY 25 Enplanements"], cy19.loc[code, "CY 19 Enplanements"]
    print(f"  {code}: 2025 {a:>12,.0f} | 2019 {b:>12,.0f} | change {a / b - 1:+.1%} | hub {cy25.loc[code, 'Hub']}")

print("\n== 2. New England commercial airports (FAA, CY2025)")
ne = cy25[cy25["ST"].isin(NEW_ENGLAND)].join(cy19["CY 19 Enplanements"], how="left")
ne["vs_2019"] = ne["CY 25 Enplanements"] / ne["CY 19 Enplanements"] - 1
print(ne.sort_values("CY 25 Enplanements", ascending=False).to_string(formatters={
    "CY 25 Enplanements": "{:,.0f}".format, "CY 19 Enplanements": "{:,.0f}".format, "vs_2019": "{:+.1%}".format}))

print("\n== 3. ANC international departures 2025 by distance (Socrata + OurAirports)")
ap = pd.read_csv(RAW + "ourairports_airports.csv", usecols=["iata_code", "latitude_deg", "longitude_deg"]).dropna()
ap = ap.drop_duplicates("iata_code").set_index("iata_code")
rows = soql("innc-gbgc", "SELECT fg_apt, sum(total) AS deps WHERE usg_apt='ANC' AND year=2025 GROUP BY fg_apt")
anc = ap.loc["ANC"]
total = long3000 = unknown = 0
for row in rows:
    deps = float(row["deps"])
    total += deps
    if row["fg_apt"] not in ap.index:
        unknown += deps
        continue
    d = miles(anc.latitude_deg, anc.longitude_deg, *ap.loc[row["fg_apt"], ["latitude_deg", "longitude_deg"]])
    if d >= 3000:
        long3000 += deps
print(f"  international flights {total:,.0f}; >=3,000 mi: {long3000 / total:.1%}; unknown airport codes: {unknown:,.0f}")
pax = soql("xgub-n9bw", "SELECT sum(total) AS p WHERE usg_apt='ANC' AND year=2025")[0]["p"]
print(f"  international PASSENGERS at ANC 2025: {float(pax):,.0f} (so almost all of these flights are cargo)")

print("\n== 4. International load factor 2025 (passengers / seats, Socrata)")
for code in ["SFO", "LAX", "BOS"]:
    p = float(soql("xgub-n9bw", f"SELECT sum(total) AS v WHERE usg_apt='{code}' AND year=2025")[0]["v"])
    s = float(soql("bpdu-tujd", f"SELECT sum(total) AS v WHERE usg_apt='{code}' AND year=2025")[0]["v"])
    print(f"  {code}: passengers {p:,.0f} / seats {s:,.0f} = {p / s:.1%}")
