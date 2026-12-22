# Phase 4: on page, schema and AI search

## Titles and descriptions
- Title: accurate and specific, key phrase first, then a qualifier, then brand. About 50 to 60 characters avoids truncation but Google sets no fixed limit. Match what people actually type.
- Description: accurate, plain benefit and a reason to click (about 140 to 155 characters displays fully; Google may rewrite it). Rewrite pages with impressions and no clicks first.
- Keep body copy the owner wrote unless asked; tune titles first.

## Structure for answers (helps Google and AI tools)
- Direct answer in the first paragraph or a short answer box.
- Headings phrased as questions where natural.
- FAQ only where it genuinely helps buyers (real questions, answers 2 to 4 sentences). If FAQPage schema is used it must match the visible text. Google stopped showing FAQ rich results for all sites from 7 May 2026, so the markup is optional and never a selling point (references/20).
- Named author and visible dates where they add trust (expert, health, finance, legal, technical, dated content). Update the reviewed date only when you really reviewed.
- Change a page date only when the content has substantially changed. Check facts and update them when information changes. An old page kept as a record needs enough context that it is not read as current; fake dates are rated Low or Lowest (https://static.googleusercontent.com/media/guidelines.raterhub.com/en//searchqualityevaluatorguidelines.pdf; https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality).
- Check dates before and after a batch of edits, and before a core update: `python scripts/freshness_audit.py URL_OR_FILE... --sitemap URL --history DIR --gsc EXPORT` (read-only). It finds dates that moved while the text did not, dates that disagree or are in the future, old years on current pages, one date shared across most pages, unnamed article authors, broken sources (`--check-links`) and pages worth a real review. Take snapshots with `python scripts/seo_diff.py snap --history DIR` so it has something to compare. The fix is a real update or removing the claim, never a new date on old text.
- Tables for criteria and comparisons; checklists; "what to ask" and "red flags" lists.
- Facts consistent site wide (templates/faq-answer-bank.md keeps one approved answer per question).
- Cite official sources for regulations and dates and recheck them on publishing day.

## Schema (JSON-LD)
- Homepage: LocalBusiness subtype (or Organization) with @id like https://example.com/#business, name, url, logo, address, telephone, areaServed, sameAs (real profiles), identifier (ABN or similar).
- Service pages: Service with provider referencing the @id.
- Guides: Article with headline, author, publisher, datePublished, dateModified.
- BreadcrumbList (canonical equals last breadcrumb). FAQPage optional, for content value only (no rich result). No HowTo markup (deprecated).
- Do not mark up what is not visible. No fake review or rating schema, and no stars from the business's own reviews on LocalBusiness or Organization (ineligible). Parse and test every block.
Snippets: templates/jsonld-snippets.html.

## llms.txt
Optional, low evidence. Google Search ignores llms.txt (and Markdown copies), so it neither helps nor hurts there; some third party tools may read it. Never sell it as a ranking or AI visibility lever. Content: business summary, services, areas, key pages with one line each, contact. Update when pages go live. Template: templates/llms.txt.

## Internal linking
One natural sentence per source page with descriptive anchor text. Map source, target, anchor in a CSV. Hubs link to children, children link back to the hub and to related guides. Nav and footer must be identical site wide; when adding a page to nav, update every page.

## Copy rules
See references/13-copy-and-block-quality.md for the full bar (hand written agency quality, the client's heading case, inserted block rules).
- Plain, human voice in the owner's spelling variant. Short sentences. No stock AI phrases (seamless, robust, leverage, ensure, comprehensive, tailored, journey, peace of mind, "whether you..." openers, "it is not X, it is Y").
- Follow the owner's punctuation rule (one owner banned dashes and hyphens in published copy because it looks AI written; keep exceptions like proper nouns). Record it in the client style file and check with scripts/check_copy.py --style FILE.
- No prices unless the owner allows. No claims that are unconfirmed.
- Have the owner read the first paragraph of each guide aloud once.

## Original content
See references/19: real expertise and information the competitors lack beats generic articles. Check regulated industries (playbooks/industries) before using testimonials or claims.

## Forms
Each page's form needs its own id and data attribute naming the page, so enquiries say where they came from. Fewer fields convert better on mobile. Verify visually.
