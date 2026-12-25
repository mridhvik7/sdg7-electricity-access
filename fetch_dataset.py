import argparse
import json
from pathlib import Path
from urllib.request import urlopen
import pandas as pd

BASE = "https://api.worldbank.org/v2/country/IND;BGD;NPL;PAK;LKA;BTN/indicator/"
QUERY = "?format=json&date=2000:2023&per_page=500"
SERIES = {
    "electricity_access_pct": "EG.ELC.ACCS.ZS",
    "rural_access_pct": "EG.ELC.ACCS.RU.ZS",
    "urban_access_pct": "EG.ELC.ACCS.UR.ZS",
}
KEYS = ["country", "country_code", "year"]

def build(payloads):
    df = None
    for column, payload in payloads.items():
        rows = [[r["country"]["value"], r["countryiso3code"], int(r["date"]), r["value"]]
                for r in payload[1]]
        part = pd.DataFrame(rows, columns=KEYS + [column])
        df = part if df is None else df.merge(part, on=KEYS, how="outer", validate="one_to_one")
    df["urban_rural_gap_pp"] = df["urban_access_pct"] - df["rural_access_pct"]
    return df.sort_values(["country", "year"]).reset_index(drop=True)

if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Download electricity access data from the World Bank.")
    parser.add_argument("--output", type=Path, default=project / "data" / "world_bank_refresh.csv")
    args = parser.parse_args()

    payloads = {}
    for column, code in SERIES.items():
        with urlopen(BASE + code + QUERY, timeout=30) as response:
            payloads[column] = json.load(response)
    df = build(payloads)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    print("Saved:", args.output)
    print(df.shape)
    print(df.isna().sum())
