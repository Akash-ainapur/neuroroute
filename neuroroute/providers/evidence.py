"""Calculate changes only from cited, checked numeric facts."""
import json
import re
from decimal import Decimal, InvalidOperation

from neuroroute.contracts import StepResult


def parse_object(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    obj = json.loads(text)
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object")
    return obj


def calculate(extraction, sources, verdict, step_id=""):
    try:
        if verdict.strip() != "PASS":
            raise ValueError("Source interpretation was not verified")
        data = parse_object(extraction)
        if data.get("status") != "complete":
            raise ValueError("Required figures are missing")
        facts = data["facts"]
        if len(facts) != 2:
            raise ValueError("Exactly two figures are required")
        passages = dict(re.findall(r"\[([^\]]+ #[0-9]+)\]\s*(.*?)(?=\n\n\[|\Z)", sources, re.S))
        numbers = []
        for fact in facts:
            source = passages.get(fact["source_id"], "")
            quote = " ".join(fact["quote"].split())
            if not quote or quote not in " ".join(source.split()):
                raise ValueError("Citation or supporting quote is missing")
            value = str(fact["value"]).replace(",", "")
            tokens = re.findall(r"-?\d[\d,]*(?:\.\d+)?", quote)
            if Decimal(value) not in [Decimal(t.replace(",", "")) for t in tokens]:
                raise ValueError("The cited quote does not contain the extracted number")
            number = Decimal(value)
            if not number.is_finite():
                raise ValueError("Nonfinite number")
            numbers.append(number)
        if not facts[0].get("unit") or facts[0]["unit"] != facts[1].get("unit"):
            raise ValueError("Figures must have the same explicit unit")
        old, new = numbers
        op = data["operation"]
        if op == "percentage_change":
            if old == 0:
                raise ValueError("Percentage change from zero is undefined")
            result, unit = (new - old) / old * 100, "%"
        elif op == "difference":
            result, unit = new - old, facts[0]["unit"]
        else:
            raise ValueError("Unsupported calculation")
        payload = {"operation": op, "facts": facts, "result": str(result.quantize(Decimal('0.01'))),
                   "unit": unit, "formula": "(new - old) / old * 100" if op == "percentage_change" else "new - old"}
        return StepResult(step_id, "evidence_calc", json.dumps(payload))
    except (ValueError, KeyError, TypeError, InvalidOperation) as exc:
        return StepResult(step_id, "evidence_calc", "", error=f"insufficient_evidence: {exc}")


def render(payload, step_id=""):
    try:
        data = parse_object(payload)
        a, b = data["facts"]
        text = (f"{a['label']}: {a['value']} {a['unit']} [{a['source_id']}]\n"
                f"{b['label']}: {b['value']} {b['unit']} [{b['source_id']}]\n"
                f"Calculation: {data['formula']}\n"
                f"Answer: {data['result']} {data['unit']}")
        return StepResult(step_id, "render", text)
    except (ValueError, KeyError, TypeError):
        return StepResult(step_id, "render", "Insufficient evidence to calculate the requested change.",
                          error="No validated calculation")
