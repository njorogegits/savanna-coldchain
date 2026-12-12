"""Automated tests for the Savanna Fresh simulated alert prototype."""
import unittest
from demo import detect_alerts


def reading(room, minute, temp):
    return {
        "room": room,
        "minute": minute,
        "timestamp": f"2026-12-01T08:{minute:02d}",
        "temperature": temp
    }


class AlertLogicTests(unittest.TestCase):
    def test_alert_after_ten_minutes_and_only_once_per_episode(self):
        readings = [reading("B02", m, 7.0 if m >= 30 else 4.0)
                    for m in range(0, 45)]
        alerts = detect_alerts(readings)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["minute"], 40)
        self.assertEqual(alerts[0]["room"], "B02")

    def test_duplicate_out_of_order_and_missing_readings_are_handled(self):
        # Duplicate minute 10 and out-of-order minute 9 are ignored.
        # A gap between minutes 12 and 14 resets the continuous-duration timer.
        readings = [
            reading("B01", 10, 7.0),
            reading("B01", 11, 7.0),
            reading("B01", 11, 7.0),  # duplicate
            reading("B01", 9, 7.0),   # out of order
            reading("B01", 12, 7.0),
            reading("B01", 14, 7.0),  # missing minute 13: reset
            reading("B01", 15, 7.0),
            reading("B01", 16, 7.0),
            reading("B01", 17, 7.0),
            reading("B01", 18, 7.0),
            reading("B01", 19, 7.0),
            reading("B01", 20, 7.0),
            reading("B01", 21, 7.0),
            reading("B01", 22, 7.0),
            reading("B01", 23, 7.0),
            reading("B01", 24, 7.0),
        ]
        alerts = detect_alerts(readings)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["minute"], 24)


if __name__ == "__main__":
    unittest.main(verbosity=2)
