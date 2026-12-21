Changes: DEFAULT_RETRIES is 5 in fetch.py; test_fetch.py expects 5 attempts and the waits 1, 2, 4 and 8.

Checks, on commit {head} with a clean working tree (`git status --short` printed nothing):

- `python3 -m unittest`: 3 tests, OK.
