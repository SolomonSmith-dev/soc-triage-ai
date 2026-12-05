# 04: Published harness stays the October 2026 run

**Status:** ready-for-agent

**What to build:** The README and the model card say the pin `claude-sonnet-4-5` is retired and that 76 of 100 is the 2026-10-09 historical run. They do not publish any newer number.

**Blocked by:** None (can start immediately)

**Parent:** the v1.0.0 spec

## What to build

Same as above. This ticket does not re-record and does not change the harness JSON.

## Acceptance criteria

- [ ] The README and the model card name `claude-sonnet-4-5` as retired and cite the 2026-10-09 run, 76 of 100, as the published figure.
- [ ] The committed harness JSON is unchanged.
- [ ] The existing check that the README and the model card match that JSON still passes.
- [ ] Offline replay still passes under the same rules CI already uses.
- [ ] No local run that is not already on main is copied into the README, the card, or the JSON.

## Blocked by

None (can start immediately).
