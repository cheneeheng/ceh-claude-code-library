from datetime import datetime, timedelta
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-every-session/skills/go-to-bed/scripts/night-timer.py"
)
spec = importlib.util.spec_from_file_location("night_timer", SCRIPT)
night_timer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(night_timer)

NOW = datetime(2026, 12, 27, 23, 30)


def after(minutes):
    return NOW + timedelta(minutes=minutes)


class NightTimerTests(unittest.TestCase):
    def test_wake_time(self):
        # end, resume, first timer, backup: minutes from now
        for end, resume, first, backup in (
            (10, None, 10, 20),
            (180, None, 50, 100),
            (95, None, 50, 100),
            (180, 30, 30, 40),
            (180, 90, 50, 100),
            (180, 50, 50, 60),
            (20, 30, 20, 30),
        ):
            with self.subTest(end=end, resume=resume):
                resume = None if resume is None else after(resume)
                self.assertEqual(
                    night_timer.wake_time(NOW, after(end), resume), after(first)
                )
                self.assertEqual(
                    night_timer.wake_time(NOW, after(end), resume, backup=True),
                    after(backup),
                )

    def test_past_end_returns_at_once(self):
        self.assertLess(night_timer.wake_time(NOW, after(-5)), NOW)
        for backup in ([], ["--backup"]):
            done = subprocess.run(
                [sys.executable, str(SCRIPT), "2026-01-01 08:00", *backup],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("ends 2026-01-01 08:00, 0 minutes left", done.stdout)

    def test_bad_time_is_refused(self):
        done = subprocess.run(
            [sys.executable, str(SCRIPT), "08:00"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(done.returncode, 2)
        self.assertIn("is not YYYY-MM-DD HH:MM", done.stderr)


if __name__ == "__main__":
    unittest.main()
