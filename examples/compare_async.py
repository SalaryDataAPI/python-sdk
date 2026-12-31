"""The usual pay in several countries, read at the same time. Works on the free key.

Run: SALARY_DATA_API_KEY=... python examples/compare_async.py us fi jp
"""

import asyncio
import sys

from salarydataapi import AsyncClient


async def main():
    codes = [c.lower() for c in sys.argv[1:]] or ["us", "fi", "jp"]
    async with AsyncClient() as salary:
        found = await asyncio.gather(*(salary.countries.headline(code) for code in codes))
    for x in found:
        print(f"{x['country'].upper()}  {x['value']:>12,.0f} {x['currency']}  {x['name']}, {x['period']}")


asyncio.run(main())
