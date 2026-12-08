"""Polite, cached HTTP access shared by every harvester.

Every remote call in the pipeline goes through :func:`get`. Responses are
stored on disk keyed by URL, so a re-run reads the snapshot instead of hitting
the service again; delete ``.cache/http`` (or pass ``refresh=True``) to
re-harvest. Requests to one host are spaced out, and transient failures
(timeouts, 429, 5xx) are retried with backoff.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from urllib.parse import urlencode, urlparse

import requests

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = Path(os.environ.get("STRAINMECH_CACHE", ROOT / ".cache" / "http"))
USER_AGENT = "strainmech/0.1 (literature harvest for mouse strain catalog curation)"

# Minimum seconds between two requests to the same host.
MIN_INTERVAL = {
    "eutils.ncbi.nlm.nih.gov": 0.4,  # NCBI allows 3 requests/second without a key
    "www.ebi.ac.uk": 0.7,
    "www.informatics.jax.org": 1.0,
    "www.mmrrc.org": 1.0,
}
_last_call: dict[str, float] = {}
_session = requests.Session()
_session.headers["User-Agent"] = USER_AGENT


class FetchError(RuntimeError):
    """A request that still failed after every retry."""


def _cache_path(url: str) -> Path:
    digest = hashlib.sha256(url.encode()).hexdigest()
    host = urlparse(url).netloc.replace(":", "_")
    return CACHE_DIR / host / digest[:2] / f"{digest}.body"


def build_url(base: str, params: dict | None = None) -> str:
    if not params:
        return base
    return f"{base}?{urlencode(params)}"


def get(
    base: str,
    params: dict | None = None,
    *,
    refresh: bool = False,
    retries: int = 6,
    timeout: int = 120,
    binary: bool = False,
    ok_statuses: tuple[int, ...] = (200,),
    cache: bool = True,
) -> str | bytes | None:
    """Fetch ``base?params``; return the body, or ``None`` for a 404.

    A 404 is cached like any other answer, so a missing page is asked for
    only once. ``cache=False`` skips the response cache, for calls whose
    results are kept per record in :mod:`strainmech.store` instead.
    """
    url = build_url(base, params)
    path = _cache_path(url)
    if cache and path.exists() and not refresh:
        body = path.read_bytes()
        if body == b"__HTTP_404__":
            return None
        return body if binary else body.decode("utf-8", errors="replace")

    host = urlparse(url).netloc
    last_error: Exception | str = "no attempt made"
    for attempt in range(retries):
        wait = MIN_INTERVAL.get(host, 0.5) - (time.monotonic() - _last_call.get(host, 0.0))
        if wait > 0:
            time.sleep(wait)
        try:
            _last_call[host] = time.monotonic()
            response = _session.get(url, timeout=timeout)
        except requests.RequestException as exc:
            last_error = exc
            time.sleep(min(60, 3 * (attempt + 1)))
            continue
        if response.status_code in ok_statuses:
            if cache:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(response.content)
            return response.content if binary else response.content.decode("utf-8", errors="replace")
        if response.status_code == 404:
            if cache:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"__HTTP_404__")
            return None
        last_error = f"HTTP {response.status_code}"
        if response.status_code in (429, 500, 502, 503, 504):
            time.sleep(min(90, 4 * (attempt + 1)))
            continue
        break
    raise FetchError(f"{url} failed: {last_error}")


def get_json(base: str, params: dict | None = None, **kwargs) -> dict:
    body = get(base, params, **kwargs)
    if body is None:
        raise FetchError(f"{build_url(base, params)} returned 404")
    return json.loads(body)
