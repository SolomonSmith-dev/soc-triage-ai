"""Stage 5 schema validation, JSON parsing, input guardrails and CLI report. Offline, no model weights.

test_stage5.py covers technique grounding and the fail-toward-review path for a few bad replies.
These tests pin the value checks that stop an out-of-range severity or confidence from passing
through, and the pieces that had no direct test: _parse_json, the empty-alert refusal, the
missing-key error and format_report.
"""
import json
from types import SimpleNamespace

import pytest

from triage_engine.triage import SOCTriage, format_report

CTX = "## T1566 Phishing. T1566.001 Spearphishing Attachment."
CORPUS = [{"id": "p", "source": "p.md", "text": CTX}]


class Retriever:
    chunks = CORPUS

    def __init__(self):
        self.queries = []

    def retrieve(self, query, top_k=4, min_score=0.20):
        self.queries.append(query)
        return [({"id": "c", "source": "p.md", "text": CTX}, 0.5)]


class Client:
    def __init__(self, text):
        self.messages = self
        self.text = text
        self.calls = 0

    def create(self, **kw):
        self.calls += 1
        return SimpleNamespace(content=[SimpleNamespace(text=self.text)])


def good(**over):
    base = {"severity": "high", "confidence": "high", "mitre_techniques": ["T1566"], "summary": "s",
            "recommended_actions": ["a"], "escalate": True, "reasoning": "r"}
    base.update(over)
    return base


def engine(text="{}"):
    return SOCTriage(client=Client(text), retriever=Retriever())


# ---- _validate_schema -------------------------------------------------------------------------

def test_a_complete_valid_payload_passes_validation():
    engine()._validate_schema(good())


@pytest.mark.parametrize("severity", ["severe", "HIGH", "", "info", None])
def test_unknown_severity_is_rejected(severity):
    with pytest.raises(ValueError):
        engine()._validate_schema(good(severity=severity))


@pytest.mark.parametrize("confidence", ["certain", "High", "", "none"])
def test_unknown_confidence_is_rejected(confidence):
    with pytest.raises(ValueError, match="Invalid confidence"):
        engine()._validate_schema(good(confidence=confidence))


@pytest.mark.parametrize("severity", ["critical", "high", "medium", "low", "informational"])
def test_every_documented_severity_is_accepted(severity):
    engine()._validate_schema(good(severity=severity))


@pytest.mark.parametrize("confidence", ["high", "medium", "low"])
def test_every_documented_confidence_is_accepted(confidence):
    engine()._validate_schema(good(confidence=confidence))


@pytest.mark.parametrize("field", ["severity", "confidence", "mitre_techniques", "summary",
                                   "recommended_actions", "escalate", "reasoning"])
def test_each_required_field_is_enforced(field):
    payload = good()
    del payload[field]
    with pytest.raises(ValueError, match=f"Missing required field: {field}"):
        engine()._validate_schema(payload)


@pytest.mark.parametrize("field,value", [
    ("escalate", "true"),        # a string is not a bool
    ("escalate", 1),             # neither is an int
    ("mitre_techniques", "T1566"),
    ("recommended_actions", "do a thing"),
    ("summary", ["s"]),
    ("reasoning", None),
])
def test_wrong_field_types_are_rejected(field, value):
    with pytest.raises(ValueError, match=f"Field {field} has wrong type"):
        engine()._validate_schema(good(**{field: value}))


def test_actions_with_a_non_string_item_are_rejected():
    with pytest.raises(ValueError, match="list of strings"):
        engine()._validate_schema(good(recommended_actions=["ok", 3]))


def test_empty_actions_list_is_allowed():
    engine()._validate_schema(good(recommended_actions=[]))


# ---- model replies that fail validation fail toward review -----------------------------------

@pytest.mark.parametrize("bad", [
    good(severity="severe"),
    good(confidence="certain"),
    good(escalate="false"),
])
def test_invalid_model_reply_escalates_for_manual_review(bad):
    result, hits, guardrail = SOCTriage(client=Client(json.dumps(bad)), retriever=Retriever()).triage_with_context("a")
    assert guardrail and hits
    assert result["escalate"] is True
    assert result["severity"] == "medium" and result["confidence"] == "low"
    assert result["mitre_techniques"] == []
    assert "Manual analyst review required" in result["recommended_actions"]
    assert result["retrieval_score"] == 0.5 and result["sources"] == ["p.md"]


