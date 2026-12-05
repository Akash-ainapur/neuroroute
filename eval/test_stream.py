"""The progress events the chat UI animates: shape and ordering. Mock mode, nothing is saved."""
import asyncio
import json
import unittest

from neuroroute import controller
from neuroroute.contracts import Query


def run(text: str) -> list[dict]:
    events: list[dict] = []
    asyncio.run(controller.run(Query(text), save=False, on_event=events.append))
    return events


class StreamEvents(unittest.TestCase):
    def test_arithmetic_route_is_one_node(self):
        ev = run("What is 17 * 23 + 4?")
        self.assertEqual(ev[0]["type"], "route")
        self.assertEqual(ev[0]["nodes"], ["calculate"])
        self.assertEqual(ev[-1]["type"], "done")
        self.assertEqual(ev[-1]["answer"], "395")

    def test_every_step_starts_before_it_finishes_and_events_serialise(self):
        ev = run("According to Alphabet's Q3 2025 report, calculate the percentage change in Google Cloud revenues "
                 "from Q3 2024 to Q3 2025.")
        started: set[str] = set()
        for e in ev:
            json.dumps(e)
            if e["type"] == "step" and e["status"] == "start":
                started.add(e["id"])
            if e["type"] == "step" and e["status"] in ("done", "fail"):
                self.assertIn(e["id"], started)
            if e["type"] in ("plan", "escalate"):
                started.clear()
        self.assertEqual([e["type"] for e in ev].count("done"), 1)
        self.assertEqual(ev[-1]["type"], "done")

    def test_cost_never_decreases(self):
        ev = run("What does responsibility mean?")
        costs = [e["cost"] for e in ev if e["type"] == "step"]
        self.assertEqual(costs, sorted(costs))


if __name__ == "__main__":
    unittest.main()
