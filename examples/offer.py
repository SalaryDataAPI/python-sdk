"""Where a yearly salary sits among people in the same job. Needs the Pro plan.

Run: SALARY_DATA_API_KEY=... python examples/offer.py 90000 us software developers
"""

import sys

from salarydataapi import APIError, Client

amount = float(sys.argv[1]) if len(sys.argv) > 1 else 90000.0
country = sys.argv[2].lower() if len(sys.argv) > 2 else "us"
words = " ".join(sys.argv[3:]) or "software developers"
with Client() as salary:
    try:
        found = salary.occupations.search(words, country=country)
        if not found:
            sys.exit(f"No occupation there is called {words}. Try another word.")
        job = found[0]
        offer = salary.pay.benchmark(country, amount, per="year", occupation=job["id"])
    except APIError as e:
        sys.exit(str(e))
    print(f"{amount:,.0f} {offer['currency']} a year, {job['name']}, {country.upper()} {offer['period']}")
    where = f"percentile {offer['percentile']}" if offer["percentile"] is not None else offer["position"]
    print(f"  {where}, and {offer['to_median']:.0%} of the middle, {offer['median']:,.0f}")
    for x in offer["points"]:
        print(f"  {x['statistic']:<8} {x['value']:>12,.0f}")
