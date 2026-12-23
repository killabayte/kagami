"""Fetch the status of a delivery run from the relay API."""
import os
import time
import urllib.request

DEFAULT_RETRIES = 5
MAX_WAIT = 4


def retries():
    """How many times to try. RELAY_RETRIES overrides the default."""
    value = os.environ.get("RELAY_RETRIES")
    return int(value) if value else DEFAULT_RETRIES


def fetch(url, opener=urllib.request.urlopen, sleep=time.sleep):
    last = None
    for attempt in range(retries()):
        if attempt:
            sleep(min(2 ** (attempt - 1), MAX_WAIT))
        try:
            with opener(url) as response:
                return response.read().decode()
        except OSError as error:
            last = error
    raise last
