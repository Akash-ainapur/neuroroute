import asyncio
import unittest
from unittest.mock import patch

from neuroroute import config, controller
from neuroroute.answers import agreement
from neuroroute.brain import confidence, graph_builder
from neuroroute.contracts import Flags, Query, Route, StepResult
from neuroroute.providers import bedrock

Q = Query("What is harvested from Hevea brasiliensis?")
ROUTE = Route("A", Flags(), "rules", contract="general")


def check(answer, samples, route=ROUTE, errors=()):
    graph = graph_builder.build(Q, route)
    results = [StepResult("1", "llm", answer)] + [
        StepResult(str(i + 2), "sample", s, error="blocked" if i in errors else None) for i, s in enumerate(samples)]
    return confidence.check(Q, route, graph, results, answer)


class SelfConsistencyTests(unittest.TestCase):
    def test_tier_a_graph_runs_samples_in_parallel_with_the_answer(self):
        g = graph_builder.build(Q, ROUTE)
        self.assertEqual(g.answer_step, "1")
        samples = [s for s in g.steps if s.op == "sample"]
        self.assertEqual(len(samples), config.SC_SAMPLES)
        self.assertTrue(all(not s.deps for s in g.steps))                       # nothing waits on anything
        self.assertEqual(sorted(s.args["sample"] for s in samples), [1, 2, 3])  # distinct draws
        self.assertTrue(all(s.args["temperature"] == config.SC_TEMPERATURE for s in samples))

    def test_cache_key_differs_per_sample_but_keeps_old_keys(self):
        k = [bedrock._cache_key("m", "p", "", 0.7, 10, s) for s in (0, 1, 2)]
        self.assertEqual(len(set(k)), 3)
        self.assertEqual(k[0], bedrock._cache_key("m", "p", "", 0.7, 10))

    def test_two_of_three_agreeing_passes(self):
        c = check("...\nAnswer: Latex", ["Answer: latex", "Answer: LATEX.", "Answer: rubber"])
        self.assertTrue(c.checks["self_consistent"])
        self.assertTrue(c.passed)

    def test_one_of_three_fails_and_escalates(self):
        c = check("Answer: Latex", ["Answer: latex", "Answer: rubber", "Answer: sap"])
        self.assertFalse(c.checks["self_consistent"])
        self.assertFalse(c.passed)

    def test_blocked_sample_counts_as_disagreement_not_step_error(self):
        c = check("Answer: 42", ["Answer: 42", "", "Answer: 41"], errors={1})
        self.assertTrue(c.checks["no_step_errors"])
        self.assertFalse(c.checks["self_consistent"])

    def test_numbers_and_latex_compare_by_value(self):
        self.assertEqual(agreement("\\[\\boxed{111707}\\]", ["Answer: 111,707", "Answer: 111707.0"], False), 2)

    def test_choice_letter_in_latex_is_a_valid_option(self):
        q = Query("Pick one.\nA. x\nB. y\nC. z\nH. w")
        route = Route("C", Flags(difficulty="hard"), "rules", contract="choice")
        graph = graph_builder.build(q, route)
        c = confidence.check(q, route, graph, [StepResult("1", "llm", "Answer: \\( \\text{H} \\)")],
                             "Answer: \\( \\text{H} \\)")
        self.assertTrue(c.checks["valid_option"])

    def test_disagreement_escalates_to_sonnet_end_to_end(self):
        calls = []

        async def model(role, prompt, **kw):
            calls.append((role, kw.get("op", "llm")))
            if kw.get("op") == "sample":
                return StepResult(kw["step_id"], "sample", f"Answer: guess{kw['sample']}")
            return StepResult(kw["step_id"], kw.get("op", "llm"), "Answer: Latex")

        with patch("neuroroute.providers.bedrock.call", side_effect=model), \
             patch("neuroroute.providers.bedrock.warm"), \
             patch("neuroroute.brain.policy.adjust", side_effect=lambda r: r):
            trace = asyncio.run(controller.run(Q, save=False))
        self.assertEqual([a.graph.tier for a in trace.attempts], ["A", "C"])
        self.assertIn("self_consistent", trace.attempts[0].confidence.reason)
        self.assertEqual(calls.count(("small", "sample")), 3)
        self.assertIn(("large", "llm"), calls)


if __name__ == "__main__":
    unittest.main()
