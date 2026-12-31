"""The areas that pay a job the most. Needs the Starter plan.

Run: SALARY_DATA_API_KEY=... python examples/best_places.py us registered nurses
"""

import sys

from salarydataapi import APIError, Client

country = sys.argv[1].lower() if len(sys.argv) > 1 else "us"
words = " ".join(sys.argv[2:]) or "registered nurses"
with Client() as salary:
    try:
        found = salary.occupations.search(words, country=country)
        if not found:
            sys.exit(f"No occupation there is called {words}. Try another word.")
        job = found[0]
        places = salary.occupations.areas(job["id"], country, per_page=15)
    except APIError as e:
        sys.exit(str(e))
    print(f"{job['name']}, {country.upper()}")
    for x in places.items(max=15):
        low, high = x["p10"], x["p90"]
        spread = f"{low:>12,.0f} to {high:,.0f}" if low is not None and high is not None else ""
        print(f"  {x['name'][:42]:<42} {x['value']:>12,.0f} {x['currency']} a {x['per']} {spread}")
    if not len(places):
        print("  That country does not publish this job by area.")
