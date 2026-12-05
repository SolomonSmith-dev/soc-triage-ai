---
status: proposed
---

# The public URL and the customer stack are different deploys

The Hugging Face Space at `https://solomonsmith-dev-soc-triage-ai.hf.space` is the URL a person can open without cloning. On 2026-12-04 it answered `/healthz` with status ok, demo mode, cached mode, 92 replays, 7 refusals and 1 unservable cassette. That Space stays a stateless cached demo, which is what the accepted scope ADR already requires (`docs/decisions/0001-ship-v2-core.md`). The customer-like environment is the existing API plus Postgres, run from Compose on a host Solomon approves. No note names that host, so this ADR does not pick a vendor. Redis is only a setting and Celery is deferred, so Redis is not part of this path. The Next.js app is deferred and is not part of this path either.

## Considered options

- **One deploy, the Space, for both the demo and the customer stack**: rejected. The Space does not keep cases, and the scope ADR says the public demo has no Postgres.
- **A new hosting vendor chosen in this spec**: rejected. Nothing in the repo, the roadmap, or the ops notes names one.
- **Make the customer path include Redis and the Next.js app**: rejected. The API code does not use Redis, and the scope ADR leaves Celery and Next.js out of the shipped core.
