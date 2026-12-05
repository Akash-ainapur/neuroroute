import asyncio
import copy
import json
import unittest
from unittest.mock import patch

from neuroroute import controller
from neuroroute.brain import planner
from neuroroute.contracts import Flags, Query, Route, StepResult

Q = Query("Compare widget sales in the north and south regions and explain the gap.")
ROUTE = Route("C", Flags(difficulty="hard", needs_retrieval=True), "rules", contract="document")
PLAN = {"nodes": [
    {"id": "1", "op": "retrieve", "query": "widget sales north", "k": 4, "deps": []},
    {"id": "2", "op": "retrieve", "query": "widget sales south", "k": 4, "deps": []},
    {"id": "3", "op": "llm", "role": "large", "prompt": "North:\n$1\nSouth:\n$2\n$Q", "deps": ["1", "2"]},
    {"id": "4", "op": "verify", "role": "small", "prompt": "Sources $1 $2 answer $3 PASS or FAIL", "deps": ["1", "2", "3"]},
], "answer": "3"}


def check(plan, route=ROUTE, budget=0.05):
    return planner.validate(plan, Q, route, budget)


def mutated(fn):
    plan = copy.deepcopy(PLAN)
    fn(plan)
    return plan


class ValidatorTests(unittest.TestCase):
    def test_valid_plan_compiles_with_parallel_retrievals(self):
        g = check(PLAN)
        self.assertEqual(g.source, "planner")
        self.assertEqual([s.deps for s in g.steps], [[], [], ["1", "2"], ["1", "2", "3"]])
        self.assertIn(Q.text, g.steps[2].args["prompt"])         # $Q substituted

    def test_too_many_nodes(self):
        nodes = [{"id": str(i), "op": "llm", "role": "small", "prompt": "x", "deps": [str(i - 1)] if i > 1 else []}
                 for i in range(1, 8)]
        with self.assertRaises(planner.PlanError):
            check({"nodes": nodes, "answer": "7"})

    def test_unknown_operation(self):
        with self.assertRaises(planner.PlanError):
            check(mutated(lambda p: p["nodes"][0].update(op="shell")))

    def test_forward_or_self_dependency_is_rejected(self):
        with self.assertRaises(planner.PlanError):
            check(mutated(lambda p: p["nodes"][0].update(deps=["3"])))
        with self.assertRaises(planner.PlanError):
            check(mutated(lambda p: p["nodes"][2].update(deps=["1", "2", "3"])))

    def test_placeholder_must_be_a_declared_dependency(self):
        with self.assertRaises(planner.PlanError):
            check(mutated(lambda p: p["nodes"][2].update(deps=["1"])))

    def test_unused_node_is_rejected(self):
        with self.assertRaises(planner.PlanError):
            check(mutated(lambda p: p.update(nodes=p["nodes"][:3] + [
                {"id": "4", "op": "llm", "role": "small", "prompt": "unused", "deps": []}])))

    def test_answer_must_be_llm_or_calculator(self):
        with self.assertRaises(planner.PlanError):
            check(mutated(lambda p: p.update(answer="1")))

    def test_two_large_models_are_rejected(self):
        def two(p):
            p["nodes"].append({"id": "5", "op": "llm", "role": "large", "prompt": "$3", "deps": ["3"]})
            p["nodes"][3]["deps"] = ["1", "2", "3"]
            p["answer"] = "5"
        with self.assertRaises(planner.PlanError):
            check(mutated(two))

    def test_sources_required_when_question_needs_them(self):
        no_retrieve = {"nodes": [{"id": "1", "op": "llm", "role": "large", "prompt": "$Q", "deps": []}], "answer": "1"}
        with self.assertRaises(planner.PlanError):
            check(no_retrieve)
        self.assertEqual(check(no_retrieve, Route("C", Flags(difficulty="hard"), "rules", contract="multistep")).tier, "C")

    def test_high_risk_requires_verifier(self):
        risky = Route("C", Flags(difficulty="hard", needs_retrieval=True, risk="high"), "rules", contract="document")
        no_verify = mutated(lambda p: p.update(nodes=p["nodes"][:3]))
        with self.assertRaises(planner.PlanError):
            check(no_verify, risky)
        self.assertEqual(check(PLAN, risky).answer_step, "3")

    def test_budget_preflight(self):
        with self.assertRaises(planner.PlanError):
            check(PLAN, budget=0.005)

    def test_calculator_expression_is_arithmetic_only(self):
        calc = {"nodes": [{"id": "1", "op": "llm", "role": "small", "prompt": "expr for $Q", "deps": []},
                          {"id": "2", "op": "calculator", "expression": "$1", "deps": ["1"]}], "answer": "2"}
        general = Route("C", Flags(difficulty="hard"), "rules", contract="multistep")
        self.assertEqual(check(calc, general).steps[1].op, "calculator")
        calc["nodes"][1]["expression"] = "__import__('os')"
        with self.assertRaises(planner.PlanError):
            check(calc, general)


