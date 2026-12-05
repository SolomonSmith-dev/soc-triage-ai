---
status: proposed
---

# The published harness stays the October 2026 run until a new record is approved

The engine pin is `claude-sonnet-4-5`. That model was retired on 2026-11-30, and a live record on 2026-12-05 stopped in preflight with a 404 before any case was scored. The README, the model card and `tests/harness/harness_results.json` still publish the 2026-10-09 run: 76 of 100, about 0.59 USD. Those files stay the published numbers until Solomon approves one new live record. A later local run is not a source for the README. Publishing it without that yes would make a claim the default branch cannot show.

## Considered options

- **Change the pin and overwrite the published JSON now**: rejected. A model change needs a fresh live record, and the spend and the model choice are Solomon's.
- **Treat "raise the score to 90" as the v1 gate**: rejected. That work is already issue 13. v1's eval gate is an honest card plus one approved re-record, not a higher target.
