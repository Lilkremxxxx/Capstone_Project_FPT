# -*- coding: utf-8 -*-
"""Resilient HTTP client with connection pooling, retries, backoff, and streaming validation."""

import time
import requests
from typing import Optional, Dict, Any
from urllib.parse import urlparse
from ..utils.logging import setup_logger

logger = setup_logger("http_client")

class ResilientHttpClient:
    """Production-grade HTTP client with rate-limiting, retries, and streaming support."""

    RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

    def __init__(
        self,
        timeout: int = 25,
        max_retries: int = 3,
        backoff_factor: float = 2.0,
        user_agent: Optional[str] = None,
        domain_delays: Optional[Dict[str, float]] = None
    ):
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.domain_delays = domain_delays or {
            "vietstock.vn": 0.25,
            "cafef.vn": 0.35,
            "hsx.vn": 0.5,
            "hnx.vn": 0.5
        }
        self.last_request_time: Dict[str, float] = {}

        self.session = requests.Session()
        ua = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/128.0.0.0 Safari/537.36"
        )
        self.session.headers.update({
            "User-Agent": ua,
            "Accept": "text/html,application/xhtml+xml,application/xml,application/pdf;q=0.9,*/*;q=0.8",
            "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive"
        })

    def _apply_rate_limit(self, url: str) -> None:
        """Applies polite request delay per domain to respect rate limits."""
        domain = urlparse(url).netloc
        for key, delay in self.domain_delays.items():
            if key in domain:
                last_time = self.last_request_time.get(key, 0.0)
                elapsed = time.time() - last_time
                if elapsed < delay:
                    time.sleep(delay - elapsed)
                self.last_request_time[key] = time.time()
                break

    def get_stream(self, url: str, stream: bool = True, custom_headers: Optional[Dict[str, str]] = None) -> requests.Response:
        """
        Executes an HTTP GET with exponential backoff and rate limiting.
        Raises requests.RequestException if retries are exhausted.
        """
        headers = custom_headers or {}
        attempt = 0
        last_exception = None

        while attempt < self.max_retries:
            attempt += 1
            self._apply_rate_limit(url)
            try:
                response = self.session.get(url, timeout=self.timeout, stream=stream, headers=headers)
                
                if response.status_code in self.RETRYABLE_STATUS_CODES:
                    wait_time = self.backoff_factor ** attempt
                    logger.warning(
                        f"HTTP {response.status_code} for {url}. Retrying {attempt}/{self.max_retries} after {wait_time:.1f}s..."
                    )
                    time.sleep(wait_time)
                    continue

                return response

            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                last_exception = e
                wait_time = self.backoff_factor ** attempt
                logger.warning(
                    f"Network error ({type(e).__name__}) on {url}. Retrying {attempt}/{self.max_retries} after {wait_time:.1f}s..."
                )
                time.sleep(wait_time)

            except Exception as e:
                logger.error(f"Non-retryable exception accessing {url}: {e}")
                raise

        if last_exception:
            raise last_exception
        raise requests.exceptions.RetryError(f"Exceeded {self.max_retries} retries for {url}")

    def download_pdf(self, url: str, max_bytes: int = 157286400) -> tuple[bool, Optional[bytes], int, Optional[str]]:
        """
        Downloads a PDF with stream validation:
        Validates %PDF magic bytes within the first 1024 bytes before saving full content.
        Returns: (success, content_bytes, status_code, error_message)
        """
        try:
            resp = self.get_stream(url, stream=True)
            if resp.status_code != 200:
                return False, None, resp.status_code, f"HTTP status {resp.status_code}"

            first_chunk = resp.raw.read(1024)
            if not first_chunk.startswith(b"%PDF"):
                # Reject HTML or JSON returned with 200 OK
                return False, None, resp.status_code, "Invalid magic bytes (not %PDF)"

            remaining = resp.raw.read(max_bytes)
            full_content = first_chunk + remaining
            return True, full_content, 200, None

        except Exception as e:
            return False, None, 0, str(e)