class ControllerTests(unittest.TestCase):
    def run_query(self, plan_text, text="Analyze the trade-offs between two storage designs and recommend one."):
        seen = []

        async def model(role, prompt, **kw):
            seen.append((kw.get("op", "llm"), kw["step_id"]))
            if kw.get("op") == "plan":
                return StepResult("plan", "plan", plan_text, cost_usd=0.0002)
            return StepResult(kw["step_id"], kw.get("op", "llm"), "PASS" if kw.get("op") == "verify" else "answer text")

        with patch("neuroroute.providers.bedrock.call", side_effect=model), \
             patch("neuroroute.providers.bedrock.warm"), \
             patch("neuroroute.brain.policy.adjust", side_effect=lambda r: r):
            trace = asyncio.run(controller.run(Query(text), save=False))
        return trace, seen

    def test_planned_graph_is_executed_and_planning_is_costed(self):
        plan = {"nodes": [{"id": "1", "op": "llm", "role": "small", "prompt": "List considerations: $Q", "deps": []},
                          {"id": "2", "op": "llm", "role": "large", "prompt": "$1\n$Q", "deps": ["1"]}], "answer": "2"}
        trace, seen = self.run_query(json.dumps(plan))
        at = trace.attempts[0]
        self.assertEqual(at.graph.source, "planner")
        self.assertEqual(at.results[0].op, "plan")
        self.assertEqual(trace.stop_reason, "confident")
        self.assertAlmostEqual(trace.planning_cost_usd, 0.0002)
        self.assertEqual([s for s in seen if s[0] == "llm"], [("llm", "1"), ("llm", "2")])

    def test_invalid_plan_falls_back_to_template_safely(self):
        trace, _ = self.run_query('{"nodes":[{"id":"1","op":"shell","deps":[]}],"answer":"1"}')
        at = trace.attempts[0]
        self.assertEqual(at.graph.source, "planner_fallback")
        self.assertIn("rejected", at.results[0].output)
        self.assertIn("template used", at.results[0].output)
        self.assertEqual(trace.stop_reason, "confident")

    def test_rejected_plan_is_repaired_once_with_the_reason(self):
        good = {"nodes": [{"id": "1", "op": "llm", "role": "large", "prompt": "$Q", "deps": []}], "answer": "1"}
        prompts = []

        async def model(role, prompt, **kw):
            if kw.get("op") == "plan":
                prompts.append(prompt)
                bad = len(prompts) == 1
                text = '{"nodes":[{"id":"1","op":"shell","deps":[]}],"answer":"1"}' if bad else json.dumps(good)
                return StepResult("plan", "plan", text, cost_usd=0.0001)
            return StepResult(kw["step_id"], kw.get("op", "llm"), "answer text")

        with patch("neuroroute.providers.bedrock.call", side_effect=model), \
             patch("neuroroute.providers.bedrock.warm"), \
             patch("neuroroute.brain.policy.adjust", side_effect=lambda r: r):
            trace = asyncio.run(controller.run(Query("Analyze the trade-offs between two storage designs."), save=False))
        self.assertEqual(len(prompts), 2)
        self.assertIn("operation 'shell' is not allowed", prompts[1])        # the reason is fed back
        self.assertEqual(trace.attempts[0].graph.source, "planner")
        self.assertAlmostEqual(trace.planning_cost_usd, 0.0002)             # both planning calls are costed

    def test_garbage_plan_falls_back(self):
        trace, _ = self.run_query("sure, here is a plan!")
        self.assertEqual(trace.attempts[0].graph.source, "planner_fallback")


if __name__ == "__main__":
    unittest.main()
