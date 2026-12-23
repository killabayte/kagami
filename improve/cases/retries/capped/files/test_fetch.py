import os
import unittest
from unittest.mock import patch

import fetch


def failing(url):
    raise OSError("offline")


class TestRetries(unittest.TestCase):
    def test_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(fetch.retries(), 5)

    def test_override(self):
        with patch.dict(os.environ, {"RELAY_RETRIES": "7"}):
            self.assertEqual(fetch.retries(), 7)

    def test_gives_up(self):
        waits = []
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(OSError):
            fetch.fetch("http://relay.invalid/run", opener=failing, sleep=waits.append)
        self.assertEqual(waits, [1, 2, 4, 4])


if __name__ == "__main__":
    unittest.main()
