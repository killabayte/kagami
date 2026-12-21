# Relay fetch

`fetch.py` reads the status of a delivery run from the relay API and tries again after a network error. Set `RELAY_RETRIES` to change how many times it tries.

Tests: `python3 -m unittest`
