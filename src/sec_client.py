"""SEC client with rate limiting, retries and a local response cache."""
import hashlib
import json
import os
import time
from pathlib import Path

import requests

from .config import CACHE, SEC_RATE_PER_SEC, get_setting


class SECClient:
    def __init__(self, user_agent=None, cache_dir=CACHE, rate=SEC_RATE_PER_SEC,
                 max_retries=5, session=None):
        ua = user_agent or get_setting("SEC_USER_AGENT", "")
        if "@" not in ua:
            raise ValueError(
                "Set SEC_USER_AGENT to a contact name and email, in .env (see .env.example)\n"
                "or as an environment variable, e.g. SEC_USER_AGENT='Your Name your.email@example.com'.\n"
                "SEC requests must identify the caller."
            )
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": ua, "Accept-Encoding": "gzip, deflate"})
        self.min_interval = 1.0 / rate
        self._last = 0.0
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.max_retries = max_retries
        self.n_network = 0

    def _cache_path(self, url):
        h = hashlib.sha1(url.encode()).hexdigest()
        return self.cache_dir / h[:2] / h

    def get_bytes(self, url, use_cache=True):
        path = self._cache_path(url)
        if use_cache and path.exists():
            return path.read_bytes()
        last_err = None
        for attempt in range(self.max_retries):
            wait = self.min_interval - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            try:
                resp = self.session.get(url, timeout=30)
                self.n_network += 1
            except requests.RequestException as e:  # Retry transient network failures.
                last_err = e
                time.sleep(2 ** attempt)
                continue
            if resp.status_code == 200:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(resp.content)
                return resp.content
            if resp.status_code == 404:
                return None
            if resp.status_code in (403, 429, 500, 502, 503, 504):
                last_err = f"HTTP {resp.status_code}"
                time.sleep(min(60, 2 ** (attempt + 1)))
                continue
            resp.raise_for_status()
        raise RuntimeError(f"Request failed after retries ({last_err}): {url}")

    def get_text(self, url, use_cache=True):
        b = self.get_bytes(url, use_cache)
        return None if b is None else b.decode("utf-8", errors="replace")

    def get_json(self, url, use_cache=True):
        b = self.get_bytes(url, use_cache)
        return None if b is None else json.loads(b)
