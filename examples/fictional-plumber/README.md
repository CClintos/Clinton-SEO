# Fictional plumber

Everything here is invented: the business, suburb, people, competitors, figures and results. Nothing comes from a client. The map point is in the sea off New South Wales. Phone numbers are from the ACMA list reserved for creative works, and web addresses use example.com.au.

| File | Shows | Check with |
|---|---|---|
| business-profile.md | Intake for a service-area business | read |
| site/index.html | A home page with JSON-LD | `python scripts/schema_validate.py examples/fictional-plumber/site` and `python scripts/check_copy.py --no-dashes examples/fictional-plumber/site` |
| gbp-scorecard.csv | Profile scorecard | `python scripts/gbp_score.py examples/fictional-plumber/gbp-scorecard.csv --type sab` |
| commercial-register.csv | Opportunity register | read |
| audit-findings.md, audit-report.md | Findings, then the client report | no placeholders left |
| cro-review.md | Conversion review | read |
| geo-grid-log.csv | 3 x 3 map sample | `python scripts/geo_grid.py score examples/fictional-plumber/geo-grid-log.csv` |
| ai-tracker-2026-11.csv | One month of AI prompt checks | read |
| report-inputs/, monthly-report.md, monthly-report.svg | Monthly report and its inputs | command below |

Rebuild the monthly report from the repository root:

```
python scripts/monthly_report.py --business "Exampleton Pipeworks (fictional)" --month 2026-11 --register examples/fictional-plumber/report-inputs/leads.csv --gsc-archive examples/fictional-plumber/report-inputs/gsc --site example --gbp examples/fictional-plumber/report-inputs/gbp.csv --ga4 examples/fictional-plumber/report-inputs/ga4.csv --notes examples/fictional-plumber/report-inputs/notes.json --out examples/fictional-plumber/monthly-report.md
```
