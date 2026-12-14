"""Build a one-page HTML sales brief from a Pearl Lane Tea sales CSV file.

Usage:
    python make_brief.py <sales csv> <output html>

The CSV needs these columns:
    month, drink, cups_sold, price_ntd, ingredient_cost_ntd

The script fills every placeholder in ../resources/brief_template.html
except INSIGHTS, which the agent writes after reading the numbers.
Only the Python standard library is used.
"""

import csv
import html
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "resources" / "brief_template.html"


def money(value):
    return f"NT${value:,.0f}"


def main():
    if len(sys.argv) != 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) == 2 else 1)

    csv_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])

    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("The CSV file has no rows.")

    drinks = []
    for r in rows:
        cups = int(r["cups_sold"])
        price = float(r["price_ntd"])
        cost = float(r["ingredient_cost_ntd"])
        revenue = cups * price
        profit = cups * (price - cost)
        drinks.append({
            "drink": r["drink"].strip(),
            "cups": cups,
            "price": price,
            "revenue": revenue,
            "profit": profit,
            "margin": profit / revenue * 100 if revenue else 0.0,
        })
    drinks.sort(key=lambda d: d["profit"], reverse=True)

    month = rows[0]["month"].strip()
    total_cups = sum(d["cups"] for d in drinks)
    total_revenue = sum(d["revenue"] for d in drinks)
    total_profit = sum(d["profit"] for d in drinks)
    top_profit = drinks[0]["profit"] or 1

    bars = "\n  ".join(
        f'<div class="bar-row"><span>{html.escape(d["drink"])}</span>'
        f'<div class="bar-track"><div class="bar" style="width:{round(d["profit"] / top_profit * 100)}%"></div></div>'
        f'<span class="bar-value">{money(d["profit"])}</span></div>'
        for d in drinks
    )
    table_rows = "\n      ".join(
        f'<tr><td>{html.escape(d["drink"])}</td><td>{d["cups"]:,}</td><td>{money(d["price"])}</td>'
        f'<td>{money(d["revenue"])}</td><td>{money(d["profit"])}</td><td>{d["margin"]:.1f}%</td></tr>'
        for d in drinks
    )

    page = TEMPLATE.read_text(encoding="utf-8")
    values = {
        "MONTH": html.escape(month),
        "TOTAL_CUPS": f"{total_cups:,}",
        "TOTAL_REVENUE": money(total_revenue),
        "TOTAL_PROFIT": money(total_profit),
        "OVERALL_MARGIN": f"{total_profit / total_revenue * 100:.1f}%",
        "CHART_BARS": bars,
        "TABLE_ROWS": table_rows,
    }
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page, encoding="utf-8")

    print(f"Saved: {out_path}")
    print(f"Month: {month}")
    print(f"Total cups sold: {total_cups:,}")
    print(f"Total revenue: {money(total_revenue)}")
    print(f"Total gross profit: {money(total_profit)}")
    print(f"Overall margin: {total_profit / total_revenue * 100:.1f}%")
    print("By drink (highest gross profit first):")
    for d in drinks:
        print(f"  {d['drink']}: revenue {money(d['revenue'])}, gross profit {money(d['profit'])}, margin {d['margin']:.1f}%")
    print("Next: replace the INSIGHTS placeholder in the HTML file with 3 <li> items.")


if __name__ == "__main__":
    main()
