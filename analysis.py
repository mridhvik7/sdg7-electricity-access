import argparse
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

project = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description="Analyse the rural–urban electricity access gap.")
parser.add_argument("--input", type=Path, default=project / "data" / "south_asia_electricity_access.csv")
parser.add_argument("--output-dir", type=Path, default=project / "outputs")
args = parser.parse_args()

df = pd.read_csv(args.input)
folder = args.output_dir
folder.mkdir(parents=True, exist_ok=True)
rates = ["electricity_access_pct", "rural_access_pct", "urban_access_pct"]
print("Rows and columns:", df.shape)
print("Missing values:\n", df.isna().sum().to_string())
print("Duplicate country-years:", df.duplicated(["country_code", "year"]).sum())
print("First five rows:\n", df.head().to_string(index=False))

df = df.drop_duplicates(["country_code", "year"]).sort_values(["country", "year"])
values = df[rates].to_numpy()
if not np.all(np.isnan(values) | ((values >= 0) & (values <= 100))):
    raise ValueError("Electricity access rates must be between 0 and 100 percent.")
print("NumPy array shape:", values.shape)
print("Observed rates outside 0–100%: 0")
df["urban_rural_gap_pp"] = df["urban_access_pct"] - df["rural_access_pct"]

gaps = df.pivot(index="year", columns="country", values="urban_rural_gap_pp")
summary = gaps.loc[[2000, 2023]].T
summary.columns = ["gap_2000_pp", "gap_2023_pp"]
summary["reduction_pp"] = summary["gap_2000_pp"] - summary["gap_2023_pp"]
summary = summary.sort_values("reduction_pp", ascending=False)
print("\nEndpoint comparison:\n", summary.round(2).to_string())
summary.round(2).to_csv(folder / "gap_summary.csv")
print("\nMean annual gap by country (available years):\n",
      df.groupby("country")["urban_rural_gap_pp"].mean().round(2).to_string())

labels = dict(zip(rates + ["urban_rural_gap_pp"], ["National", "Rural", "Urban", "Gap"]))
stats = df[list(labels)].rename(columns=labels).describe().T
stats = stats[["count", "mean", "50%", "std", "min", "max"]].round(2)
stats = stats.rename(columns={"50%": "median"})
stats.to_csv(folder / "descriptive_statistics.csv", index_label="measure")
print("\nDescriptive statistics (access rates in %, gap in pp):\n", stats.to_string())


def save(ax, filename, title, ylabel):
    ax.set(title=title, ylabel=ylabel)
    ax.grid(axis="y", alpha=.2)
    ax.figure.tight_layout()
    ax.figure.savefig(folder / filename, dpi=180)
    plt.close(ax.figure)

ax = gaps.plot(figsize=(10, 5))
ax.axhline(0, color="gray", linewidth=.8)
save(ax, "01_gap_trend.png", "Urban–rural electricity access gap, 2000–2023", "Urban minus rural (percentage points)")
ax = summary[["gap_2000_pp", "gap_2023_pp"]].rename(columns={"gap_2000_pp":"2000","gap_2023_pp":"2023"}).plot.bar(figsize=(10,5), rot=0, color=["#64748b","#02846e"])
save(ax, "02_country_comparison.png", "How the gap changed in six countries", "Urban minus rural (percentage points)")
india = df.loc[df.country_code.eq("IND")].set_index("year")
ax = india[["rural_access_pct","urban_access_pct"]].rename(columns={"rural_access_pct":"Rural","urban_access_pct":"Urban"}).plot(figsize=(10,5))
save(ax, "03_india_access.png", "India: rural and urban electricity access", "Population with access (%)")


fig, ax = plt.subplots(figsize=(8.5, 3.1))
ax.hist(df["urban_rural_gap_pp"].dropna(), bins=np.arange(-100, 111, 10),
        color="#3f6382", edgecolor="white")
observed = df["urban_rural_gap_pp"].dropna()
if not observed.empty:
    first_edge = 10 * np.floor(observed.min() / 10)
    last_edge = 10 * (np.floor(observed.max() / 10) + 1)
    ax.set_xlim(first_edge, last_edge)
    ax.set_xticks(np.arange(first_edge, last_edge + 1, 10))
ax.set_xlabel("Urban minus rural access (percentage points)")
save(ax, "04_gap_histogram.png", f"Distribution of the {len(observed)} observed annual gaps", "Country-year count")
