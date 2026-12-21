# Phase 3a: commercial opportunity analysis

The goal is not traffic. It is enquiries from the right customers. Rank every idea by what it is worth to this business, not only by search demand.

## Collect from the owner (add to the business profile)
- Most profitable services, and services they want to grow or drop.
- Typical job or customer value, and the best customer types (size, sector, location).
- Enquiry to sale rate (a rough guess is fine; label it a guess).
- Spare capacity: how many extra jobs per month can they actually handle.
- Areas they can serve profitably, and areas that are too far.
- Enquiries they do not want (too small, wrong service, wrong area). These become qualifiers on the page and form.
Never invent these numbers. If the owner does not know, record "unknown" and use ranges clearly labelled as assumptions.

## Classify every target search by buyer intent
| Intent | Example (construction) | Typical priority |
|---|---|---|
| Informational | what is waterproofing | Low, unless it feeds a service page |
| Research | bathroom renovation ideas | Medium |
| Commercial | bathroom renovation cost Sydney | High |
| Transactional | bathroom renovation contractors Sydney | Very high |
| Commercial segment | commercial bathroom renovation Sydney | Potentially very high if it is a target customer |
These are illustrative classes, not measured volumes. Confirm what Google actually shows for each term (see references/18 on the results page).

## Commercial opportunity register
Use templates/commercial-opportunity-register.csv. One row per search cluster:
demand (from GSC, Keyword Planner, Semrush trial; "unknown" if not measured. Keyword Planner often shows ranges such as 100 to 1K for low-spend accounts and Trends is relative only, so record ranges, not false precision), intent, competition and winnability (what ranks, how strong), business fit (1 to 5), expected lead value (owner numbers), effort (S/M/L), target URL (existing or new), decision.

Priority rule of thumb: business fit and lead value first, then winnability, then demand, then effort. A cluster with small demand and a high value buyer often beats a big informational term.

## Opportunity calculator (illustrative only)
monthly searches x click through rate x visitor to enquiry rate x qualified share x lead to sale rate x average sale value.
Example with made up inputs: 500 searches x 8% CTR x 5% = 2 enquiries; 70% qualified = 1.4; 30% close = 0.42 sales; x $5,000 = about $2,100 a month before costs. Fractional sales are a long run average.
Always present this as a scenario with the inputs visible. Never promise it as a forecast. Use the owner's real conversion numbers when available, and show a low, mid and high case.

## Output
A ranked register, the top 5 to 10 pages or upgrades with the reason for each, and a short list of searches deliberately skipped (low value, wrong customer) so they are not re-litigated.

## Keyword data honesty (adapted from claude-seo-skill by Esha Sabir, MIT; see THIRD_PARTY_NOTICES.md)
A keyword map is only as honest as its data. Never fill a metrics column with invented numbers.
| Situation | Write |
|---|---|
| Keyword tool export supplied | The figure plus tool and date, for example `1,900 (Semrush export, 2026-12)` |
| Search Console data | Impressions, clicks and position as given, labelled GSC with the date range |
| Tool available in the session | Use it and cite it |
| Web search only | Record observed results page features and autocomplete wording; volume stays `unknown` |
| No data | `unknown`. A relative estimate (`est. high`, `est. medium`, `est. low`) only if labelled as reasoning, with the basis in a phrase |
Also never invent keyword difficulty, CPC, competitor traffic, ranking positions or "this will get N visits" forecasts. Search Console impressions are real demand for queries the site already appears for: use them before any estimate.

## Expanding a seed topic (modifier families)
Definition and how to; problem or pain; comparison (vs, best, alternatives); audience; attribute; price and cost; location (only for local businesses); format (checklist, calculator, template); questions (who, what, when, why, how, can, should). Real phrasing sources, most reliable first: the site's own Search Console queries, site search, customer emails and sales calls, a keyword tool, live results (autocomplete, related searches, People Also Ask), forums.

Free sources in order: references/32-free-keyword-research.md.

## Map keywords to URLs
One primary cluster per URL. Status per row: `existing - optimise`, `existing - expand`, `new`, `merge into X`, `retire and redirect`. Map to existing pages first. Two queries share a cluster when one page could fully satisfy both; split them when the intent or the answer changes. If you cannot see the results page, say the clustering is unvalidated (scripts/keyword_cluster.py is wording based).

## SERP overlap: when two keywords need one page
Text similarity guesses; the live results show it. Two keywords that return mostly the same URLs want the same page. Collect the top 10 results per keyword (a manual private search in an Australian location, the SerpApi or Serper free tier, or a trial; record how and when), save as `keyword,rank,url`, and run `python scripts/keyword_cluster.py keywords.csv --serps serps.csv --page-map map.csv --links links.csv`. Overlap is the share of the compared depth (top 10, or fewer rows if that is all you have) that both keywords return, so the bands scale:
| Shared results | Meaning |
|---|---|
| 70% or more | same page |
| 40% to 69% | same cluster: one page, or a hub with a spoke when the intent differs |
| 30% to 39% | tie-break: same cluster only if the results share most domains, the intent matches and the volumes are within 5 times; otherwise interlink |
| 20% to 29% | separate pages that link to each other |
| under 20% | separate |
The script groups by intent first, then spot-checks a fixed 20% sample of the pairs that grouping skipped and tells you if any overlap 40% or more (the intent rules need a look). The page map gives one primary page per cluster, an "out of scope" list for the page brief, and a link matrix. A keyword with no SERP rows is listed, not guessed.
To plan location and modifier pages without building thin ones, use `scripts/topical_map.py`: it builds service x modifier x location combinations and keeps only those with real evidence (Search Console, Keyword Planner, Bing or Trends), prints every number with its method label, and drops the rest. Check what it keeps with the SERP overlap step: suburbs that show the same results as the service page are one page. `scripts/content_overlap.py --all-pairs` prints a uniqueness figure for each pair of existing pages and `--ngrams 4` finds phrases repeated across pages.

## Cannibalisation remedies (when two of your URLs target the same intent), in order
1. Merge the weaker page into the stronger and 301 redirect (owner approves).
2. Differentiate so each page serves a distinct intent, and rewrite titles and H1s.
3. Re-point internal link anchors to the chosen page.
4. Canonicalise near duplicates that must stay live.
5. Noindex only pages with no search purpose.
Overlap is not always a problem: a category page and a buying guide can both appear if they serve different intents. Detect with scripts/content_overlap.py and the Search Console Pages tab filtered by query.

End every keyword deliverable with "Gaps and next data to collect" (for example: export 16 months of GSC queries for this service to validate demand and spot cannibalisation).
