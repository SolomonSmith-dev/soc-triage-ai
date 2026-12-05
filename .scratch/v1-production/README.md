# v1.0.0 tickets (local only)

GitHub issue create was blocked by the agent permission check on 2026-12-04. Do not retry it from an agent session. Solomon has to allow it in that session's chat. These files are the bodies to paste when that is allowed.

The spec is `../spec.md`. Publish it first, label `ready-for-agent`, then publish the tickets below in order so blockers exist. Use each file's label. Parent is the spec issue. Set native "blocked by" edges from the Blocked by line.

No pull request: the repo already had 5 open pull requests. Docs commits on `SolomonSmith-dev/matt-pocock-flow-soc`: `0cda6bf`, `57151a7`.

| File | Label | Blocked by |
| --- | --- | --- |
| 01-path-to-production.md | ready-for-agent | none |
| 02-customer-image.md | ready-for-agent | none |
| 03-cases-survive-restart.md | ready-for-agent | none |
| 04-honest-published-harness.md | ready-for-agent | none |
| 05-secret-scan-on-ci.md | ready-for-agent | none |
| 06-clear-dependency-alerts.md | ready-for-agent | none |
| 07-security-md-and-changelog.md | ready-for-agent | none |
| 08-production-runbook.md | ready-for-agent | 01 |
| 09-approve-host-and-deploy.md | ready-for-human | 01, 02, 08 |
| 10-approve-rerecord.md | ready-for-human | 04 |
| 11-v1-release.md | ready-for-human | 01 through 10 |

Counts: ready-for-agent 8, ready-for-human 3, needs-triage 0. Proxy guesses in the spec: none.

`needs-info` was missing on GitHub. Creating it was blocked the same way.
