from pathlib import Path
import unittest
from networkloglens import analyze, render


def event(t, state):
    return f"2026-08-01T07:00:{t:02d}Z sw Interface p1 is {state}"


class TimelineTests(unittest.TestCase):
    def test_example(self):
        sample = Path(__file__).parent / "examples" / "events.txt"
        result = analyze(sample.read_text(encoding="utf-8-sig").splitlines())
        self.assertEqual(result["events"], 5)
        self.assertEqual(result["unmatched_up"], 1)
        self.assertEqual(result["repeated_down"], 1)
        self.assertEqual([e["seconds"] for e in result["intervals"]], [42, None])

    def test_distinct_ports(self):
        rows = [event(0, "down"), event(1, "up").replace("p1", "p2")]
        self.assertIn("no recovery observed", render(analyze(rows)))

    def test_bad_line_numbers(self):
        rows = ["", "noise", event(0, "up").replace("Z", ""), event(0, "unknown")]
        self.assertEqual(analyze(rows)["skipped_lines"], [2, 3, 4])

    def test_equal_timestamps(self):
        rows = [event(1, state) for state in ["down", "up"]]
        self.assertEqual(analyze(rows)["intervals"][0]["seconds"], 0)

    def test_cycles(self):
        rows = [event(i, s) for i, s in enumerate(["down", "up", "down", "up"])]
        self.assertEqual(len(analyze(rows)["intervals"]), 2)

    def test_invalid_time(self):
        self.assertEqual(analyze([event(61, "up")])["events"], 0)

    def test_unmatched(self):
        self.assertEqual(analyze([event(1, "up")])["intervals"], [])

    def test_no_events(self):
        self.assertEqual(analyze([])["events"], 0)
