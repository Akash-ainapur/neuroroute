import asyncio
import json
import unittest
from unittest.mock import patch

from neuroroute import controller
from neuroroute.contracts import Query, StepResult
from neuroroute.providers import evidence

SOURCE = "[filing #1] Revenue in millions: Q3 2024 11,353; Q3 2025 15,157."
FACTS = {"status": "complete", "operation": "percentage_change", "facts": [
    {"label": "Q3 2024 revenue", "value": "11353", "unit": "USD millions", "source_id": "filing #1",
     "quote": "Revenue in millions: Q3 2024 11,353; Q3 2025 15,157."},
    {"label": "Q3 2025 revenue", "value": "15157", "unit": "USD millions", "source_id": "filing #1",
     "quote": "Revenue in millions: Q3 2024 11,353; Q3 2025 15,157."},
]}


class DocumentMathTests(unittest.TestCase):
    def test_cited_calculation(self):
        result = evidence.calculate(json.dumps(FACTS), SOURCE, "PASS")
        self.assertIsNone(result.error)
        self.assertEqual(json.loads(result.output)["result"], "33.51")

    def test_fabricated_value_is_rejected(self):
        data = json.loads(json.dumps(FACTS))
        data["facts"][1]["value"] = "99999"
        self.assertIsNotNone(evidence.calculate(json.dumps(data), SOURCE, "PASS").error)

    def test_failed_semantic_check_blocks_calculation(self):
        self.assertIsNotNone(evidence.calculate(json.dumps(FACTS), SOURCE, "FAIL").error)

    def test_incompatible_units_are_rejected(self):
        data = json.loads(json.dumps(FACTS))
        data["facts"][1]["unit"] = "USD billions"
        self.assertIsNotNone(evidence.calculate(json.dumps(data), SOURCE, "PASS").error)

    def test_citation_must_exist(self):
        data = json.loads(json.dumps(FACTS))
        data["facts"][1]["source_id"] = "invented #99"
        self.assertIsNotNone(evidence.calculate(json.dumps(data), SOURCE, "PASS").error)

    def test_missing_source_repairs_or_abstains(self):
        async def run_case(recover):
            calls = []

            async def retrieve(query, *, step_id, k):
                calls.append(k)
                return StepResult(step_id, "retrieve", SOURCE if recover and k == 8 else "")

            async def model(role, prompt, **kwargs):
                return StepResult(kwargs["step_id"], kwargs.get("op", "llm"),
                                  "PASS" if kwargs.get("op") == "verify" else json.dumps(FACTS))

            with patch("neuroroute.providers.tools.retrieve", side_effect=retrieve), \
                 patch("neuroroute.providers.bedrock.call", side_effect=model), \
                 patch("neuroroute.providers.bedrock.warm"), \
                 patch("neuroroute.brain.policy.adjust", side_effect=lambda r: r):
                trace = await controller.run(Query("According to the report, calculate the percentage change in revenue."), save=False)
            self.assertEqual(calls, [4, 8])
            if recover:
                self.assertIn("33.51", trace.final_answer)
                self.assertEqual(trace.stop_reason, "confident")
            else:
                self.assertEqual(trace.stop_reason, "insufficient_evidence")
                self.assertNotIn("33.51", trace.final_answer)

        asyncio.run(run_case(True))
        asyncio.run(run_case(False))


if __name__ == "__main__":
    unittest.main()
