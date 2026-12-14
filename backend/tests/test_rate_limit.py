from app.core.rate_limit import SlidingWindowRateLimiter


def test_limiter_allows_burst_then_rejects():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=60)
    assert limiter.allow("user-1") is True
    assert limiter.allow("user-1") is True
    assert limiter.allow("user-1") is False
    # Other keys have independent budgets.
    assert limiter.allow("user-2") is True


def test_limiter_window_expires(monkeypatch):
    clock = {"now": 100.0}
    monkeypatch.setattr("app.core.rate_limit.time.monotonic", lambda: clock["now"])

    limiter = SlidingWindowRateLimiter(max_requests=1, window_seconds=10)
    assert limiter.allow("user-1") is True
    assert limiter.allow("user-1") is False

    clock["now"] = 111.0
    assert limiter.allow("user-1") is True
