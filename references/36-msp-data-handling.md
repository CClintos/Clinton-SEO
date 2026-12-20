# MSP data handling, consent and retention

The MSP processes client Search Console, GA4, Clarity, Business Profile, CRM and lead data with an AI model and sometimes third-party tools. These rules protect the client, the MSP and trust. Plain-English guidance, not legal advice: confirm obligations with the MSP's own lawyer. Facts checked 20 Dec 2026 (sources/evidence-register.md); re-check vendor terms before quoting them.

## Disclosure
- The statement of work and templates/data-processing-disclosure.md tell the client that their data (Search Console, GA4, Clarity, Business Profile, CRM and lead exports) is processed by an AI model (Claude, by Anthropic) under the MSP's account, and by any named third-party tools.
- State the plan honestly. Under Anthropic's Commercial Terms (Claude Team, Enterprise and the API) Anthropic may not train models on customer content; API inputs and outputs are deleted within 30 days by default (longer for safety-flagged chats and for feedback, which can be kept 5 years and used for training, so do not rate chats that contain client data). On consumer plans (Free, Pro, Max, including Claude Code on those accounts) training is a per-user setting ("Help improve our AI models"): use a commercial plan for client data, or at minimum turn that setting off and check it. Record the plan and the date you checked its terms in the client brief.

## Consent before trials
- A client's domain, competitor list or any client data goes into a third-party trial or free-tool account (SE Ranking, Otterly, BrightLocal, AthenaHQ, SerpBear, Gemini API and similar) only after the client's written OK, logged in templates/third-party-consent-log.csv.
- Public-only checks that need no account (Rich Results Test, PageSpeed Insights on a public URL) need no consent.
- Delete trial projects at trial end and log the date.

## Minimise
- Never upload lead registers, CRM exports or anything with names, phone numbers or emails to third-party trials.
- When Claude needs lead data, redact first: `python scripts/lead_report.py register.csv --redact safe.csv` hashes name, email, phone and address columns, drops free-text notes and masks emails and phone numbers elsewhere. Check the output before sharing.
- Keep the lead register itself free of personal details where possible (a lead ID or initials).
- Clarity recordings stay in Clarity; check masking is on before installing.

## Retention and deletion
- Client working folder (outside the repo, see README): kept for the engagement plus 90 days after offboarding (policy default; set per MSP). Then give the client an export, delete the folder, and log the deletion in the access register.
- Trial projects: deleted at trial end. Prospect snapshots (pre-sale audits): 90 days.
- Track what you hold per client in templates/data-source-checklist.md.

## MSP obligations
- Privacy Act 1988: most businesses with annual turnover of AUD 3 million or less are exempt, but some are covered whatever their size, including health service providers, businesses that trade in personal information and contractors under a Commonwealth contract. Many MSPs are covered by turnover or by contract; assume the Australian Privacy Principles apply unless the MSP's lawyer says otherwise.
- Notifiable Data Breaches scheme: if personal information is lost or accessed without authority and serious harm is likely, assess within 30 days and notify affected people and the OAIC as soon as practicable. Know who in the MSP makes that call.
- Statutory tort for serious invasions of privacy (in force from 10 June 2025): needs an intentional or reckless serious invasion, so carelessness alone does not trigger it, but careless handling of recordings or lead data can still breach the APPs or become a notifiable breach.
