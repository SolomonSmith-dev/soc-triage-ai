# 10: Approve one live re-record

**Status:** ready-for-human

**What to build:** Solomon names the replacement model and a spend cap. One full live harness run then replaces the published 2026-10-09 figure. Nothing runs before that yes.

**Blocked by:** 04 Published harness stays the October 2026 run

**Parent:** the v1.0.0 spec

## What to build

Same as above. The pin `claude-sonnet-4-5` is retired (HTTP 404 on a preflight, no cases scored). This ticket does not choose the new model id.

## Acceptance criteria

- [ ] Solomon writes the model id and the spend cap in this issue.
- [ ] One live run uses that model and stops at the cap. If the run does not score every harness case, the published JSON, README and model card stay as ticket 04 left them.
- [ ] After a full run, the JSON, the README and the model card agree, including standard and adversarial rates, refusal, injection, schema failures, latency and cost.
- [ ] A run that already exists only on a local branch is not published unless Solomon names that run in this issue.
- [ ] No cassette or result file is committed from a partial run.

## Blocked by

- 04 Published harness stays the October 2026 run
