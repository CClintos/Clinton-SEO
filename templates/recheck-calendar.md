# Recheck calendar
Publish date | +3 to 7 days indexing check | +7 days | +28 days (clicks, position, AI reports, prompt run) | Monthly
Never double up to catch up. Pace: pace is set per client (example default, set per client: 2 a week); slower if the owner is worried about looking spammy.

## Google core updates
Check with `python scripts/updates_check.py START END` (times show as Sydney; add `--tz` for elsewhere).

| Stage | What to do |
|---|---|
| Announced, not started | `python scripts/updates_check.py --baseline` and work through the list |
| Rolling out | Record figures, do not judge or rewrite yet |
| Complete | Wait at least one week, then compare that week with the week before rollout |
| Two rollouts overlapping | Say the effects cannot be separated |
