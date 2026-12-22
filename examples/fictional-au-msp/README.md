# Fictional IT provider (MSP)

Everything here is invented: the business, places, people, queries, figures and results. Nothing comes from a client or a real IT provider. Phone numbers are from the ACMA list reserved for creative works, and web addresses use example.com.au. Playbook used: `playbooks/industries/msp-it-services.md`.

Run every command from the repository root.

| File | Shows | Check with |
|---|---|---|
| README.md | This list | read |
| business-profile.md | Intake for a managed IT provider | read |
| sprint-plan.md | Two weeks of work, ranked by lead value | `python scripts/lead_report.py examples/fictional-au-msp/report-inputs/leads.csv` |
| site/managed-it-support.html | A page with honest dates | site checks below |
| site/microsoft-365-support.html | A page with date problems left in on purpose | site checks below |
| report-inputs/leads.csv | Lead register in the redacted layout: names are one-way codes, no free text | `python scripts/lead_report.py examples/fictional-au-msp/report-inputs/leads.csv --month 2026-11` |
| report-inputs/queries-2026-11.csv | Search Console Queries export, with long questions | query commands below |
| report-inputs/gsc/example-msp/ (2025-11 and 2026-06 to 2026-11, one device.csv each) | Archived Search Console months | monthly report command below |
| report-inputs/ga4.csv | Visits from search | monthly report command below |
| report-inputs/gbp.csv | Business Profile figures | monthly report command below |
| report-inputs/notes.json | What was done and what is next | monthly report command below |
| monthly-report.md, monthly-report.svg | The report and its chart, made by the script | monthly report command below |

## Site checks

Copy and JSON-LD (both pass):

```
python scripts/schema_validate.py examples/fictional-au-msp/site
python scripts/check_copy.py --no-dashes examples/fictional-au-msp/site
```

Dates. This reports two findings (F2 and F4), both on the Microsoft 365 page, none on the managed support page. It exits 1 because it found something.

```
python scripts/freshness_audit.py examples/fictional-au-msp/site/managed-it-support.html examples/fictional-au-msp/site/microsoft-365-support.html --today 2026-12-22
```

## Search queries

Length buckets and the likely parts of long questions:

```
python scripts/gsc_opportunities.py examples/fictional-au-msp/report-inputs/queries-2026-11.csv --mode query-length --brand quillfern --parts --places "exampleton,sampleford" --services "microsoft 365,managed it"
```

Opportunity lists:

```
python scripts/gsc_opportunities.py examples/fictional-au-msp/report-inputs/queries-2026-11.csv --brand quillfern
```

## Monthly report

Rebuild it:

```
python scripts/monthly_report.py --business "Quillfern Office IT (fictional)" --month 2026-11 --register examples/fictional-au-msp/report-inputs/leads.csv --gsc-archive examples/fictional-au-msp/report-inputs/gsc --site example-msp --gbp examples/fictional-au-msp/report-inputs/gbp.csv --ga4 examples/fictional-au-msp/report-inputs/ga4.csv --notes examples/fictional-au-msp/report-inputs/notes.json --out examples/fictional-au-msp/monthly-report.md
```
