"""The usual pay in every country, and the newest releases. Works on the free key, in two or three calls.

Run: SALARY_DATA_API_KEY=... python examples/quickstart.py
"""

from salarydataapi import Client

with Client() as salary:
    print("The usual pay in each country")
    for x in salary.pay.headline(per_page=100).items():
        # "pay.median.monthly" reads "median monthly". A few countries do not say whether theirs is a median or a mean.
        what = " ".join(x["name"].split(".")[1:])
        print(f"  {x['country'].upper()}  {x['value']:>14,.0f} {x['currency']}  {what:<16} {x['period']}")

    print("\nNew in the last days")
    for x in salary.releases.list(per_page=10).items(max=10):
        print(f"  {x['published_at'][:10]}  {x['country'].upper()}  {x['period'] or '':<8} {x['title'][:80]}")
