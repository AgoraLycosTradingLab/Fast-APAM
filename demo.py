"""Compare comparable quarterly and TTM revenue for one prepared issuer."""

import argparse
import csv
import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path


def parse_period(value):
    match = re.fullmatch(r"([0-9]{4})-Q([1-4])", value)
    if match is None or int(match[1]) < 1:
        raise ValueError("expected fiscal period YYYY-QN")
    return int(match[1]) * 4 + int(match[2]) - 1


def format_period(period):
    fiscal_year, quarter_index = divmod(period, 4)
    return f"{fiscal_year:04d}-Q{quarter_index + 1}"


def parse_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected date YYYY-MM-DD")
    return date.fromisoformat(value)


def read_revenue(path, as_of):
    seen = set()
    eligible = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != ["fiscal_period", "available_on", "revenue"]:
            raise ValueError("expected CSV header fiscal_period,available_on,revenue")
        for row in reader:
            try:
                if None in row or None in row.values():
                    raise ValueError("expected three fields")
                period = parse_period(row["fiscal_period"])
                available_on = parse_date(row["available_on"])
                if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", row["revenue"]):
                    raise ValueError("revenue must be a plain decimal number")
                value = Decimal(row["revenue"])
                if period in seen:
                    raise ValueError(f"duplicate fiscal period {format_period(period)}")
            except ValueError as exc:
                raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
            seen.add(period)
            if available_on <= as_of:
                eligible[period] = value
    return eligible


def compare_revenue(revenue, end_period, quarter_count):
    current = range(end_period - quarter_count + 1, end_period + 1)
    prior = range(current.start - 4, current.stop - 4)
    missing = [format_period(period) for period in (*current, *prior) if period not in revenue]
    result = {
        "current_periods": [format_period(period) for period in current],
        "prior_year_periods": [format_period(period) for period in prior],
        "growth_pct": None,
    }
    if missing:
        return {**result, "status": "held", "reason": "missing_eligible_quarters", "quarters": missing}
    current_total = sum(revenue[period] for period in current)
    prior_total = sum(revenue[period] for period in prior)
    if prior_total <= 0:
        return {**result, "status": "held", "reason": "nonpositive_prior_year_revenue"}
    growth_pct = (current_total - prior_total) / prior_total * 100
    return {**result, "status": "calculated", "growth_pct": f"{growth_pct:.2f}"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="prepared standalone quarterly revenue")
    parser.add_argument("--as-of", required=True, help="model date in YYYY-MM-DD format")
    parser.add_argument("--fiscal-period", required=True, help="target quarter, for example 2025-Q4")
    args = parser.parse_args()
    try:
        as_of = parse_date(args.as_of)
        fiscal_period = parse_period(args.fiscal_period)
        if fiscal_period < parse_period("0002-Q4"):
            raise ValueError("target quarter must allow for eight fiscal quarters of history")
        eligible = read_revenue(args.csv_file, as_of)
        result = {
            "as_of": as_of.isoformat(),
            "fiscal_period": format_period(fiscal_period),
            "quarterly_revenue_yoy": compare_revenue(eligible, fiscal_period, quarter_count=1),
            "ttm_revenue_yoy": compare_revenue(eligible, fiscal_period, quarter_count=4),
        }
    except OSError:
        parser.error("could not read the input CSV")
    except (ValueError, csv.Error, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
