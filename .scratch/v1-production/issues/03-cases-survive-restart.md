# 03: Cases survive an API restart

**Status:** ready-for-agent

**What to build:** A Case saved through the API is still there after a new process opens the same Postgres database, and a different key cannot read it.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. Use the existing API test database. Do not add a new database engine. Do not put Postgres on the public Space.

## Acceptance criteria

- [ ] A caller with a valid bearer key submits an Alert and receives a Case.
- [ ] A second process, pointed at the same database, returns that Case for the same key.
- [ ] A different key gets an authorization failure for that Case.
- [ ] The key is stored only as a hash. The test does not print the key.
- [ ] The seed command still reads the admin password interactively and still refuses it as an argument.

## Blocked by

None (can start immediately).
