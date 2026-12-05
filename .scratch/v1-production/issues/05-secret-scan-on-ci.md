# 05: Secret scan on CI

**Status:** ready-for-agent

**What to build:** A push that contains a secret-shaped string fails CI. The work continues draft pull requests 21 and 33 instead of starting a third design.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. Do not print real secrets. Do not read or commit a `.env` file. Do not weaken an existing ignore to make the job green.

## Acceptance criteria

- [ ] CI on the default branch runs a secret scan.
- [ ] A fixture secret added in the pull request fails that job, and removing it makes the job pass.
- [ ] The job's documentation says what it scans and how a false positive is recorded in one line.
- [ ] Drafts 21 and 33 are the starting point. Close or supersede them in the pull request body so two scanners do not land.

## Blocked by

None (can start immediately).
