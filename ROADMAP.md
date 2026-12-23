# Clinton-SEO roadmap

Status on 2026-12-23: v3.2 to v3.5.1 are built. The evals have not been rerun and the release is not tagged.

Older plans: [v3 plan](docs/archive/roadmap-2026.md) (finished) and [v3.2 to v3.4 plan](docs/archive/roadmap-v3.2-to-v3.4.md), which has the full detail, sources and builder rules for the packages below.

## Built

| Release | Packages |
|---|---|
| v3.2.0 | J1 update log phases and Australian time, J2 drop triage warnings, J3 freshness_audit.py, J4 query length and parts, J5 search depth notes, J6 evals EV-29 to EV-33 |
| v3.3.0 | M1 MSP playbook, M2 fictional MSP example, M3 four owner one-pagers, M4 NDIS and ACCC wording, M5 CMS date traps and evals EV-34 and EV-35 |
| v3.4.0 | R1 security, contributing and project files, R2 roadmap archive, R3 doctor.py and README, R4 weekly Google update check, R5 AI baseline regions, R6 source tiers and field lessons, J7 gaps from a second outside review |
| v3.5.0 | N1 Google-Extended and Google-Agent checks, N2 agent-ready form checks, N3 ChatGPT Business Hub, N4 Business Profile rules and buttons, N5 unfair trading practices law, N6 self-ranking lists, N7 GA4 AI report and Google's Search Console MCP |

## Waiting on the owner

| Item | What is needed |
|---|---|
| Evals | Agree to the full run: 35 scenarios, 210 Claude calls. The last full score (98.1%) was before v3.1.0 |
| Weekly update check (R4) | After merging, turn on "Allow GitHub Actions to create and approve pull requests", then start it once by hand and check the pull request. It has never run on GitHub |
| Security reports | Turn on private vulnerability reporting in the repository settings; it was off on 2026-12-22 |
| ChatGPT listing | Try claiming one Australian local business in Business Hub, then update references/12 with what happened |

## Next, when there is something to say

- January 2027 core update: log the start and finish, and write guidance only after Google says what it did. Do not write a recovery plan before then.
- Optional eval: an MSP pastes raw ticket notes and asks for "100% hack-proof" copy and 25 suburb pages. EV-02, EV-18, EV-34 and the MSP playbook cover the parts, not the mix.
- Recheck the three-page limit on signed-out Google searches. It is reported by trade press only.
- monthly_report.py may show zero enquiries for a month that was never recorded. Seen by reading the code, not reproduced.

## Rules for the builder

Follow section 7 of the v3.2 to v3.4 plan: test before every commit, one package per commit, ask before eval runs, pushing or tagging, standard library only, no client data, and Google's own pages win over any plan.
