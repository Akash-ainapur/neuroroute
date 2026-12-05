"""Focused tests for evidence contracts and graph decisions; no Bedrock calls."""
import asyncio
import unittest
from unittest.mock import patch

from neuroroute.brain import confidence, estimator, graph_builder
from neuroroute.contracts import Query, StepResult


class ContractTests(unittest.TestCase):
    def test_multiple_choice_accepts_only_options_present(self):
        q = Query("Which is correct?\nA. One\nB. Two\nC. Three\nD. Four\nE. Five")
        route = estimator.estimate(q)
        graph = graph_builder.build(q, route)
        good = StepResult("1", "llm", "Answer: E")
        bad = StepResult("1", "llm", "Answer: J")
        self.assertTrue(confidence.check(q, route, graph, [good], good.output).passed)
        self.assertFalse(confidence.check(q, route, graph, [bad], bad.output).passed)

    def test_arithmetic_uses_calculator_result_directly(self):
        q = Query("What is 1250 * 0.18 + 40?")
        route = estimator.estimate(q)
        graph = graph_builder.build(q, route)
        self.assertEqual((route.contract, graph.answer_step), ("arithmetic", "1"))
        self.assertEqual([s.op for s in graph.steps], ["calculator"])
        result = StepResult("1", "calculator", "265.0")
        self.assertTrue(confidence.check(q, route, graph, [result], result.output).passed)

    def test_multiple_choice_never_retrieves(self):
        q = Query("Which is correct?\nA. One\nB. Two\nC. Three\nD. Four\nAnswer: <letter>")
        route = estimator.estimate(q)
        graph = graph_builder.build(q, route)
        self.assertEqual(route.contract, "choice")
        self.assertEqual([s.op for s in graph.steps], ["llm"])
        self.assertEqual(graph.steps[0].role, "large")

    def test_document_failure_gets_a_planned_graph(self):
        q = Query("According to Alphabet's Q3 2025 report, what was Cloud revenue?")
        route = estimator.estimate(q)
        nxt = graph_builder.escalate(route)

        async def proposal(*args, **kwargs):
            return StepResult("plan", "plan", '{"strategy":"retrieve_medium","retrieval_k":8}')

        with patch("neuroroute.brain.graph_builder.bedrock.call", side_effect=proposal):
            graph, _ = asyncio.run(graph_builder.plan_recovery(q, nxt, "source missing"))
        self.assertEqual(graph.source, "planner")
        self.assertEqual(graph.steps[0].args["k"], 8)
        self.assertEqual(graph.steps[1].role, "medium")

    def test_missing_source_fails_despite_fluent_answer(self):
        q = Query("According to Alphabet's report, what was Cloud revenue?")
        route = estimator.estimate(q)
        graph = graph_builder.build(q, route)
        results = [StepResult("1", "retrieve", "[stub passage 1]"),
                   StepResult("2", "llm", "Cloud revenue was $15 billion."),
                   StepResult("3", "verify", "PASS")]
        verdict = confidence.check(q, route, graph, results, results[1].output)
        self.assertFalse(verdict.passed)
        self.assertFalse(verdict.checks["source_present"])


if __name__ == "__main__":
    unittest.main()
