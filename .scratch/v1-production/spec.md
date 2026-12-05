## Problem Statement

SOC Triage AI is meant to be a v1.0.0 portfolio flagship for a Forward Deployed Engineer role. A hiring manager can already open a URL and read a measured harness, and four gaps still block calling it production:

- The pinned model is `claude-sonnet-4-5`. That model was retired on 2026-11-30. A live record attempt stopped in preflight with an HTTP 404 and scored no cases. The published figure remains the 2026-10-09 run, 76 of 100. The card does not yet say the model is retired.
- The URL that works without cloning is a cached demo. On 2026-12-04 `https://solomonsmith-dev-soc-triage-ai.hf.space/healthz` returned ok, cached mode, 92 replays, 7 refusals and 1 unservable. Cases are not kept there. The API can keep cases in Postgres, but that stack is a local Compose file: the API image runs as root, its server is in reload mode, readiness does not check Postgres, and no host is approved.
- There is no production runbook that covers deploy, roll back, monitor and on-call for both doors. The Space notes explain a redeploy. They do not name a rollback, a monitor or who is on call.
- Professional hygiene is unfinished. CI does not secret-scan. Draft pull requests 21 and 33 hold that work and are not on main. On 2026-12-04 there were 29 open Dependabot alerts. There is no SECURITY.md and no CHANGELOG. The API image is not the non-root shape the demo image already uses.

## Solution

v1.0.0 ships when a hiring manager can judge the product from a URL, and an operator can run the same judgments in a customer-like environment:

- The no-clone URL stays the Hugging Face Space in cached mode. Extraction, retrieval, the refusal guardrail and schema validation run live. The model step replays Cassettes. The Space does not gain Postgres.
- The customer-like environment is the API plus Postgres, from Compose, on a host Solomon approves. Redis and the Next.js app stay out of this path, per the accepted scope ADR. Cases survive an API restart. The image runs as a non-root user, without reload mode, and without a mounted source tree. Readiness fails when Postgres is down.
- A runbook covers both doors: deploy, roll back, monitor, and on-call. On-call is Solomon. No new pager vendor.
- Env vars are named and never given values in docs or issues: `ENVIRONMENT`, `DATABASE_URL`, `ANTHROPIC_API_KEY`, `NEXTAUTH_SECRET` for the API. `DEMO_MODE`, `DEMO_RATE_PER_MINUTE`, `DEMO_RATE_PER_DAY`, `DEMO_MAX_ALERT_CHARS` for the Space. The checked-in default database password is replaced on the customer path. Outside local and test, the service already refuses a default session secret.
- The published harness stays the 2026-10-09 run until Solomon approves one new live record on a current model. The README and the model card say the pin is retired and the number is historical. Issue 13 (raise the score to 90) stays open and is not this gate.
- CI gains a secret scan. Open Dependabot alerts are bumped or given a one-line reason. SECURITY.md and CHANGELOG.md exist. The tag `v1.0.0` is cut only after Solomon says yes. The existing tag `v1.0-codepath-final` stays as history.

No ship date is written down in the repo or the ops notes. Nothing here sets one.

## User Stories

