# 01: Path to production

**Status:** ready-for-agent

**What to build:** An operator can see the two deploy targets, the env var names, and the health checks, and the API readiness check fails when Postgres is down.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. Use the glossary terms Alert, Triage, Case, Cassette, Refusal.

## Acceptance criteria

- [ ] A short doc names Door A and Door B. Door A is the existing public Space in cached mode, URL `https://solomonsmith-dev-soc-triage-ai.hf.space`, which on 2026-12-04 returned health ok, cached, 92 replays, 7 refusals, 1 unservable. Door B is the API plus Postgres. Redis is not required. The Next.js app is not in this path.
- [ ] The doc lists env names only, no values. Door B: `ENVIRONMENT`, `DATABASE_URL`, `ANTHROPIC_API_KEY`, `NEXTAUTH_SECRET`. Door A, optional: `DEMO_MODE`, `DEMO_RATE_PER_MINUTE`, `DEMO_RATE_PER_DAY`, `DEMO_MAX_ALERT_CHARS`.
- [ ] `ENVIRONMENT` other than local or test still refuses a default session secret. `ANTHROPIC_API_KEY` may be unset and the process still boots.
- [ ] `GET /healthz` on the API stays liveness and does not touch Postgres. `GET /readyz` returns 503 when Postgres does not answer, and ready when it does.
- [ ] A test drives this through the API test client. No secret is printed. No `.env` file is read into the doc.

## Blocked by

None (can start immediately).
