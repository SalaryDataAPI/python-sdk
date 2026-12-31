from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import salarydataapi
from salarydataapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    SalaryDataAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(salary, q):
    q.page({})
    salary.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.salarydataapi.com/v1/usage"
    assert "key_test" not in repr(salary)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("SALARY_DATA_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(SalaryDataAPIError, match="free key"):
            salarydataapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("SALARY_DATA_API_KEY", " key_env ")
    assert salarydataapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(salary, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    salary.series.values("se_1", date(2026, 12, 1), late, per_page=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "per_page": "10"}
    q.page([])
    salary.money.convert(1000, "GBP", "USD", period="2026-11")
    assert (q.path(), q.query()) == ("/v1/convert", {"amount": "1000", "from": "GBP", "to": "USD", "period": "2026-11"})
    q.page([])
    salary.series.converted("se_1", "eur", date_from="2020")
    assert (q.path(), q.query()) == ("/v1/series/se_1/converted", {"to": "eur", "from": "2020"})
    q.page([])
    salary.compare.countries(["gb", "fi"], "pay.mean.hourly")
    assert (q.path(), q.query()) == ("/v1/compare/countries", {"countries": "gb,fi", "series": "pay.mean.hourly"})
    q.page([])
    salary.releases.list("fi", since=date(2026, 12, 1))
    assert q.query() == {"country": "fi", "since": "2026-12-01"}


def test_ids_are_escaped_and_required(salary, q):
    q.page({})
    salary.countries.get("a/b c?")
    assert q.path() == "/v1/countries/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="cc is required"):
        salary.countries.get("")


def test_an_answer_behaves_like_its_data(salary, q):
    q.json(200, {"data": {"name": "Finland", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = salary.countries.get("fi")
    assert p["name"] == "Finland" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == salarydataapi.RateLimit(10, 9, 12, 49) == salary.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(salary, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = salary.series.get("mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == salarydataapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(salary, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(salary.releases.list(country="fi").items()) == [1, 2, 3]
    assert q.query() == {"country": "fi", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(salary, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(salary.occupations.search("a job", page=3).items()) == [1, 2]
    assert q.query() == {"q": "a job", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(salary, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(salary.series.values("se_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/series/se_1/observations", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(salary, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(salary.pay.headline().items(max=3)) == [1, 2, 3]
    assert list(salarydataapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(salary, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(salary.compare.growth(10, sort="nominal").items()) == [1, 2]
    assert q.query() == {"years": "10", "sort": "nominal", "page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(salary, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(salary.pay.headline().items()) == [1] and len(q.requests) == 1


def test_rows_beside_other_details_are_found(salary, q):
    q.page({"percentile": 15, "points": [1, 2]})
    offer = salary.pay.benchmark("us", 90000)
    assert offer["percentile"] == 15 and list(offer.items()) == [1, 2]


def test_a_count_named_matches_is_not_taken_for_rows(salary, q):
    q.page({"country": "fi", "breakdowns": ["age"]})
    assert list(salary.countries.get("fi").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(salary, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(salary.releases.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(salary, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan="Starter")
    with pytest.raises(cls) as e:
        salary.series.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "Starter"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(salary, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        salary.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        salary.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(salary, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    salary.pay.headline()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(salary, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        salary.pay.headline()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(salary, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert salary.pay.headline().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        salary.pay.headline()


def test_any_path_can_be_asked_for_directly(salary, q):
    q.page({})
    salary.get("v1/series/{id}/observations", {"id": "se_1", "from": "2020"})
    assert (q.path(), q.query()) == ("/v1/series/se_1/observations", {"from": "2020"})
