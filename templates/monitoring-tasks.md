# Monitoring tasks by approval tier

Contents: Tiers | Autonomous | Queue | Notify | Quarterly maintenance

## Tiers
- **Autonomous:** read only. Writes only to the client brief and client working folder.
- **Queue:** drafts only. A person approves before anything leaves the folder.
- **Notify:** prepares something and tells the account lead.

Schedule these with whatever scheduler the MSP already uses. Scheduling is a change to set up, so agree it with the client first. A failed or skipped run is recorded, never guessed.

## Autonomous

### Weekly quick wins (Search Console and Bing)
- Tier: Autonomous
- Inputs: Search Console and Bing Webmaster exports or read-only connections; scripts/gsc_opportunities.py, scripts/bing_wmt.py
- Outputs: Short list of opportunities added to the client brief
- Stop condition: Stop after one run; stop early and note it if access fails or the data is empty

### Weekly review count and velocity
- Tier: Autonomous
- Inputs: templates/review-tracker.csv filled from public profiles; scripts/review_velocity.py
- Outputs: Velocity line in the client brief
- Stop condition: Stop after the figures are recorded; never write or answer a review

### Clarity snapshot, every 3 days
- Tier: Autonomous
- Inputs: CLARITY_API_TOKEN, scripts/clarity_snapshot.py with --days 3
- Outputs: CSV in the client folder, summary in the brief
- Stop condition: Stop at the daily request limit or on the first failed call

### Monthly Search Console history snapshot
- Tier: Autonomous
- Inputs: Search Console export; scripts/gsc_snapshot.py
- Outputs: Archive under snapshots/gsc in the client folder
- Stop condition: Stop when the month is saved; re-running replaces it

### Monthly Business Profile Performance archive
- Tier: Autonomous
- Inputs: Performance CSV downloaded by a person or an approved API; scripts/gsc_snapshot.py --kind gbp, scripts/gbp_report.py
- Outputs: Archive under snapshots/gbp
- Stop condition: Stop if no export is available and record the gap

### Monthly geo-grid sample
- Tier: Autonomous
- Inputs: Keyword list and grid settings; scripts/geo_grid.py, templates/geo-grid-log.csv
- Outputs: Filled log and score in the client folder
- Stop condition: Stop at the agreed keywords and points; no paid source without a set budget

### Monthly AI prompt panel
- Tier: Autonomous
- Inputs: templates/ai-prompt-panel.md; checked by hand, or an automated runner only within the usage ledger budget
- Outputs: templates/ai-visibility-tracker.csv rows
- Stop condition: Stop when the panel is done or the budget cap is reached

### Quarterly citation and NAP check
- Tier: Autonomous
- Inputs: templates/nap-matrix.csv, public listings; scripts/nap_compare.py
- Outputs: Mismatch list by severity in the brief
- Stop condition: Stop after the listed sources are checked; change nothing on any listing

## Queue

### Monthly Business Profile update drafts
- Tier: Queue
- Inputs: Client brief, approved photos, templates/social-post-plan.md
- Outputs: Drafts waiting for approval
- Stop condition: Stop when the drafts are written; nothing goes live without approval

### Weekly review reply drafts
- Tier: Queue
- Inputs: New reviews, templates/review-reply-library.md
- Outputs: Draft replies waiting for approval
- Stop condition: Stop when each new review has a draft; escalate legal or health matters

### Quarterly local page refresh
- Tier: Queue
- Inputs: Last 3 months of data, location briefs
- Outputs: Proposed edits in a change list
- Stop condition: Stop at the change list; edit the site only after approval (references/06)

### Competitor spam reports
- Tier: Queue
- Inputs: Evidence, templates/gbp-spam-report-log.csv
- Outputs: Draft report and log row
- Stop condition: Stop at the draft; a person decides and lodges it

## Notify

### Monthly report for sign-off
- Tier: Notify
- Inputs: Lead register, snapshots, work log; scripts/monthly_report.py
- Outputs: Draft report and a note to the account lead
- Stop condition: Stop after the note; the account lead delivers it to the client after sign-off

## Quarterly maintenance

### Rules recheck
- Tier: Autonomous
- Inputs: sources/evidence-register.md
- Outputs: List of rows that changed or are out of date
- Stop condition: Stop when every row is checked or marked unverified

### Tool stack refresh
- Tier: Autonomous
- Inputs: i365dev/awesome-seo (MIT) and Suganthan-Mohanadasan/awesome-seo-tools (CC0) compared with references/02
- Outputs: Proposed changes to the tool list
- Stop condition: Stop at the proposal; install and sign up for nothing

### Usage ledger review
- Tier: Autonomous
- Inputs: The usage ledger outside the repo
- Outputs: Spend and quota summary
- Stop condition: Stop after the summary; change no caps without approval
