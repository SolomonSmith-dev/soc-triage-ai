# 02: Customer stack image

**Status:** ready-for-agent

**What to build:** The API image that Door B runs is a production process: non-root, no reload mode, no mounted source tree, and no default database password in the production definition.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. The local developer Compose file can stay as it is. The runbook will point at the production definition, not the developer one.

## Acceptance criteria

- [ ] The API image creates a user and runs the server as that user. The process command does not use reload mode.
- [ ] A production Compose definition builds that image, depends on Postgres, stores data on a volume, and does not mount the source tree.
- [ ] The production definition does not contain a database password. The password is supplied at deploy time and is not committed.
- [ ] `docker compose` build of that definition starts, `GET /healthz` returns ok, and the server process owner is not root.
- [ ] The public Space image and its CI job are unchanged.

## Blocked by

None (can start immediately).
