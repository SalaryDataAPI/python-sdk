"""Women's and men's pay in a country, and pay by age. Needs the Analyst plan for the gap.

Run: SALARY_DATA_API_KEY=... python examples/pay_gap.py fi
"""

import sys

from salarydataapi import APIError, Client

country = sys.argv[1].lower() if len(sys.argv) > 1 else "fi"
with Client() as salary:
    try:
        gap = salary.pay.gender_gap(country)
        ages = salary.pay.by_age(country)
    except APIError as e:
        sys.exit(str(e))
    print("The pay gap, in per cent of men's pay")
    for x in gap.items():
        print(f"  {x['period']}  women {x['female']:>12,.0f}  men {x['male']:>12,.0f} {x['currency']}  {x['gap_pct']}%")
    if not len(gap):
        print("  " + gap.meta.get("note", "Not published by that country."))
    print("\nPay by age")
    for x in ages.items():
        print(f"  {x['age']:<8} {x['value']:>12,.0f} {x['currency']}")
    if not len(ages):
        print("  Not published by that country.")