def test_a_failure_response_keeps_the_error_class_but_not_the_message():
    class Boom:
        messages = None

        def __init__(self):
            self.messages = self

        def create(self, **kw):
            raise ValueError("secret-token-abc123 leaked in an error")

    result, _, guardrail = SOCTriage(client=Boom(), retriever=Retriever()).triage_with_context("a")
    assert guardrail
    assert "ValueError" in result["summary"]
    assert "secret-token-abc123" not in json.dumps(result)


# ---- _parse_json ------------------------------------------------------------------------------

def test_parse_json_reads_a_bare_object():
    assert engine()._parse_json('{"a": 1}') == {"a": 1}


def test_parse_json_strips_markdown_fences():
    assert engine()._parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert engine()._parse_json('```\n{"a": 1}\n```') == {"a": 1}


def test_parse_json_finds_the_object_after_a_preamble():
    assert engine()._parse_json('Here is the result:\n{"a": {"b": 2}}\nHope that helps.') == {"a": {"b": 2}}


@pytest.mark.parametrize("raw", ["", "   ", "no json here", "[1, 2, 3]"])
def test_parse_json_raises_when_there_is_no_object(raw):
    with pytest.raises(json.JSONDecodeError):
        engine()._parse_json(raw)


def test_a_fenced_reply_is_triaged_end_to_end():
    fenced = "```json\n" + json.dumps(good()) + "\n```"
    result, _, guardrail = SOCTriage(client=Client(fenced), retriever=Retriever()).triage_with_context("a")
    assert not guardrail
    assert result["severity"] == "high" and result["mitre_techniques"] == ["T1566"]


def test_malformed_json_gets_its_own_failure_reason():
    result, _, guardrail = SOCTriage(client=Client("not json"), retriever=Retriever()).triage_with_context("a")
    assert guardrail and "malformed JSON" in result["summary"]
    assert result["escalate"] is True


# ---- input guardrail and construction ---------------------------------------------------------

@pytest.mark.parametrize("alert", ["", "   ", "\n\t "])
def test_blank_alert_is_refused_without_retrieval_or_a_model_call(alert):
    retriever, client = Retriever(), Client("{}")
    result, hits, guardrail = SOCTriage(client=client, retriever=retriever).triage_with_context(alert)
    assert guardrail and hits == []
    assert retriever.queries == [] and client.calls == 0
    assert result["severity"] == "informational" and result["escalate"] is False
    assert result["summary"] == "Empty alert input"
    assert result["retrieval_score"] == 0.0 and result["sources"] == []


def test_none_alert_is_refused_too():
    result, _, guardrail = engine().triage_with_context(None)
    assert guardrail and result["summary"] == "Empty alert input"


def test_missing_api_key_raises_before_any_work(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        SOCTriage(retriever=Retriever())


def test_prompt_carries_the_alert_and_the_retrieved_context():
    seen = {}

    class Spy(Client):
        def create(self, **kw):
            seen.update(kw)
            return super().create(**kw)

    SOCTriage(client=Spy(json.dumps(good())), retriever=Retriever()).triage("ALERT-MARKER-42")
    prompt = seen["messages"][0]["content"]
    assert "ALERT-MARKER-42" in prompt
    assert "[Source: p.md | Similarity: 0.50]" in prompt
    assert seen["messages"][0]["role"] == "user"


# ---- format_report ----------------------------------------------------------------------------

def test_format_report_renders_every_section():
    result = good(severity="critical", confidence="medium", recommended_actions=["isolate host", "reset creds"],
                  sources=["a.md", "b.md"], retrieval_score=0.512, mitre_techniques=["T1566", "T1204"])
    out = format_report(result)
    assert "SOC TRIAGE REPORT" in out
    assert "Severity:        CRITICAL" in out
    assert "Confidence:      MEDIUM" in out
    assert "Escalate:        True" in out
    assert "Retrieval Score: 0.512" in out
    assert "MITRE Techniques: T1566, T1204" in out
    assert "  1. isolate host" in out and "  2. reset creds" in out
    assert "Sources: a.md, b.md" in out


def test_format_report_falls_back_when_optional_fields_are_empty():
    out = format_report(good(mitre_techniques=[], recommended_actions=[]))
    assert "MITRE Techniques: None" in out
    assert "Sources: None" in out
    assert "Retrieval Score: n/a" in out
    assert "  1." not in out
