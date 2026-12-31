# Salary Data API: Python client

The official Python client for the [Salary Data API](https://salarydataapi.com): what jobs pay in more than 60 countries. Median, mean and hourly pay by occupation, city or region, industry, age, sex and schooling, the spread from the 10th to the 90th percentile, and years of history, in one format.

[Website](https://salarydataapi.com) · [Documentation](https://salarydataapi.com/documentation) · [Get a free key](https://salarydataapi.com/signup) · [Plans](https://salarydataapi.com/pricing) · [Support](https://salarydataapi.com/support)

```python
from salarydataapi import Client

salary = Client("your key")

for row in salary.pay.headline().items(max=20):
    print(row["country"], row["period"], f"{row['value']:,}", row["currency"], row["name"])
```

That prints the usual pay of 20 countries, and runs on the free key. `name` says what each figure is: `pay.median.monthly` is the middle of pay for a month.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [pay for a job](#pay-for-a-job) · [low, middle and high pay](#low-middle-and-high-pay) · [where a job pays most](#where-a-job-pays-most) · [is an offer good](#is-an-offer-good) · [compare countries](#compare-countries) · [compare jobs](#compare-jobs) · [women and men](#women-and-men) · [age and schooling](#age-and-schooling) · [industries](#industries) · [pay over time](#pay-over-time) · [how many people do a job](#how-many-people-do-a-job) · [inflation and exchange rates](#inflation-and-exchange-rates) · [pandas](#pay-into-pandas)
- [Not every country publishes everything](#not-every-country-publishes-everything)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Pay** | Median, mean and percentiles, by the hour, week, month or year, as each country publishes it |
| **Occupations** | Thousands of job titles, each with its code in the classification it comes from |
| **Places** | Countries, and the states, provinces, counties and cities within them |
| **People** | Age bands, women and men, levels of schooling, full-time and part-time |
| **Industries** | Pay by industry, and for each occupation in one, where a country publishes it |
| **Comparisons** | Countries in US dollars or at purchasing power, pay gaps, growth before and after inflation |
| **Beside it** | Consumer prices, exchange rates and purchasing power |

## Install

```bash
pip install git+https://github.com/SalaryDataAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://salarydataapi.com/signup). No card is needed.
2. Set it as `SALARY_DATA_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from salarydataapi import Client

with Client() as salary:
    usual = salary.countries.headline("us")
    print(usual["value"], usual["currency"], usual["period"], usual["name"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
finland = salary.countries.get("fi")
finland["name"], finland["last_period"]          # ('Finland', '2026-Q3')
finland.data                                     # the plain dict
finland.meta                                     # paging, and notes on the answer
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Free** in [the table below](#every-endpoint), at 100 calls a month: the headline pay of every country for its latest period, what each country holds, the latest exchange rates and new releases. Pay is rounded to the nearest 100 on the free key.

Pay by occupation, area, age, sex or schooling starts with the Starter plan. A call your plan does not reach raises `UpgradeRequiredError`, and its message says what opens it.

## Recipes

### Pay for a job

```python
job = salary.occupations.search("software developers", country="us")[0]
print(job["name"], job["id"])

year = salary.pay.get("us", "pay.median.yearly", occupation=job["id"])[0]
hour = salary.pay.get("us", "pay.median.hourly", occupation=job["id"])[0]
print(year["period"], year["value"], hour["value"], year["currency"])
```

`pay.get` also takes `sex`, `age`, `education`, `hours` and `area`. Its `meta["selection"]` says who the figure covers, and `substituted` is true when the one you asked for is not published and the nearest was given.

The recipes below use the ids of two jobs in the United States: `oc_0z2enbcn` is software developers, `oc_0qyee0hf` registered nurses.

### Low, middle and high pay

```python
spread = salary.occupations.distribution("oc_0z2enbcn", "us", per="year")
for point in ("p10", "p25", "median", "p75", "p90"):
    print(point, spread[point], spread["currency"])
```

### Where a job pays most

```python
for place in salary.occupations.areas("oc_0z2enbcn", "us").items(max=10):
    print(place["name"], place["value"], "from", place["p10"], "to", place["p90"])
```

Set `sort="name"`, or `series="pay.p90.hourly"` for another figure.

### Is an offer good

```python
offer = salary.pay.benchmark("us", 90000, per="year", occupation="oc_0z2enbcn")
print("percentile", offer["percentile"], "or", offer["position"])
print("the middle is", offer["median"], offer["currency"])
```

The amount is in the country's own currency.

### Compare countries

```python
for row in salary.compare.rank().items(max=10):
    print(row["rank"], row["country"], row["yearly_usd"], "US dollars a year")

both = salary.compare.countries(["fi", "at"], "pay.median.monthly")
for row in both:
    print(row["country"], row["value"], row["currency"], row["value_usd"])
print("no such figure in", both.meta.get("not_published_in"))
```

Countries measure pay in different ways, so look at `name`, `hours` and `period` before you set two figures side by side.

### Compare jobs

```python
for row in salary.compare.occupations("us", ["oc_0z2enbcn", "oc_0qyee0hf"]):
    print(row["occupation"], row["value"], row["currency"], row["name"])
```

### Women and men

```python
for row in salary.pay.by_sex("fi").items():
    print(row["period"], "women", row["female"], "men", row["male"], row["currency"])

for row in salary.pay.gender_gap("fi").items():
    print(row["period"], f"{row['gap_pct']}% less for women")
```

`by="occupation"` or `by="age"` gives the gap within each.

### Age and schooling

```python
for row in salary.pay.by_age("fi").items():
    print(row["age"], row["value"], row["currency"])

for row in salary.pay.by_education("fi").items():
    print(row["education"], row["value"], row["currency"])
```

### Industries

```python
industry = salary.industries.list("us")[0]
print(industry["name"], salary.industries.get(industry["id"])["median"])

for row in salary.industries.occupations(industry["id"]).items(max=10):
    print(row["name"], row["median"], row["currency"], "a", row["per"])
```

### Pay over time

```python
series = salary.countries.headline("us")["series"]
for row in salary.series.change(series, "2015").items():
    if row["change_pct"] is not None:
        print(row["period"], row["value"], f"{row['change_pct']:+}% on a year")

salary.series.notes(series)                      # what to know before you compare its years
salary.series.real("se_teda2399")                # in the prices of its latest period
```

Keep the series id to measure the same thing each time. `real` and `converted` give `None` for a year without a price index or a rate.

### How many people do a job

```python
for row in salary.occupations.employment("oc_0z2enbcn", "us", area_type="state").items(max=10):
    print(row["area_name"], row["employment"], row["change_pct"])
```

### Inflation and exchange rates

```python
then = salary.money.adjust("fi", 30000, "2015")
print("30,000 in 2015 is", then["adjusted"], "in", then["to"])

print(salary.money.convert(1000, "GBP", "USD")["converted"])
```

### Pay into pandas

```python
import pandas as pd

df = pd.DataFrame(salary.series.values("se_a98z3qm4").items())
df.set_index("period")["value"].plot()
```

## Not every country publishes everything

Some publish pay by age and schooling, others only by occupation and area. `breakdowns` lists what there is, with the values to use:

```python
finland = salary.countries.breakdowns("fi")
print(finland["age"], finland["education"], finland["hours"])
print(finland["series"], finland["occupations"], "occupations")
```

Ask for something a country does not publish and the answer is an empty list, or a `NotFoundError` that says so.

## Every endpoint

The 71 calls here are described in the [documentation](https://salarydataapi.com/documentation), with every parameter. The last column is the smallest plan that opens a call: each plan includes the ones before it.

### Pay

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `pay.get()` | `GET /v1/pay` | The pay figure you ask for, by occupation, sex, age, schooling, hours or area | Starter |
| `pay.headline()` | `GET /v1/pay/headline` | Every country's headline pay in one call | Free |
| `pay.by_sex()` | `GET /v1/pay/by-sex` | Women's and men's pay side by side, for everyone or one occupation | Starter |
| `pay.by_age()` | `GET /v1/pay/by-age` | Pay in each age band, youngest first | Starter |
| `pay.by_education()` | `GET /v1/pay/by-education` | Pay at each level of schooling | Starter |
| `pay.gender_gap()` | `GET /v1/pay/gender-gap` | How much less women are paid than men, in per cent of men's pay | Analyst |
| `pay.spread()` | `GET /v1/pay/spread` | How unequal pay is: P90/P10, P90/P50, P50/P10 and P75/P25, period by period | Analyst |
| `pay.minimum_wage()` | `GET /v1/pay/minimum-wage` | The minimum wage against median and mean pay, year by year | Pro |
| `pay.occupation_premium()` | `GET /v1/pay/occupation-premium` | Each occupation's pay against that of every occupation, where 100 is the same | Analyst |
| `pay.premiums()` | `GET /v1/pay/premiums` | The pay of each age band, level of schooling or hours against everyone's | Analyst |
| `pay.benchmark()` | `GET /v1/benchmark` | Where an amount of pay sits among similar people, as a percentile | Pro |

### Occupations

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `occupations.list()` | `GET /v1/occupations` | Every occupation with pay, the most widely published first | Starter |
| `occupations.search()` | `GET /v1/occupations/search` | Occupations whose name or code matches | Starter |
| `occupations.get()` | `GET /v1/occupations/{id}` | One occupation: its code, and the countries that publish pay for it | Starter |
| `occupations.pay()` | `GET /v1/occupations/{id}/pay` | The latest pay of an occupation in every country that publishes it | Analyst |
| `occupations.countries()` | `GET /v1/occupations/{id}/countries` | The countries that publish an occupation, with the periods each has | Analyst |
| `occupations.history()` | `GET /v1/occupations/{id}/history` | The pay of an occupation in one country over every period | Starter |
| `occupations.distribution()` | `GET /v1/occupations/{id}/distribution` | The pay of an occupation from the 10th to the 90th percentile, for a country or one area | Starter |
| `occupations.compare()` | `GET /v1/occupations/{id}/compare` | The pay of an occupation in the countries you name, in US dollars | Analyst |
| `occupations.areas()` | `GET /v1/occupations/{id}/areas` | The pay of an occupation in every area of a country, best paid first | Starter |
| `occupations.employment()` | `GET /v1/occupations/{id}/employment` | How many people do the job, by area and year | Starter |

### Countries

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `countries.list()` | `GET /v1/countries` | Every country with figures, its currency and how much it publishes | Free |
| `countries.get()` | `GET /v1/countries/{cc}` | One country: its tables, its years and the breakdowns it publishes | Free |
| `countries.headline()` | `GET /v1/countries/{cc}/headline` | A country's headline pay: the median where it publishes one, else the mean | Free |
| `countries.history()` | `GET /v1/countries/{cc}/history` | A country's headline pay over every period, oldest first | Starter |
| `countries.breakdowns()` | `GET /v1/countries/{cc}/breakdowns` | Every sex, age band, level of schooling, hours and statistic a country publishes | Starter |
| `countries.occupations()` | `GET /v1/countries/{cc}/occupations` | The occupations a country publishes, with their latest pay | Starter |
| `countries.areas()` | `GET /v1/countries/{cc}/areas` | The states, provinces, counties or cities a country publishes pay for | Starter |
| `countries.tables()` | `GET /v1/countries/{cc}/tables` | The pay tables a country publishes | Starter |
| `countries.releases()` | `GET /v1/countries/{cc}/releases` | The releases from a country, newest first | Starter |

### Comparisons

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `compare.countries()` | `GET /v1/compare/countries` | The countries you name, in their own currency and in US dollars | Pro |
| `compare.occupations()` | `GET /v1/compare/occupations` | The occupations you name in one country | Starter |
| `compare.periods()` | `GET /v1/compare/periods` | One series in two periods, as published and in today's prices | Starter |
| `compare.growth()` | `GET /v1/compare/growth` | Each country's pay growth over some years, before and after inflation | Pro |
| `compare.rank()` | `GET /v1/rank` | Every country ranked on a year's headline pay in US dollars | Pro |

### Areas

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `areas.get()` | `GET /v1/areas/{id}` | One area: its country and how many pay series it has | Starter |
| `areas.occupations()` | `GET /v1/areas/{id}/occupations` | The latest pay of each occupation in an area | Starter |

### Industries

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `industries.list()` | `GET /v1/industries` | The industries pay is published by | Starter |
| `industries.get()` | `GET /v1/industries/{id}` | One industry, with its pay for every occupation together | Starter |
| `industries.occupations()` | `GET /v1/industries/{id}/occupations` | The pay of each occupation in an industry, best paid first | Starter |

### World regions

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `regions.list()` | `GET /v1/regions` | The six regions, and how many countries each has | Free |
| `regions.get()` | `GET /v1/regions/{region}` | The countries of a region, each with its headline pay | Starter |
| `regions.compare()` | `GET /v1/regions/{region}/compare` | The countries of a region on one figure, in US dollars, highest first | Pro |

### Series

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `series.list()` | `GET /v1/series` | The series that match a country, a statistic and any breakdown | Starter |
| `series.get()` | `GET /v1/series/{id}` | One series: what it measures, who it covers and its periods | Starter |
| `series.values()` | `GET /v1/series/{id}/observations` | Every figure of a series, oldest first, for the country or one area | Starter |
| `series.latest()` | `GET /v1/series/{id}/latest` | The latest figure of a series | Starter |
| `series.change()` | `GET /v1/series/{id}/change` | Each period against the one a year before | Starter |
| `series.real()` | `GET /v1/series/{id}/real` | A series in the prices of its latest period | Starter |
| `series.converted()` | `GET /v1/series/{id}/converted` | A series in US dollars, euros or at purchasing power | Pro |
| `series.areas()` | `GET /v1/series/{id}/areas` | The latest figure of a series in every area | Starter |
| `series.notes()` | `GET /v1/series/{id}/notes` | What bears on comparing the years of a series, such as a break or a new occupation code | Starter |
| `series.freshness()` | `GET /v1/series/{id}/freshness` | Whether the latest figure of a series is the newest held, and when the next is likely | Starter |

### Tables

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `tables.list()` | `GET /v1/tables` | Every pay table, newest changes first | Starter |
| `tables.get()` | `GET /v1/tables/{id}` | One table: what it holds and how it is broken down | Starter |
| `tables.series()` | `GET /v1/tables/{id}/series` | The series in a table | Starter |
| `tables.values()` | `GET /v1/tables/{id}/observations` | Every figure of a table for one period | Starter |

### Exchange rates and prices

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `money.currencies()` | `GET /v1/currencies` | Every currency, with its latest rate to the US dollar | Free |
| `money.rates()` | `GET /v1/context/exchange/{currency}` | A currency against the US dollar and the euro, by month, quarter or year | Starter |
| `money.prices()` | `GET /v1/context/prices/{cc}` | A country's consumer price index | Starter |
| `money.ppp()` | `GET /v1/context/ppp/{cc}` | Units of a currency to one international dollar, by year | Starter |
| `money.convert()` | `GET /v1/convert` | An amount in another currency, at the average rate of a period | Pro |
| `money.adjust()` | `GET /v1/adjust` | An amount of one year in the prices of another | Starter |

### Releases

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `releases.list()` | `GET /v1/releases` | New and changed pay tables, newest first | Free |
| `releases.latest()` | `GET /v1/releases/latest` | Each country's latest release | Free |
| `releases.get()` | `GET /v1/releases/{id}` | One release: its table and the periods it brought | Free |

### Reference

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `reference.coverage()` | `GET /v1/coverage` | Each country's tables, series, figures, years and breakdowns | Free |
| `reference.glossary()` | `GET /v1/glossary` | Every statistic and pay period in plain words | Free |
| `reference.changelog()` | `GET /v1/changelog` | Every change to the API, newest first | Free |

### Account

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | `GET /v1/usage` | Your plan, the calls made and when they start again | Free |
| `account.status()` | `GET /v1/status` | Whether the API answers, and how current its figures are | Free |

## Paging

Long lists come in pages. `per_page` sets how many rows each one holds, 200 at most. `items()` walks all of them, fetching as it goes:

```python
for x in salary.countries.occupations("us", "engineer").items():     # every engineer
    ...
for x in salary.occupations.list(country="us").items(max=20):        # the first 20
    ...
for page in salary.countries.list().pages():
    print(page.meta["count"], "of", page.meta["total"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from salarydataapi import AsyncClient

async def main():
    async with AsyncClient() as salary:
        a, b = await asyncio.gather(salary.countries.get("us"), salary.countries.get("fi"))
        print(a["name"], b["name"])
        page = await salary.pay.headline()
        async for row in page.items():
            print(row["country"], row["value"], row["currency"])

asyncio.run(main())
```

## Errors

Every error extends `SalaryDataAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The call, or the figure, is on a bigger plan |
| `NotFoundError` | Nothing is held or published under that country, id or period |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls in a second, and the retries ran out |
| `QuotaExceededError` | The month's calls are spent. They start again on the first |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from salarydataapi import NotFoundError, UpgradeRequiredError

try:
    salary.pay.minimum_wage("us")
except NotFoundError:
    print("No minimum wage among the figures of that country")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://salarydataapi.com/documentation/errors).

## Limits and retries

- Over the limit of calls a second, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `salary.account.usage()` says how many calls are left this month, and never counts as one.

The limits for each plan are on the [plans page](https://salarydataapi.com/pricing).

## Settings

```python
Client(
    api_key=None,          # or SALARY_DATA_API_KEY
    timeout=60.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `salary.get("/v1/series/{id}/observations", {"id": "se_a98z3qm4", "from": "2020"})`.

## Questions

**Is there a free salary API?** Yes. A [free key](https://salarydataapi.com/signup) reads the headline pay of every country, what each one holds, the latest exchange rates and new releases, at 100 calls a month.

**Is it average or median pay?** Both, where a country publishes both. The name of a figure says which: `pay.median.yearly` or `pay.mean.yearly`. The headline is the median where there is one.

**Before or after tax?** Before, unless the name ends in `.net`.

**How new are the figures?** `last_period` in `salary.reference.coverage()` says it for each country, and `salary.series.freshness()` when the next figure of a series is expected.

**Are these figures for a single company or job advert?** No. They are statistics for groups of workers.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://salarydataapi.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://salarydataapi.com/support). For this client, open an [issue](https://github.com/SalaryDataAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE).
