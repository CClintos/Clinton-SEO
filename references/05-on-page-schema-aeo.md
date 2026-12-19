# Phase 4: on page, schema and AI search

## Titles and descriptions
- Title 50 to 60 characters, key phrase first, then a qualifier, then brand. Match what people actually type.
- Description 140 to 155 characters, plain benefit and a call to action. Rewrite pages with impressions and no clicks first.
- Keep body copy the owner wrote unless asked; tune titles first.

## Structure for answers (helps Google and AI tools)
- Direct answer in the first paragraph or a short answer box.
- Headings phrased as questions where natural.
- FAQ of 5 to 8 real questions, answers 2 to 4 sentences. Visible FAQ must match FAQPage schema.
- Named author and visible "published" and "reviewed" dates. Update the reviewed date only when you really reviewed.
- Tables for criteria and comparisons; checklists; "what to ask" and "red flags" lists.
- Facts consistent site wide (templates/faq-answer-bank.md keeps one approved answer per question).
- Cite official sources for regulations and dates and recheck them on publishing day.

## Schema (JSON-LD)
- Homepage: LocalBusiness subtype (or Organization) with @id like https://example.com/#business, name, url, logo, address, telephone, areaServed, sameAs (real profiles), identifier (ABN or similar).
- Service pages: Service with provider referencing the @id.
- Guides: Article with headline, author, publisher, datePublished, dateModified.
- FAQPage, BreadcrumbList (canonical equals last breadcrumb).
- Do not mark up what is not visible. No fake review or rating schema. Parse and test every block.
Snippets: templates/jsonld-snippets.html.

## llms.txt
Optional plain file at /llms.txt: business summary, services, areas, key pages with one line each, contact. Google says no special file is needed; it is cheap and some tools read it. Update when pages go live. Template: templates/llms.txt.

## Internal linking
One natural sentence per source page with descriptive anchor text. Map source, target, anchor in a CSV. Hubs link to children, children link back to the hub and to related guides. Nav and footer must be identical site wide; when adding a page to nav, update every page.

## Copy rules
See references/13-copy-and-block-quality.md for the full bar (hand written agency quality, Title Case headings, inserted block rules).
- Plain, human voice in the owner's spelling variant. Short sentences. No stock AI phrases (seamless, robust, leverage, ensure, comprehensive, tailored, journey, peace of mind, "whether you..." openers, "it is not X, it is Y").
- Follow the owner's punctuation rule (one owner banned dashes and hyphens in published copy because it looks AI written; keep exceptions like proper nouns). Check with scripts/check_copy.py.
- No prices unless the owner allows. No claims that are unconfirmed.
- Have the owner read the first paragraph of each guide aloud once.

## Forms
Each page's form needs its own id and data attribute naming the page, so enquiries say where they came from. Fewer fields convert better on mobile. Verify visually.
