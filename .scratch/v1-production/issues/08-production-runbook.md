# 08: Production runbook

**Status:** ready-for-agent

**What to build:** One runbook covers deploy, roll back, monitor and on-call for the public Space and for the customer stack.

**Blocked by:** 01 Path to production

**Parent:** the v1.0.0 spec

## What to build

Use the target names, env names and health contract from ticket 01. Do not invent a host or a pager vendor. On-call is Solomon.

## Acceptance criteria

- [ ] Door A section: deploy from a main commit with the existing bundle steps, roll back by bundling the previous main commit, monitor with `GET /healthz` and `GET /`, on-call first checks.
- [ ] Door A health baseline is the 2026-12-04 contract from ticket 01: ok, cached, 92 replays, 7 refusals, 1 unservable. The runbook says what "worse than baseline" means (status not ok, or replay count below the servable cassettes).
- [ ] Door B section: deploy the production Compose definition from ticket 02, roll back by running the previous image against the same volume, do not delete the volume, monitor liveness and readiness.
- [ ] On-call names Solomon. The first checks are Door A health, Door B readiness, and whether a deploy is in progress. No new monitoring account.
- [ ] The README links the runbook. CI does not call the public URL.

## Blocked by

- 01 Path to production
