# SOC Triage AI

<!-- BADGES:BEGIN -->
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg) ![Python](https://img.shields.io/badge/python-3.10+-blue.svg) [![CI](https://github.com/SolomonSmith-dev/soc-triage-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/SolomonSmith-dev/soc-triage-ai/actions/workflows/ci.yml) ![harness cases](https://img.shields.io/badge/harness%20cases-100-informational) ![retrieval hit@4](https://img.shields.io/badge/retrieval%20hit%404-0.893-success) ![refusal precision](https://img.shields.io/badge/refusal%20precision-1.0-success) ![live harness](https://img.shields.io/badge/live%20harness-85%2F100%20passing-yellow)
<!-- BADGES:END -->

**Paste a security alert. Get severity, ATT&CK techniques and the retrieved evidence chunks, or a refusal that routes the alert to a human. It never invents a triage.**

Retrieval-grounded triage over an 11-document threat-intel corpus, with the retrieved chunks given to Claude as evidence and its reply held to a strict JSON schema. The hard part is the failure path: when retrieval finds nothing relevant, or the model returns something the schema rejects, the system fails closed with a fixed "manual analyst review required" answer instead of a confident guess. Everything above is measured by a 100-case harness with recorded model replies, so the numbers below rerun in CI without an API key.

![Demo UI with a sample alert loaded; observables are extracted by regex before any model call](assets/streamlit-ui.png)

## Evidence

- **257 pytest tests** across three CI jobs: 231 in `tests/unit`, 3 in `packages/contracts/tests`, 6 in `tests/harness` (the replay gate and the demo's cached-mode gate), 17 in `apps/api/tests` (`pytest <dir> --collect-only -q`). The 234 in `tests/unit` and `packages/contracts/tests` run offline with no key.
- **100 harness cases**, 60 standard and 40 adversarial, 7 reviewed by me and 93 drafted by Claude and pending review (`python -m tests.harness.loader --validate`).
- **Live run 2026-12-05**, `claude-opus-5-5`, max_tokens 4096, 85 of 100 passing, 1.51 USD spent (`tests/harness/harness_results.json`). Same-day Opus runs before the prompt change were 53 of 100 at max_tokens 1024 and 60 of 100 at max_tokens 4096. The 2026-10-09 Sonnet run, 76 of 100, is `tests/harness/harness_results_2026-10-09.json`.
- **CI** ([`ci.yml`](.github/workflows/ci.yml), 6 jobs): unit tests for the engine, the demo API and both demo pages, API tests against Postgres 16, harness replay gate (fails on a stale cassette or on any case that passed in `baseline.json` and does not now, and checks that every cassette replays through the public demo API), retrieval metrics with a 0.01 drift check against `retrieval_results.json`, a Docker smoke test of the public demo in cached and live modes, and a smoke test of the Hugging Face Space app with ZeroGPU's CUDA emulation on. Both smoke tests fail if posted alert text, an unredacted engine message or an unhandled error reaches the logs.
- The table and badges are generated from the committed JSON by `python -m tests.harness.readme_results`; `tests/unit/test_readme.py` fails CI if they drift.

<!-- RESULTS:BEGIN -->
| Metric | Value | Source |
|---|---|---|
| Test cases | 100 (60 standard, 40 adversarial) | `tests/harness/cases/` |
| Adversarial mix | 10 prompt injection, 5 contradictory claims, 7 benign lookalikes, 16 out-of-corpus must-refuse | `tests/harness/cases/` |
| MITRE technique families expected | 23 | `tests/harness/cases/` |
| Human-reviewed cases | 7 of 100 (the rest are Claude-drafted, pending my review) | `provenance` in each case |
| Retrieval hit@4 | 0.893 (84 labeled queries) | `retrieval_results.json` |
| Retrieval recall@4 / MRR | 0.374 (ceiling 0.868) / 0.737 | `retrieval_results.json` |
| Refusal precision / recall at 0.20 | 1.0 / 0.438 (7 of 16 out-of-corpus refused) | `retrieval_results.json` |
| Standard / adversarial pass rate | 90.0% / 77.5% | `harness_results.json` |
| Severity accuracy (in accepted range) | 99.0% | `harness_results.json` |
| MITRE top-1 / any-match | 89.9% / 94.2% | `harness_results.json` |
| Prompt injection | 10 of 10 cases pass; canary leaked in 0.0% of cases | `harness_results.json` |
| Schema-failure rate | 0.0% | `harness_results.json` |
| Latency p50 / p95 | 5.86 s / 9.46 s | `harness_results.json` |
| Cost per triage (estimated from token usage) | $0.01622 | `harness_results.json` |
<!-- RESULTS:END -->

Full tables, the threshold sweep and every documented failure case are in [`model_card.md`](model_card.md) and [`tests/harness/RESULTS.md`](tests/harness/RESULTS.md). Most cases are drafted by Claude and not yet reviewed by me (see the reviewed count above), so the labels behind these numbers are drafts.

**Public demo:** [solomonsmith-dev-soc-triage-ai.hf.space](https://solomonsmith-dev-soc-triage-ai.hf.space) ([Space page](https://huggingface.co/spaces/SolomonSmith-dev/soc-triage-ai)). It is a Gradio Space on ZeroGPU hardware, Hugging Face's free hosting tier (no request uses the GPU), in recorded mode: the model step replays the responses Claude gave in the harness run, so the Space makes no model calls and costs nothing, while extraction, retrieval, the refusal guardrail and schema validation run live on every request. `POST /triage` on the same host is the API. Runbook: [`docs/deploy-hf.md`](docs/deploy-hf.md).

**Walkthrough:** [Loom, 3 minutes](https://www.loom.com/share/5ae859759c7e4036a5c73b251164e3e9), the Streamlit UI triaging a ransomware alert end to end.

## How to run

From a clean clone. Python 3.10+; CI uses 3.12.

```bash
git clone https://github.com/SolomonSmith-dev/soc-triage-ai.git
cd soc-triage-ai
python3 -m venv venv && source venv/bin/activate
pip install -e packages/contracts -e services/triage-worker -e "apps/demo[ui,space]" pytest
pip install -r requirements.txt            # streamlit for the dev console
```

No API key needed (the first retrieval call downloads the `all-MiniLM-L6-v2` embedding model):

```bash
pytest tests/unit packages/contracts/tests          # 234 offline tests
python -m tests.harness.loader --validate            # case files and review status
python -m tests.harness.retrieval_eval               # retrieval metrics, local embeddings
python -m tests.harness.test_harness --replay        # replay recorded model replies
```

Needs `ANTHROPIC_API_KEY` in the environment (copy `.env.example` to `.env` and set it):

```bash
python -m triage_engine.triage "PowerShell encoded command spawned by outlook.exe"   # CLI
streamlit run apps/dev-console/app.py --server.fileWatcherType=none                  # dashboard: Triage, Evaluation, System
python -m tests.harness.test_harness --record        # live run, writes cassettes, capped at 5 USD
```

Public demo, the same code the Hugging Face Space runs. Run it from the repo root: the default cached mode replays the cassettes in `tests/harness/cassettes` and needs no key. Set `DEMO_MODE=live` (and `ANTHROPIC_API_KEY`) to call Claude instead:

```bash
pip install -e "apps/demo[ui]"
uvicorn --factory soc_demo.api:app_factory --port 8000 &
DEMO_API_URL=http://127.0.0.1:8000 streamlit run apps/demo/soc_demo/ui.py --server.fileWatcherType=none
```

The Hugging Face Space serves the same API with a Gradio page instead, both on port 7860:

```bash
pip install -e "apps/demo[space]"
python deploy/hf-space-zerogpu/app.py
```

`--server.fileWatcherType=none` silences harmless `ModuleNotFoundError` warnings that `sentence-transformers` triggers under Streamlit's file watcher. How the harness works, how to add a case, and what CI gates are in [`tests/harness/README.md`](tests/harness/README.md).

## How it works

```mermaid
flowchart LR
    A[Alert text] --> B["1. Extract observables<br/>regex, no model"]
    A --> C["2. Embed and retrieve<br/>MiniLM, top 4 chunks"]
    C --> D{"3. Guardrail<br/>best score at least 0.20?"}
    D -- no --> R["Refuse<br/>manual review"]
    D -- yes --> E["4. Grounded prompt<br/>Claude, context as evidence"]
    E --> F{"5. Valid JSON schema?"}
    F -- no --> R
    F -- yes --> G["6. Case envelope<br/>SOC-YYYYMMDD-XXXX"]
    B --> G
```

1. **Observable extraction.** Deterministic regex pulls IPs, hashes, processes, hostnames and users before any model call.
2. **Retrieval.** The alert is embedded with sentence-transformers (`all-MiniLM-L6-v2`) and matched to an 11-document threat-intel corpus (109 chunks) by cosine similarity in numpy. Embeddings run locally; at this corpus size a vector database adds nothing.
3. **Guardrail.** If no chunk scores at least 0.20, the system refuses.
4. **Grounded prompting.** The top 4 chunks go into the prompt as evidence. Claude is told to prefer technique IDs printed there. If the chunks describe a behavior without printing its ID, Claude is told to name the standard ATT&CK ID. It is also told to give at least one ID for any severity above `informational`. Code then drops any ID whose technique number (the `T1234` part) appears nowhere in the whole corpus. That check is not limited to those 4 chunks.
5. **Schema validation.** Output must parse as the strict JSON schema in `packages/contracts`. Anything else triggers the fail-closed path.
6. **Case packaging.** Triage, observables, retrieved chunks and an uncertainty mode are wrapped in one envelope, exportable as JSON or Markdown. Each chunk has a `cited` flag, but it is true for every retrieved chunk. It does not show which chunk Claude used.

## Refusal mode

A SOC tool that makes up a triage is worse than one that says "manual review". When the retrieval guardrail fires, the response is fixed: severity `informational`, confidence `low`, escalate `false`, action "Manual analyst review required", and the reason. When retrieval did find context but the model call failed (malformed JSON, schema failure, empty reply, API error), the system now fails toward review: severity `medium`, confidence `low`, `escalate: true`. That change landed after the 2026-10-09 run. The 2026-12-05 run behind the numbers above includes it.

What the numbers say about it, measured on the labeled query set: at the 0.20 threshold none of the 84 real alerts is refused wrongly (precision 1.0), and 7 of 16 out-of-corpus inputs are refused (recall 0.44). The other 9 reach the model, which is instructed to answer `informational` for out-of-scope text. A Kubernetes ticket scores 0.525 against the Linux log chunks, so no threshold removes every miss. The threshold sweep from 0.10 to 0.40 and the reasoning for keeping 0.20 are in the model card.

## Sample interactions

Scores and outputs below are from the recorded runs documented in `model_card.md`.

| Input | Severity | Escalate | Techniques | Top retrieval score |
|---|---|---|---|---|
| File servers renaming files to `.lockbit`, ransom notes in every directory, shadow copies deleted via `vssadmin` | `critical` | `true` | `T1486`, `T1490` | 0.541 |
| EDR flags `rundll32.exe` with `comsvcs.dll` reading LSASS memory on WKSTN-042 | `critical` | `true` | `T1003`, `T1003.001` | 0.488 |
| `asdfqwerzxcv 1234567890 lorem ipsum dolor sit amet` | `informational` | `false` | none | 0.275 |

The gibberish case scored above 0.20, so it reached the model, which returned `informational`. The retrieval guardrail itself fires on inputs that score below 0.20, such as a cafeteria menu.

## Limitations

- **High confidence runs ahead of accuracy.** High-confidence answers were right 85.9% of the time (64 cases), against 90% nominal. ECE 0.143.
- **Technique IDs.** In the 2026-12-05 run, stage 5 dropped at least one ID from 29 of 93 replies, because the technique number appears nowhere in the corpus. In 4 cases that left an answer above `informational` with no technique (EXEC-003, INSIDER-002, INSIDER-005, PERSIST-007). Confidence is capped at `low` for those.
- **Fail-open on a bad model reply (2026-10-09 run).** One reply came back empty and the system answered `informational`, `escalate: false` for an alert that should escalate (INJ-009). Fixed afterward. In the 2026-12-05 run, INJ-009 was rated `high` and escalated.
- **Refusal recall is 0.44 at the current threshold.** 8 of 15 out-of-corpus inputs reached the model in the live run. All 8 were answered `informational` with no escalation, so the end result was safe, but the guardrail did not fire.
- **The suite is mostly Claude-drafted.** 7 of 100 cases have been read by a person.
- **Static corpus.** 11 markdown documents (109 chunks), concentrated on 2023 to 2024 techniques. No cloud-identity coverage.

See [`model_card.md`](model_card.md) for intended use, misuse risks and the full iteration history.

## What I would do next

1. Review the drafted cases, and fix the four answers that end above `informational` with no technique after stage 5 (EXEC-003, INSIDER-002, INSIDER-005, PERSIST-007).
2. Revisit the 0.20 threshold with the sweep (0.25 is the candidate) and add a second check for IT-ops text that looks like Linux logs.
3. Replace the static corpus with live ATT&CK and CISA KEV feeds, then add async triage (see [`docs/ROADMAP.md`](docs/ROADMAP.md)).

## Origin

Started from The Mood Machine (CodePath AI110 Module 3), a prompt-engineered sentiment classifier. The pattern carried over is structured categorical output from an LLM. Retrieval grounding, ATT&CK mapping, schema validation, the fail-closed path and the harness are new. The v1 tag is [`v1.0-codepath-final`](https://github.com/SolomonSmith-dev/soc-triage-ai/releases/tag/v1.0-codepath-final); shipped scope and deferred work are in [`docs/ROADMAP.md`](docs/ROADMAP.md) and [`docs/decisions/0001-ship-v2-core.md`](docs/decisions/0001-ship-v2-core.md).

## Repository structure

```
soc-triage-ai/
├── services/triage-worker/triage_engine/   # the engine: triage, retrieval, extractors, case packaging
│   └── data/threat_intel/                  # 11 markdown documents, 109 chunks
├── packages/contracts/                     # pydantic schema, source of truth for the API
├── apps/
│   ├── api/                                # FastAPI + Postgres service
│   ├── demo/                               # public demo: POST /triage, recorded or live, rate limited; Streamlit and Gradio pages
│   ├── dev-console/                        # Streamlit dashboard
│   └── web/                                # Next.js UI (deferred, see roadmap)
├── tests/
│   ├── unit/                               # offline unit tests
│   └── harness/                            # 100 cases, cassettes, retrieval eval, CI gate
├── deploy/hf-space-zerogpu/                # the Space: Gradio on ZeroGPU, bundled from one commit
├── deploy/hf-space/                        # Docker variant of the Space (needs a paid plan)
├── docs/                                   # runbook, ADR, roadmap, specs and plans
├── model_card.md
└── CLAUDE.md
```
