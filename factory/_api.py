"""OpenRouter API client with injectable transport for testing.

All factory scripts route model calls through _call() here.
The transport is injectable: pass a callable(request_dict) -> response_dict
to override the real HTTP transport. Tests use fake transports; production
reads OPENROUTER_API_KEY and does retries with exponential backoff.

Per-call transcript: model, temperature, prompt_tokens, completion_tokens,
total_tokens, timestamp, call_site — appended to a transcript file if
provided.
"""

import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_RETRIES = 3
BACKOFF_BASE = 2.0  # seconds; attempt n waits BACKOFF_BASE ** n
REQUEST_TIMEOUT = 300  # seconds; urlopen has no default timeout otherwise,
# which turns a stalled connection into an indefinite hang instead of a
# retry (observed empirically: reasoning-heavy models on OpenRouter can
# occasionally stall a connection well past any sane per-call latency).


class APIError(Exception):
    """Raised when the API fails after all retries."""

    def __init__(self, message: str, model: str, call_site: str):
        super().__init__(message)
        self.model = model
        self.call_site = call_site


def _real_transport(request_dict: dict) -> dict:
    """Send request_dict to OpenRouter; return parsed response dict."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    body = json.dumps(request_dict).encode()
    req = urllib.request.Request(
        OPENROUTER_API_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/abstractionlair/review-diversity",
            "X-Title": "review-diversity-factory",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
        return json.loads(resp.read().decode())


def _call(
    *,
    model: str,
    messages: list[dict],
    temperature: float,
    call_site: str,
    transport: Callable[[dict], dict] | None = None,
    transcript_path: Path | None = None,
) -> str:
    """Call a model; return the assistant message text.

    Parameters
    ----------
    model : str
        Fully versioned OpenRouter model ID.
    messages : list[dict]
        List of {role, content} dicts.
    temperature : float
        Sampling temperature.
    call_site : str
        Human-readable label for this call (logged to transcript).
    transport : callable | None
        Injectable transport. If None, uses _real_transport (which requires
        OPENROUTER_API_KEY). Tests pass a fake.
    transcript_path : Path | None
        If provided, append one JSON line per call recording metadata.
    """
    if transport is None:
        transport = _real_transport

    request_dict = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }

    last_exc = None
    for attempt in range(MAX_RETRIES):
        try:
            ts = datetime.datetime.now(datetime.timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )
            response = transport(request_dict)
            content = response["choices"][0]["message"]["content"]
            usage = response.get("usage", {})
            record = {
                "model": model,
                "temperature": temperature,
                "call_site": call_site,
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
                "timestamp": ts,
                "attempt": attempt,
            }
            if transcript_path is not None:
                transcript_path.parent.mkdir(parents=True, exist_ok=True)
                with open(transcript_path, "a") as f:
                    f.write(json.dumps(record) + "\n")
            return content
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError,
                json.JSONDecodeError, TimeoutError, OSError) as exc:
            # TimeoutError/OSError: urlopen(..., timeout=REQUEST_TIMEOUT) can
            # raise a bare socket timeout (not wrapped in URLError) if the
            # connection stalls mid-read rather than at connect time.
            last_exc = exc
            if attempt < MAX_RETRIES - 1:
                wait = BACKOFF_BASE ** (attempt + 1)
                time.sleep(wait)

    raise APIError(
        f"API failure after {MAX_RETRIES} retries at {call_site}: {last_exc}",
        model=model,
        call_site=call_site,
    )
