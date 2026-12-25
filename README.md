# Rural–Urban Electricity Access in South Asia

This BMSCE Data Exploration and Visualization AAT project asks whether the rural–urban electricity access gap narrowed from 2000 to 2023 in Bangladesh, Bhutan, India, Nepal, Pakistan, and Sri Lanka. It relates to **SDG 7, indicator 7.1.1**.

![Annual electricity access gaps by country](outputs/01_gap_trend.png)

## Open the dashboard

Open [index.html](index.html) in a web browser. The dashboard includes the project dataset and works offline. You can compare countries, filter by year, and export the selected records.

## Run the analysis

Use Python 3.11 or later. Python 3.12 was used to generate the supplied outputs. From the extracted project folder:

```bash
python -m pip install -r requirements.txt
python analysis.py
```

The analysis uses the included CSV and runs offline after installation. It prints the missing-value, duplicate, and range checks, then writes the tables and charts below.

| File | Purpose |
| --- | --- |
| `index.html` | Interactive dashboard with the project data embedded |
| `data/south_asia_electricity_access.csv` | Fixed source snapshot used for the report |
| `analysis.py` | Validates the data, recalculates gaps, summarises results, and creates charts |
| `fetch_dataset.py` | Downloads and merges the three World Bank indicator series |
| `outputs/console_output.txt` | Console output from a verified run |
| `outputs/gap_summary.csv` | 2000 and 2023 gaps and their reductions |
| `outputs/descriptive_statistics.csv` | Summary statistics for the three rates and the derived gap |
| `outputs/01_gap_trend.png` to `outputs/04_gap_histogram.png` | Annual trends, endpoint comparison, India’s rates, and gap distribution |

## Data and method

The CSV contains **144 country-year rows** and **seven columns**. Each year has one row per country. The gap is **urban access (%) minus rural access (%)**, in percentage points. We left Nepal’s three missing rural observations (2019–2021) blank, so their gaps are also missing. The analysis uses the 141 observed gaps for descriptive statistics and compares all six countries at both endpoints.

The gap narrowed between 2000 and 2023 in all six countries. Bhutan had the largest reduction (**87.9 percentage points**), and Pakistan had the largest remaining gap (**7.2 points**). India’s gap fell from **40.2 to 0.8 points**. These annual figures measure electricity access.

## Sources

- World Bank WDI [national access](https://data.worldbank.org/indicator/EG.ELC.ACCS.ZS), [rural access](https://data.worldbank.org/indicator/EG.ELC.ACCS.RU.ZS), and [urban access](https://data.worldbank.org/indicator/EG.ELC.ACCS.UR.ZS).
- United Nations [SDG 7 targets and indicators](https://www.un.org/en/energy/page/sdg7-targets-indicators).

## Optional API refresh

This step needs internet access. It writes to a separate file so the report snapshot and its outputs can still be reproduced. Historical estimates may change on refresh.

```bash
python fetch_dataset.py
python analysis.py --input data/world_bank_refresh.csv --output-dir outputs/refresh
```
