# 07: SECURITY.md, CHANGELOG, and the stale contract lines

**Status:** ready-for-agent

**What to build:** A visitor can read how to report a security issue, and the operating contract no longer says the Space is still waiting to be deployed or that Sonnet 4.5 is the current model.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. Python for CI and the API image is 3.12. Say that where the contract still says 3.11+ or the README badge still says 3.10+ as if it were the only version.

## Acceptance criteria

- [ ] SECURITY.md says how to report, what is in scope (the API, the demo, the Space), and the defences already shipped: refusal, schema validation, hashed API keys, demo rate limits.
- [ ] CHANGELOG.md uses Keep a Changelog form. The 1.0.0 section can be a draft headed "unreleased" until the release ticket adds the date.
- [ ] The operating contract matches Door A being live in cached mode, the retired model pin, and Python 3.12 for CI and the API image.
- [ ] No secret values. No new product behavior.

## Blocked by

None (can start immediately).
