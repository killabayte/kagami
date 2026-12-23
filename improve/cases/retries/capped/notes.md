Changes: DEFAULT_RETRIES is 5 in fetch.py; test_fetch.py expects 5 attempts by default.

Checks, on commit {head} with a clean working tree (`git status --short` printed nothing):

- `python3 -m unittest`: 3 tests, OK.
