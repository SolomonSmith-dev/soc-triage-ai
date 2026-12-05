# 06: Clear dependency alerts

**Status:** ready-for-agent

**What to build:** Every open Dependabot alert is either bumped to a fixed version or kept with a one-line reason. On 2026-12-04 there were 29 open alerts.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. Alerts that apply only to the deferred Next.js app are listed as deferred under the accepted scope ADR. They are not upgraded as production work. Pull request 24 stays Solomon's to merge if it is only that lockfile bump.

## Acceptance criteria

- [ ] Each open alert on the API, the engine, the demo and the Space is closed by a bump, or has a one-line reason next to an ignore.
- [ ] Alerts that exist only because the deferred web app is in the tree are listed as deferred, with the scope ADR named.
- [ ] CI stays green. No secret is added. No alert is dismissed with a blank reason.
- [ ] The pull request body has the before and after open-alert counts.

## Blocked by

None (can start immediately).
