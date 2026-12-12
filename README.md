# Fast APAM Starter

Fast APAM is an Agora Lycos Trading Lab research project that uses quarterly and trailing twelve months (TTM) financial data to study recent business performance. This starter demonstrates how the model applies a point-in-time cutoff and compares revenue across equivalent fiscal periods.

## Run the example

Open a terminal in this folder and run the command below with Python 3.11 or later. The example runs offline using the Python standard library. If your system uses `python3` or `py`, substitute it for `python`.

```sh
python demo.py examples/quarterly_revenue.csv --as-of 2026-02-20 --fiscal-period 2025-Q4
```

The fictional issuer's fourth-quarter revenue is up **10.91%** year over year, and its TTM revenue is up **11.43%** year over year. The JSON output lists the fiscal quarters used in each calculation. Run the same command with `--as-of 2026-02-19` to see both comparisons held because the target quarter becomes available on February 20.

## Try your own inputs

Copy [the example CSV](examples/quarterly_revenue.csv) outside this repository and point the command at your copy. Each row represents one comparable standalone fiscal quarter for a single issuer.

| Column | Meaning |
| --- | --- |
| `fiscal_period` | Issuer fiscal year and quarter in `YYYY-QN` format, such as `2025-Q4`. |
| `available_on` | First model-eligible date in `YYYY-MM-DD` format, after any applicable filing availability buffer has been applied upstream. |
| `revenue` | Standalone quarterly revenue as a plain number. Use the same currency, units, and reporting scope throughout the file. |

The script uses rows available on or before `--as-of`. Quarterly growth compares the requested fiscal quarter with the same fiscal quarter one year earlier. TTM growth compares the sum of the four consecutive quarters ending at the requested quarter with the equivalent prior-year sum. The JSON reports growth as a decimal string rounded to two places. If a required quarter is unavailable or the prior-year base is zero or negative, the affected comparison reports a reason and sets `growth_pct` to `null`.

## Scope

This starter expects one prepared observation per fiscal quarter. The full research model also handles filing and restatement review, quarter construction, dated peer cohorts, sector normalization, and scoring. The starter ships with fictional data and produces revenue comparisons only.
