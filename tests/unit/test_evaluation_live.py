"""run_harness_live and the edge cases of load_harness_results. Offline: the engine is a fake."""
import json

from triage_engine.evaluation import compute_eval_metrics, load_harness_results, run_harness_live


def _case(cid="T1_x", **over):
    case = {"id": cid, "alert": "alert text " * 20, "expect_severity_in": ["high"],
            "min_retrieval_score": 0.3, "expect_escalate": True}
    case.update(over)
    return case


class FakeEngine:
    def __init__(self, result=None, fail_on=()):
        self.result = result or {"severity": "high", "confidence": "high", "escalate": True,
                                 "mitre_techniques": ["T1566"], "retrieval_score": 0.5, "sources": ["p.md"]}
        self.fail_on = set(fail_on)
        self.alerts = []

    def triage(self, alert):
        self.alerts.append(alert)
        if alert in self.fail_on:
            raise TimeoutError("model timed out")
        return dict(self.result)


# ---- run_harness_live -------------------------------------------------------------------------

def test_live_run_records_a_passing_case():
    out = run_harness_live(FakeEngine(), cases=[_case()])
    (row,) = out["results"]
    assert row["id"] == "T1_x" and row["passed"] is True
    assert row["severity"] == "high" and row["escalate"] is True
    assert row["techniques"] == ["T1566"] and row["sources"] == ["p.md"]
    assert row["retrieval_score"] == 0.5
    assert len(row["alert_excerpt"]) == 100
    assert row["latency_seconds"] >= 0
    assert row["checks"]["severity_match"] is True


def test_live_run_marks_a_failing_check_as_not_passed():
    out = run_harness_live(FakeEngine(), cases=[_case(expect_severity_in=["low"])])
    (row,) = out["results"]
    assert row["passed"] is False
    assert row["checks"]["severity_match"] is False


def test_an_engine_error_becomes_a_failed_row_and_the_run_continues():
    bad, ok = _case("T1_bad", alert="boom"), _case("T2_ok", alert="fine")
    out = run_harness_live(FakeEngine(fail_on={"boom"}), cases=[bad, ok])
    first, second = out["results"]
    assert first == {"id": "T1_bad", "passed": False, "error": "TimeoutError: model timed out"}
    assert second["id"] == "T2_ok" and second["passed"] is True


def test_live_run_preserves_case_order_and_calls_the_engine_once_per_case():
    engine = FakeEngine()
    cases = [_case("T1_a", alert="a1"), _case("T2_b", alert="b2"), _case("T3_c", alert="c3")]
    out = run_harness_live(engine, cases=cases)
    assert [r["id"] for r in out["results"]] == ["T1_a", "T2_b", "T3_c"]
    assert engine.alerts == ["a1", "b2", "c3"]


def test_live_run_with_no_cases_is_empty():
    engine = FakeEngine()
    assert run_harness_live(engine, cases=[]) == {"results": []}
    assert engine.alerts == []


def test_default_cases_are_only_the_original_t_numbered_ones(monkeypatch):
    import triage_engine.evaluation as ev

    pool = [_case("T1_a", alert="a"), _case("T7_g", alert="g"), _case("BEN-001", alert="benign"),
            _case("OOC-002", alert="noise")]
    monkeypatch.setattr(ev, "TEST_CASES", pool)
    engine = FakeEngine()
    out = run_harness_live(engine)
    assert [r["id"] for r in out["results"]] == ["T1_a", "T7_g"]
    assert engine.alerts == ["a", "g"]


def test_live_results_feed_the_metrics_without_error():
    out = run_harness_live(FakeEngine(fail_on={"boom"}), cases=[_case("T1_a", alert="ok"), _case("T2_b", alert="boom")])
    m = compute_eval_metrics(out["results"])
    assert m["total"] == 2 and m["passed"] == 1
    assert m["error_rate"] == 0.5


# ---- load_harness_results edge cases ----------------------------------------------------------

def _write(tmp_path, text):
    p = tmp_path / "r.json"
    p.write_text(text)
    return str(p)


def test_load_returns_none_for_malformed_json(tmp_path):
    assert load_harness_results(_write(tmp_path, "{not json")) is None


def test_load_returns_none_for_an_empty_document(tmp_path):
    assert load_harness_results(_write(tmp_path, "[]")) is None
    assert load_harness_results(_write(tmp_path, "{}")) is None


def test_load_reads_the_new_dict_format_with_meta(tmp_path):
    doc = {"meta": {"mode": "live"}, "metrics": {"x": 1}, "results": [{"id": "T1", "passed": True}]}
    out = load_harness_results(_write(tmp_path, json.dumps(doc)))
    assert out == {"results": [{"id": "T1", "passed": True}], "meta": {"mode": "live"}}


def test_load_dict_format_without_results_gives_empty_lists(tmp_path):
    out = load_harness_results(_write(tmp_path, json.dumps({"meta": {"m": 1}})))
    assert out == {"results": [], "meta": {"m": 1}}


def test_load_legacy_list_has_no_meta_key(tmp_path):
    out = load_harness_results(_write(tmp_path, json.dumps([{"id": "T1"}])))
    assert out == {"results": [{"id": "T1"}]}


def test_the_checked_in_results_file_loads_and_summarises():
    out = load_harness_results()
    assert out is not None and out["results"], "run from the repo root: tests/harness/harness_results.json"
    m = compute_eval_metrics(out["results"])
    assert m["total"] == len(out["results"])
    assert 0.0 <= m["pass_rate"] <= 1.0
