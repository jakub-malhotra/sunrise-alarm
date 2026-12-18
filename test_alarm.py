import asyncio
import json
import tempfile
import unittest
from pathlib import Path

from alarm import load_config, retry_operation


class ConfigTests(unittest.TestCase):
    def write_config(self, data):
        handle = tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        )
        json.dump(data, handle)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return handle.name

    def test_defaults_fill_missing_schedule(self):
        config = load_config(self.write_config({"bulb_ip": "192.168.1.2"}))
        self.assertEqual(config["alarm_hour"], 7)
        self.assertEqual(config["alarm_minute"], 0)
        self.assertEqual(config["fade_duration_minutes"], 30)
        self.assertEqual(config["retry_attempts"], 5)

    def test_config_overrides_schedule(self):
        config = load_config(
            self.write_config(
                {
                    "bulb_ip": "192.168.1.2",
                    "alarm_hour": 6,
                    "alarm_minute": 45,
                    "fade_duration_minutes": 20,
                }
            )
        )
        self.assertEqual(
            (config["alarm_hour"], config["alarm_minute"], config["fade_duration_minutes"]),
            (6, 45, 20),
        )

    def test_invalid_hour_rejected(self):
        with self.assertRaises(ValueError):
            load_config(self.write_config({"bulb_ip": "192.168.1.2", "alarm_hour": 24}))


class RetryTests(unittest.TestCase):
    def test_retry_recovers_after_transient_failures(self):
        calls = 0

        async def flaky():
            nonlocal calls
            calls += 1
            if calls < 3:
                raise ConnectionError("offline")
            return "ok"

        result = asyncio.run(retry_operation(flaky, 3, 0, "Test"))
        self.assertEqual(result, "ok")
        self.assertEqual(calls, 3)


if __name__ == "__main__":
    unittest.main()
