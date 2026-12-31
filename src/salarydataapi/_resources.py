"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~salarydataapi.Client` a call returns a :class:`~salarydataapi.Response`, on
:class:`~salarydataapi.AsyncClient` an awaitable :class:`~salarydataapi.AsyncResponse`.

Each description ends with the smallest plan that opens it: https://salarydataapi.com/pricing

``country`` is two letters, such as ``us``. ``series`` names a figure as ``pay.<statistic>.<period>``, such as
``pay.median.yearly``, ``pay.mean.hourly`` or ``pay.p90.monthly``. A period is ``2025``, ``2025-Q1`` or ``2025-01``. An id
starts with what it is: ``oc_`` an occupation, ``se_`` a series, ``ar_`` an area, ``in_`` an industry, ``tb_`` a table and
``rl_`` a release.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""A year as ``2025``, a quarter as ``2025-Q1``, a month as ``2025-01``, or a date, which is read as its month."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods use other names.
        wire = {"date_from": "from", "date_to": "to", "from_currency": "from", "to_currency": "to"}
        named = {wire.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Pay(_Resource[R]):
    """Pay in one country, for everyone or a narrower group."""

    def get(self, country: str, series: Optional[str] = None, *, occupation: Optional[str] = None,
            isco: Optional[str] = None, sex: Optional[str] = None, age: Optional[str] = None,
            education: Optional[str] = None, hours: Optional[str] = None, area: Optional[str] = None,
            period: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
            per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay``: the pay figure you ask for, by occupation, sex, age, schooling, hours or area.
        ``meta["selection"]`` says what it covers. Plan: Starter."""
        return self._get("/v1/pay", country=country, series=series, occupation=occupation, isco=isco, sex=sex,
                         age=age, education=education, hours=hours, area=area, period=period, date_from=date_from,
                         date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def headline(self, region: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/headline``: every country's headline pay in one call. Plan: Free."""
        return self._get("/v1/pay/headline", region=region, per_page=per_page, page=page, cursor=cursor)

    def by_sex(self, country: str, series: Optional[str] = None, *, occupation: Optional[str] = None,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/by-sex``: women's and men's pay side by side, for everyone or one occupation. Plan:
        Starter."""
        return self._get("/v1/pay/by-sex", country=country, series=series, occupation=occupation, per_page=per_page,
                         page=page, cursor=cursor)

    def by_age(self, country: str, series: Optional[str] = None, *, sex: Optional[str] = None,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/by-age``: pay in each age band, youngest first. Plan: Starter."""
        return self._get("/v1/pay/by-age", country=country, series=series, sex=sex, per_page=per_page, page=page,
                         cursor=cursor)

    def by_education(self, country: str, series: Optional[str] = None, *, per_page: Optional[int] = None,
                     page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/by-education``: pay at each level of schooling. Plan: Starter."""
        return self._get("/v1/pay/by-education", country=country, series=series, per_page=per_page, page=page,
                         cursor=cursor)

    def gender_gap(self, country: str, series: Optional[str] = None, *, by: Optional[str] = None,
                   per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/gender-gap``: how much less women are paid than men, in per cent of men's pay. Plan:
        Analyst."""
        return self._get("/v1/pay/gender-gap", country=country, series=series, by=by, per_page=per_page, page=page,
                         cursor=cursor)

    def spread(self, country: str, occupation: Optional[str] = None, *, per: Optional[str] = None,
               date_from: Optional[Day] = None, date_to: Optional[Day] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/spread``: how unequal pay is: P90/P10, P90/P50, P50/P10 and P75/P25, period by
        period. Plan: Analyst."""
        return self._get("/v1/pay/spread", country=country, occupation=occupation, per=per, date_from=date_from,
                         date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def minimum_wage(self, country: str, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                     per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/minimum-wage``: the minimum wage against median and mean pay, year by year. Plan:
        Pro."""
        return self._get("/v1/pay/minimum-wage", country=country, date_from=date_from, date_to=date_to,
                         per_page=per_page, page=page, cursor=cursor)

    def occupation_premium(self, country: str, series: Optional[str] = None, *, per_page: Optional[int] = None,
                           page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/occupation-premium``: each occupation's pay against that of every occupation, where
        100 is the same. Plan: Analyst."""
        return self._get("/v1/pay/occupation-premium", country=country, series=series, per_page=per_page, page=page,
                         cursor=cursor)

    def premiums(self, country: str, by: str, *, series: Optional[str] = None, per_page: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/pay/premiums``: the pay of each age band, level of schooling or hours against everyone's.
        Plan: Analyst."""
        return self._get("/v1/pay/premiums", country=country, by=by, series=series, per_page=per_page, page=page,
                         cursor=cursor)

    def benchmark(self, country: str, amount: float, *, per: Optional[str] = None, occupation: Optional[str] = None,
                  area: Optional[str] = None, sex: Optional[str] = None, age: Optional[str] = None,
                  education: Optional[str] = None, hours: Optional[str] = None) -> R:
        """``GET /v1/benchmark``: where an amount of pay sits among similar people, as a percentile. Plan:
        Pro."""
        return self._get("/v1/benchmark", country=country, amount=amount, per=per, occupation=occupation, area=area,
                         sex=sex, age=age, education=education, hours=hours)


class Occupations(_Resource[R]):
    """Occupations, in every classification."""

    def list(self, country: Optional[str] = None, *, classification: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations``: every occupation with pay, the most widely published first. Plan:
        Starter."""
        return self._get("/v1/occupations", country=country, classification=classification, per_page=per_page,
                         page=page, cursor=cursor)

    def search(self, q: str, *, country: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations/search``: occupations whose name or code matches. Plan: Starter."""
        return self._get("/v1/occupations/search", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, occupation_id: str) -> R:
        """``GET /v1/occupations/{id}``: one occupation: its code, and the countries that publish pay for it.
        Plan: Starter."""
        return self._get("/v1/occupations/{id}", id=occupation_id)

    def pay(self, occupation_id: str, series: Optional[str] = None, *, per_page: Optional[int] = None,
            page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/pay``: the latest pay of an occupation in every country that publishes
        it. Plan: Analyst."""
        return self._get("/v1/occupations/{id}/pay", id=occupation_id, series=series, per_page=per_page, page=page,
                         cursor=cursor)

    def countries(self, occupation_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/countries``: the countries that publish an occupation, with the periods
        each has. Plan: Analyst."""
        return self._get("/v1/occupations/{id}/countries", id=occupation_id, per_page=per_page, page=page,
                         cursor=cursor)

    def history(self, occupation_id: str, country: str, series: Optional[str] = None, *,
                date_from: Optional[Day] = None, date_to: Optional[Day] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/history``: the pay of an occupation in one country over every period.
        Plan: Starter."""
        return self._get("/v1/occupations/{id}/history", id=occupation_id, country=country, series=series,
                         date_from=date_from, date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def distribution(self, occupation_id: str, country: str, per: Optional[str] = None, *,
                     area: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/distribution``: the pay of an occupation from the 10th to the 90th
        percentile, for a country or one area. Plan: Starter."""
        return self._get("/v1/occupations/{id}/distribution", id=occupation_id, country=country, per=per, area=area)

    def compare(self, occupation_id: str, countries: Union[str, Sequence[str]], series: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/compare``: the pay of an occupation in the countries you name, in US
        dollars. Plan: Analyst."""
        return self._get("/v1/occupations/{id}/compare", id=occupation_id, countries=countries, series=series)

    def areas(self, occupation_id: str, country: str, series: Optional[str] = None, *, per: Optional[str] = None,
              sort: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/areas``: the pay of an occupation in every area of a country, best paid
        first. Plan: Starter."""
        return self._get("/v1/occupations/{id}/areas", id=occupation_id, country=country, series=series, per=per,
                         sort=sort, per_page=per_page, page=page, cursor=cursor)

    def employment(self, occupation_id: str, country: str, *, area: Optional[str] = None,
                   area_type: Optional[str] = None, sort: Optional[str] = None, date_from: Optional[Day] = None,
                   date_to: Optional[Day] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                   cursor: Optional[str] = None) -> R:
        """``GET /v1/occupations/{id}/employment``: how many people do the job, by area and year. Plan:
        Starter."""
        return self._get("/v1/occupations/{id}/employment", id=occupation_id, country=country, area=area,
                         area_type=area_type, sort=sort, date_from=date_from, date_to=date_to, per_page=per_page,
                         page=page, cursor=cursor)


class Countries(_Resource[R]):
    """Countries, and what each one publishes."""

    def list(self, region: Optional[str] = None, *, sort: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/countries``: every country with figures, its currency and how much it publishes. Plan:
        Free."""
        return self._get("/v1/countries", region=region, sort=sort, per_page=per_page, page=page, cursor=cursor)

    def get(self, country: str) -> R:
        """``GET /v1/countries/{cc}``: one country: its tables, its years and the breakdowns it publishes.
        Plan: Free."""
        return self._get("/v1/countries/{cc}", cc=country)

    def headline(self, country: str) -> R:
        """``GET /v1/countries/{cc}/headline``: a country's headline pay: the median where it publishes one,
        else the mean. Plan: Free."""
        return self._get("/v1/countries/{cc}/headline", cc=country)

    def history(self, country: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/countries/{cc}/history``: a country's headline pay over every period, oldest first. Plan:
        Starter."""
        return self._get("/v1/countries/{cc}/history", cc=country, date_from=date_from, date_to=date_to,
                         per_page=per_page, page=page, cursor=cursor)

    def breakdowns(self, country: str) -> R:
        """``GET /v1/countries/{cc}/breakdowns``: every sex, age band, level of schooling, hours and statistic
        a country publishes. Plan: Starter."""
        return self._get("/v1/countries/{cc}/breakdowns", cc=country)

    def occupations(self, country: str, q: Optional[str] = None, *, series: Optional[str] = None,
                    per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/countries/{cc}/occupations``: the occupations a country publishes, with their latest pay.
        Plan: Starter."""
        return self._get("/v1/countries/{cc}/occupations", cc=country, q=q, series=series, per_page=per_page,
                         page=page, cursor=cursor)

    def areas(self, country: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/countries/{cc}/areas``: the states, provinces, counties or cities a country publishes pay
        for. Plan: Starter."""
        return self._get("/v1/countries/{cc}/areas", cc=country, per_page=per_page, page=page, cursor=cursor)

    def tables(self, country: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/countries/{cc}/tables``: the pay tables a country publishes. Plan: Starter."""
        return self._get("/v1/countries/{cc}/tables", cc=country, per_page=per_page, page=page, cursor=cursor)

    def releases(self, country: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/countries/{cc}/releases``: the releases from a country, newest first. Plan: Starter."""
        return self._get("/v1/countries/{cc}/releases", cc=country, per_page=per_page, page=page, cursor=cursor)


class Compare(_Resource[R]):
    """Countries, occupations and periods side by side."""

    def countries(self, countries: Union[str, Sequence[str]], series: Optional[str] = None) -> R:
        """``GET /v1/compare/countries``: the countries you name, in their own currency and in US dollars.
        Plan: Pro."""
        return self._get("/v1/compare/countries", countries=countries, series=series)

    def occupations(self, country: str, occupations: Union[str, Sequence[str]], *, series: Optional[str] = None) -> R:
        """``GET /v1/compare/occupations``: the occupations you name in one country. Plan: Starter."""
        return self._get("/v1/compare/occupations", country=country, occupations=occupations, series=series)

    def periods(self, series: str, date_from: Day, date_to: Optional[Day] = None) -> R:
        """``GET /v1/compare/periods``: one series in two periods, as published and in today's prices. Plan:
        Starter."""
        return self._get("/v1/compare/periods", series=series, date_from=date_from, date_to=date_to)

    def growth(self, years: Optional[int] = None, *, region: Optional[str] = None, sort: Optional[str] = None,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/compare/growth``: each country's pay growth over some years, before and after inflation.
        Plan: Pro."""
        return self._get("/v1/compare/growth", years=years, region=region, sort=sort, per_page=per_page, page=page,
                         cursor=cursor)

    def rank(self, region: Optional[str] = None, *, by: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/rank``: every country ranked on a year's headline pay in US dollars. Plan: Pro."""
        return self._get("/v1/rank", region=region, by=by, per_page=per_page, page=page, cursor=cursor)


class Areas(_Resource[R]):
    """Places within a country."""

    def get(self, area_id: str) -> R:
        """``GET /v1/areas/{id}``: one area: its country and how many pay series it has. Plan: Starter."""
        return self._get("/v1/areas/{id}", id=area_id)

    def occupations(self, area_id: str, q: Optional[str] = None, *, per_page: Optional[int] = None,
                    page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/areas/{id}/occupations``: the latest pay of each occupation in an area. Plan: Starter."""
        return self._get("/v1/areas/{id}/occupations", id=area_id, q=q, per_page=per_page, page=page, cursor=cursor)


class Industries(_Resource[R]):
    """Industries."""

    def list(self, country: Optional[str] = None, q: Optional[str] = None, *, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/industries``: the industries pay is published by. Plan: Starter."""
        return self._get("/v1/industries", country=country, q=q, per_page=per_page, page=page, cursor=cursor)

    def get(self, industry_id: str) -> R:
        """``GET /v1/industries/{id}``: one industry, with its pay for every occupation together. Plan:
        Starter."""
        return self._get("/v1/industries/{id}", id=industry_id)

    def occupations(self, industry_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                    cursor: Optional[str] = None) -> R:
        """``GET /v1/industries/{id}/occupations``: the pay of each occupation in an industry, best paid
        first. Plan: Starter."""
        return self._get("/v1/industries/{id}/occupations", id=industry_id, per_page=per_page, page=page,
                         cursor=cursor)


class Regions(_Resource[R]):
    """World regions, each a group of countries."""

    def list(self) -> R:
        """``GET /v1/regions``: the six regions, and how many countries each has. Plan: Free."""
        return self._get("/v1/regions")

    def get(self, region: str) -> R:
        """``GET /v1/regions/{region}``: the countries of a region, each with its headline pay. Plan:
        Starter."""
        return self._get("/v1/regions/{region}", region=region)

    def compare(self, region: str, series: Optional[str] = None) -> R:
        """``GET /v1/regions/{region}/compare``: the countries of a region on one figure, in US dollars,
        highest first. Plan: Pro."""
        return self._get("/v1/regions/{region}/compare", region=region, series=series)


class Series(_Resource[R]):
    """Single pay series, by id: one thing measured the same way over time."""

    def list(self, country: str, series: Optional[str] = None, *, occupation: Optional[str] = None,
             isco: Optional[str] = None, sex: Optional[str] = None, age: Optional[str] = None,
             education: Optional[str] = None, hours: Optional[str] = None, table: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/series``: the series that match a country, a statistic and any breakdown. Plan:
        Starter."""
        return self._get("/v1/series", country=country, series=series, occupation=occupation, isco=isco, sex=sex,
                         age=age, education=education, hours=hours, table=table, per_page=per_page, page=page,
                         cursor=cursor)

    def get(self, series_id: str) -> R:
        """``GET /v1/series/{id}``: one series: what it measures, who it covers and its periods. Plan:
        Starter."""
        return self._get("/v1/series/{id}", id=series_id)

    def values(self, series_id: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
               area: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/series/{id}/observations``: every figure of a series, oldest first, for the country or
        one area. Plan: Starter."""
        return self._get("/v1/series/{id}/observations", id=series_id, date_from=date_from, date_to=date_to,
                         area=area, per_page=per_page, page=page, cursor=cursor)

    def latest(self, series_id: str) -> R:
        """``GET /v1/series/{id}/latest``: the latest figure of a series. Plan: Starter."""
        return self._get("/v1/series/{id}/latest", id=series_id)

    def change(self, series_id: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/series/{id}/change``: each period against the one a year before. Plan: Starter."""
        return self._get("/v1/series/{id}/change", id=series_id, date_from=date_from, date_to=date_to,
                         per_page=per_page, page=page, cursor=cursor)

    def real(self, series_id: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/series/{id}/real``: a series in the prices of its latest period. Plan: Starter."""
        return self._get("/v1/series/{id}/real", id=series_id, date_from=date_from, date_to=date_to,
                         per_page=per_page, page=page, cursor=cursor)

    def converted(self, series_id: str, to: str = "usd", *, date_from: Optional[Day] = None,
                  per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/series/{id}/converted``: a series in US dollars, euros or at purchasing power. Plan:
        Pro."""
        return self._get("/v1/series/{id}/converted", id=series_id, to_currency=to, date_from=date_from,
                         per_page=per_page, page=page, cursor=cursor)

    def areas(self, series_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/series/{id}/areas``: the latest figure of a series in every area. Plan: Starter."""
        return self._get("/v1/series/{id}/areas", id=series_id, per_page=per_page, page=page, cursor=cursor)

    def notes(self, series_id: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
              per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/series/{id}/notes``: what bears on comparing the years of a series, such as a break or a
        new occupation code. Plan: Starter."""
        return self._get("/v1/series/{id}/notes", id=series_id, date_from=date_from, date_to=date_to,
                         per_page=per_page, page=page, cursor=cursor)

    def freshness(self, series_id: str) -> R:
        """``GET /v1/series/{id}/freshness``: whether the latest figure of a series is the newest held, and
        when the next is likely. Plan: Starter."""
        return self._get("/v1/series/{id}/freshness", id=series_id)


class Tables(_Resource[R]):
    """The tables pay is published in."""

    def list(self, country: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/tables``: every pay table, newest changes first. Plan: Starter."""
        return self._get("/v1/tables", country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, table_id: str) -> R:
        """``GET /v1/tables/{id}``: one table: what it holds and how it is broken down. Plan: Starter."""
        return self._get("/v1/tables/{id}", id=table_id)

    def series(self, table_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/tables/{id}/series``: the series in a table. Plan: Starter."""
        return self._get("/v1/tables/{id}/series", id=table_id, per_page=per_page, page=page, cursor=cursor)

    def values(self, table_id: str, period: Optional[str] = None, *, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/tables/{id}/observations``: every figure of a table for one period. Plan: Starter."""
        return self._get("/v1/tables/{id}/observations", id=table_id, period=period, per_page=per_page, page=page,
                         cursor=cursor)


class Money(_Resource[R]):
    """Exchange rates, prices and purchasing power."""

    def currencies(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                   cursor: Optional[str] = None) -> R:
        """``GET /v1/currencies``: every currency, with its latest rate to the US dollar. Plan: Free."""
        return self._get("/v1/currencies", per_page=per_page, page=page, cursor=cursor)

    def rates(self, currency: str, freq: Optional[str] = None, *, date_from: Optional[Day] = None,
              date_to: Optional[Day] = None, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/context/exchange/{currency}``: a currency against the US dollar and the euro, by month,
        quarter or year. Plan: Starter."""
        return self._get("/v1/context/exchange/{currency}", currency=currency, freq=freq, date_from=date_from,
                         date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def prices(self, country: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/context/prices/{cc}``: a country's consumer price index. Plan: Starter."""
        return self._get("/v1/context/prices/{cc}", cc=country, date_from=date_from, date_to=date_to,
                         per_page=per_page, page=page, cursor=cursor)

    def ppp(self, country: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
            cursor: Optional[str] = None) -> R:
        """``GET /v1/context/ppp/{cc}``: units of a currency to one international dollar, by year. Plan:
        Starter."""
        return self._get("/v1/context/ppp/{cc}", cc=country, per_page=per_page, page=page, cursor=cursor)

    def convert(self, amount: float, from_currency: str, to_currency: str, *, period: Optional[str] = None) -> R:
        """``GET /v1/convert``: an amount in another currency, at the average rate of a period. Plan: Pro."""
        return self._get("/v1/convert", amount=amount, from_currency=from_currency, to_currency=to_currency, period=period)

    def adjust(self, country: str, amount: float, date_from: Day, date_to: Optional[Day] = None) -> R:
        """``GET /v1/adjust``: an amount of one year in the prices of another. Plan: Starter."""
        return self._get("/v1/adjust", country=country, amount=amount, date_from=date_from, date_to=date_to)


class Releases(_Resource[R]):
    """New and changed tables."""

    def list(self, country: Optional[str] = None, *, since: Optional[Day] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/releases``: new and changed pay tables, newest first. Plan: Free."""
        return self._get("/v1/releases", country=country, since=since, per_page=per_page, page=page, cursor=cursor)

    def latest(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/releases/latest``: each country's latest release. Plan: Free."""
        return self._get("/v1/releases/latest", per_page=per_page, page=page, cursor=cursor)

    def get(self, release_id: str) -> R:
        """``GET /v1/releases/{id}``: one release: its table and the periods it brought. Plan: Free."""
        return self._get("/v1/releases/{id}", id=release_id)


class Reference(_Resource[R]):
    """What is held, and what the words mean."""

    def coverage(self, region: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/coverage``: each country's tables, series, figures, years and breakdowns. Plan: Free."""
        return self._get("/v1/coverage", region=region, per_page=per_page, page=page, cursor=cursor)

    def glossary(self) -> R:
        """``GET /v1/glossary``: every statistic and pay period in plain words. Plan: Free."""
        return self._get("/v1/glossary")

    def changelog(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/changelog``: every change to the API, newest first. Plan: Free."""
        return self._get("/v1/changelog", per_page=per_page, page=page, cursor=cursor)


class Account(_Resource[R]):
    """Your plan and the state of the API."""

    def usage(self) -> R:
        """``GET /v1/usage``: your plan, the calls made and when they start again. Never counts as a call.
        Plan: Free."""
        return self._get("/v1/usage")

    def status(self) -> R:
        """``GET /v1/status``: whether the API answers, and how current its figures are. Plan: Free."""
        return self._get("/v1/status")
