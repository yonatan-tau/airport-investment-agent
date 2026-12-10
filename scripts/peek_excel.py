"""Data check: print the sheets, header row and first rows of an Excel file.
Usage: python scripts/peek_excel.py <file.xlsx>"""
import sys
import pandas as pd

for name, df in pd.read_excel(sys.argv[1], sheet_name=None, header=None).items():
    print(f"--- sheet {name!r}: {df.shape[0]} rows x {df.shape[1]} cols")
    print(df.head(6).to_string(max_colwidth=22))