1. As a hiring manager, I want a URL that loads a triage demo without cloning the repo, so that I can see the product in a minute.
2. As a hiring manager, I want that URL to keep working when the model vendor retires a model, so that the demo does not depend on a live key.
3. As a hiring manager, I want the page to show a refusal for text that is not a security alert, so that I see the fail-closed behavior.
4. As a hiring manager, I want the README to say the published 76 of 100 is the 2026-10-09 run on a model that has since been retired, so that I do not treat a dead pin as the current claim.
5. As a hiring manager, I want a results table that still matches the committed harness file, so that the README is not a second, quieter claim.
6. As a hiring manager, I want a runbook linked from the README, so that I can see the operator story as well as the demo.
7. As a hiring manager, I want a v1.0.0 release and a CHANGELOG, so that I can see what shipped.
8. As a hiring manager, I want a SECURITY.md, so that I can see how to report a problem.
9. As an analyst, I want to paste an alert and get a triage with severity, techniques and evidence, so that I can decide whether to escalate.
10. As an analyst, I want a refusal when the corpus does not support a judgment, so that I review the alert myself instead of trusting a guess.
11. As an analyst, I want the evidence list to show which passages were cited, so that I can check the claim.
12. As an analyst, I want the case to still be listed after the API restarts, so that a restart does not drop my work.
13. As an analyst, I want another caller's key to be unable to read my cases, so that the customer stack does not share one open database.
14. As an analyst using the public URL, I want a cached answer only when my alert matches a cassette, so that an unseen alert is not given a fake model reply.
15. As an operator, I want one doc that names the two deploy targets, so that I do not treat the Space and the customer stack as the same system.
16. As an operator, I want the customer stack's env vars listed by name only, so that I can configure a host without a secret landing in git.
17. As an operator, I want `GET /healthz` on the Space to show cached mode and the cassette counts, so that I can see the demo is serving replays.
18. As an operator, I want `GET /healthz` on the API to mean the process is up, and `GET /readyz` to fail when Postgres is down, so that a load balancer can tell liveness from readiness.
19. As an operator, I want the first admin created by the existing seed command, with the password typed and not passed as an argument, so that the password stays out of shell history.
20. As an operator, I want API calls to use an `Authorization` bearer key that is stored only as a hash, so that a database copy does not reveal the key.
21. As an operator, I want the customer image to run as a non-root user, so that a compromise of the process is not root in the container.
22. As an operator, I want the customer process to start without reload mode and without a mounted source tree, so that the host runs the image, not a laptop checkout.
23. As an operator, I want a rollback step that names the previous known-good commit for the Space and the previous image for the API, so that a bad deploy has a way back.
24. As an operator, I want a monitor step that says what to check and how often, so that a sleeping Space or a down database is noticed.
25. As an operator, I want the on-call section to name Solomon and the first three checks, so that a future reader knows who acts.
26. As an operator, I want the customer database password to be one Solomon sets on the host, so that the compose default is not the production password.
27. As an operator, I want live mode on the Space to stay opt-in and capped, so that a public URL does not spend money by default.
28. As the maintainer, I want the model card to name the retired pin before any new record, so that an agent cannot "fix" the README by swapping in an unapproved number.
29. As the maintainer, I want one new live record only after I name the model and the spend cap, so that a re-record cannot start on its own.
30. As the maintainer, I want that record to update the model card only when every case was scored and the card matches the new file, so that a partial run cannot become the claim.
31. As the maintainer, I want CI to fail when a secret-shaped string is pushed, so that a later agent cannot commit a key.
32. As the maintainer, I want each open Dependabot alert bumped to a fixed version, or kept with a one-line reason, so that every open risk is explained.
33. As the maintainer, I want alerts that exist only because the deferred Next.js app is in the tree called out as deferred, so that a web bump is not smuggled in as production work.
34. As the maintainer, I want the v1.0.0 tag to wait for my yes, so that nothing is published by an agent.
35. As an agent building a ticket, I want the glossary terms used in the ticket and in the docs it touches, so that alert, triage, case, refusal, evidence and cassette stay stable.
36. As an agent, I want each ticket small enough to finish in one context, with its blockers named, so that I do not boil the ocean.

## Implementation Decisions

Vocabulary follows GLOSSARY.md. Two proposed ADRs sit in `docs/adr/`: the public URL and the customer stack are different deploys, and the published harness stays the October 2026 run until a new record is approved. The accepted scope ADR (Next.js, Celery, OpenTelemetry, Terraform, pgvector and intel-sync are deferred) stays in force. Each proposed ADR flips to accepted in the pull request that builds it.

**Two doors**

- Door A is the existing Space. Cached mode stays the default. The health contract measured on 2026-12-04 is the baseline: status ok, demo mode, cached mode, replay count equal to the servable cassettes, refusal count 7, unservable count 1. A deploy of Door A is a rebuild from a commit on main, using the existing bundle steps.
- Door B is the API plus Postgres. One Compose project. No Redis service required. No Next.js service. The API listens on its current port. Postgres data lives on a volume.
- Door B env names: `ENVIRONMENT`, `DATABASE_URL`, `ANTHROPIC_API_KEY`, `NEXTAUTH_SECRET`. `ENVIRONMENT` is a value other than local or test, so the default session secret is refused. `ANTHROPIC_API_KEY` may be unset: the API still boots, and a triage that needs a model call fails closed.
- Door A env names, all optional, with their current defaults left as code defaults: `DEMO_MODE`, `DEMO_RATE_PER_MINUTE`, `DEMO_RATE_PER_DAY`, `DEMO_MAX_ALERT_CHARS`.
- The host for Door B is not chosen. Solomon approves it before any deploy. This spec does not name a vendor.

**Health**

- Space: `GET /healthz` is the monitor. `GET /` returns 200 when the page is up.
- API: `GET /healthz` stays a liveness check and does not touch Postgres. `GET /readyz` checks that Postgres answers. When it does not, the status is not ready and the HTTP status is 503. The current handler that always returns ready is the behavior this replaces.

**Persistence**

- A case created through the authenticated API is still returned after a new process opens the same database. The test uses the API's existing test database pattern. No new database engine.
- Keys stay hashed. The seed command stays interactive. No password in an env var and no password in a command argument.

**Customer image**

- The API image creates a non-root user and runs as that user. The server starts without reload mode. A production Compose definition does not mount the source tree and does not publish a default database password. The local developer Compose file may stay as it is, so laptop work does not break. The production definition is the one the runbook uses.

