# 09: Approve the customer host and deploy

**Status:** ready-for-human

**What to build:** Solomon names the host for the customer stack and deploys it with the runbook. An agent does not pick the host and does not deploy.

**Blocked by:** 01 Path to production, 02 Customer stack image, 08 Production runbook

**Parent:** the v1.0.0 spec

## What to build

Same as above. No note in the repo names a host. This ticket does not guess one.

## Acceptance criteria

- [ ] Solomon writes the host name and says yes to the deploy.
- [ ] Door B is running on that host from the production definition, with env vars set by name on the host and not committed.
- [ ] `GET /healthz` is ok and `GET /readyz` is ready.
- [ ] A Case created with a bearer key is still fetched after the API process restarts.
- [ ] The URL of Door B is written into the runbook. Door A stays the no-clone demo URL.

## Blocked by

- 01 Path to production
- 02 Customer stack image
- 08 Production runbook
