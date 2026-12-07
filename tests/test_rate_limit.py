import backend.app as backend_app
import pytest
from fastapi import HTTPException
from starlette.requests import Request
from time import monotonic


def make_request(ip: str) -> Request:
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/jobs",
            "raw_path": b"/jobs",
            "query_string": b"",
            "headers": [(b"x-forwarded-for", ip.encode())],
            "client": (ip, 12345),
            "server": ("testserver", 80),
        }
    )


def test_jobs_rate_limit_is_per_ip_and_resets_after_one_minute(monkeypatch):
    now = monotonic() + 120
    monkeypatch.setattr(backend_app, "monotonic", lambda: now)
    client_a = make_request("198.51.100.10")
    client_b = make_request("198.51.100.11")

    for _ in range(backend_app.JOB_RATE_LIMIT):
        backend_app.enforce_jobs_rate_limit(client_a)

    backend_app.enforce_jobs_rate_limit(client_b)
    with pytest.raises(HTTPException) as error:
        backend_app.enforce_jobs_rate_limit(client_a)

    assert error.value.status_code == 429
    assert error.value.headers["Retry-After"] == "60"

    now += backend_app.JOB_RATE_WINDOW_SECONDS
    backend_app.enforce_jobs_rate_limit(client_a)