**Runbook**

- One runbook. Two sections, Door A and Door B. Each section has deploy, roll back, monitor and on-call.
- Door A rollback is: bundle the previous main commit and push that Space tree. Door B rollback is: run the previous image tag against the same volume. Rollback does not delete the volume.
- Monitor: Door A, the health JSON above. Door B, liveness and readiness. The runbook states a check a person can run, not a new monitoring vendor.
- On-call is Solomon. First checks are the health URL, the readiness URL, and whether a deploy is in progress. There is no paging service.

**Evals**

- Do not edit the published harness file in the honesty ticket. Change the README and the model card so they say the pin `claude-sonnet-4-5` is retired and the 76 of 100 figure is the 2026-10-09 historical run. The existing test that the card and the README match the JSON still passes.
- The re-record ticket does not start until Solomon writes the model id and a spend cap. One full run. If any case is skipped because of an error, do not replace the published file. After a full run, the card, the README and the JSON agree. Any local run that already exists stays unpublished unless he points at it.
- Issue 13 is unchanged.

**Hygiene**

- Secret scan: finish the work sketched in draft pull requests 21 and 33, on main's CI. A fixture secret in a test push fails the job. Do not print real secrets. Do not weaken the job to go green.
- Dependabot: bump to a fixed version when one exists. Otherwise leave a one-line reason next to the ignore. Alerts that apply only to the deferred Next.js app are listed as deferred under the scope ADR, not upgraded as production work, unless they are the already-open pull request 24 and that pull request is only a lockfile bump Solomon can merge himself.
- SECURITY.md: how to report, what is in scope (the API, the demo, the Space), and the main defences already in the product (refusal, schema validation, hashed API keys, rate limits on the demo).
- CHANGELOG.md in Keep a Changelog form, with a 1.0.0 section written when the release ticket runs.
- The operating contract's stale lines (Space still "to deploy", Sonnet 4.5 as the current model, Python 3.11+ against a 3.12 CI image) are corrected in the docs ticket so they match these decisions. Python for CI and the API image is 3.12.

**Release**

- Tag `v1.0.0` on main and a GitHub release whose notes come from the CHANGELOG. Only after Solomon says yes. Do not move or delete `v1.0-codepath-final`.

## Testing Decisions

A good test drives the system from the outside and checks behavior a user or operator would see. It does not check private helpers or call order.

- Seam 1, the API test client, which already talks to Postgres. Tests: readiness is not ready when the database cannot be reached. A case created with a valid key is still fetched after a second process opens the same database. A different key cannot fetch it. Health stays ok when the database is down.
- Seam 2, the harness replay and the README check that already run in CI. Tests: the honesty edit does not change cassette replay results. The README table still matches the committed JSON. No test calls a live model.
- Seam 3, the existing demo image job and the Space app job. They stay green. The runbook's Door A health contract matches what those jobs already treat as success. CI does not call the public URL.
- The customer image is checked by building it and requesting health from the running container as the non-root user. Reload mode is absent from the process command.
- Secret-scan CI is verified by CI on the pull request that adds it.
- Prior art: the API auth tests, the harness replay gate, the README drift test, the demo image smoke test.

## Out of Scope

- Raising the live score from 76 to 90. That remains issue 13.
- A human review of the 93 draft harness cases.
- Putting Postgres, accounts or live model calls on the public Space.
- A new hosting vendor, a paid Hugging Face Docker plan, or any spend other than the one re-record Solomon approves.
- Next.js, Celery, Redis as a required service, OpenTelemetry, Terraform, pgvector and intel-sync.
- Publishing a local model run that Solomon has not approved.
- Public sign-up, password reset and extra roles.
- Merging the five pull requests that were already open, except where the secret-scan ticket continues drafts 21 and 33.
- Deleting the deferred web app or its open dependency pull request, other than labeling those alerts as deferred.

## Further Notes

- Door A was up on 2026-12-04: root HTTP 200, health as stated above.
- Five open pull requests on that date, so this spec's docs were committed locally and no new pull request was opened.
- Glossary and the two proposed ADRs are on branch `SolomonSmith-dev/matt-pocock-flow-soc`, commits `0cda6bf` and `57151a7`. They are not on main until a pull request exists.
- Orca assigns builders. Merges and the release stay with Solomon.
- Issues 12, 14, 15 and 16 stay as they are. Issue 12's failure classification is already merged.

## Open questions for Solomon

Proxy guesses: none.

Left open on purpose, not guessed:

- Which host runs the customer stack. No repo doc, roadmap line, ops note or spec names one. The deploy ticket is `ready-for-human` until Solomon names the host and says yes.
- Which current model id replaces `claude-sonnet-4-5`, and what the spend cap is. The re-record ticket is `ready-for-human` until he writes both.
