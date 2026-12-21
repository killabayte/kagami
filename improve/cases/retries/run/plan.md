## Stage 1: Raise the default attempts

- In `fetch.py`, set `DEFAULT_RETRIES` to 5. Leave `retries()` and the wait between attempts as they are.
- In `test_fetch.py`, expect 5 by default and the waits 1, 2, 4, 8.

Checks: `python3 -m unittest` passes.
