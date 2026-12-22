# Google free surfaces: jobs, events, menus, bookings, products, site name

Contents: jobs; events; menus and bookings; GBP products and services; site name and favicon; title links and snippets.

Free places a small business can appear beyond the ten blue links. Markup never guarantees a feature. Markup must match what the page shows. Nothing is published or submitted without the owner's approval. Sources: Google Search Central (CC BY 4.0, paraphrased) and Google Business Profile Help. Checked 2026-12-22.

## Jobs (JobPosting)
**Australia is not listed on Google's region list for the job search experience** (checked 2026-12-22). Do not tell an Australian client their vacancy will appear in a Google jobs box. Still recommend `JobPosting` markup for a real vacancy on its own page, in any country: it makes the page eligible for the Indexing API, which Google recommends over sitemaps for getting job URLs crawled sooner. It does not bring a jobs box in an unlisted country, and a crawl does not guarantee indexing. For applicants, also use the job boards the client uses.

When you mark up a job:
- A real, open vacancy, one job per page, never on a list page. No payment asked of applicants; no login needed to read it.
- Required: `title`, `description`, `datePosted`, `hiringOrganization`, `jobLocation`. Add `validThrough`, `employmentType` and `baseSalary` when true and approved.
- Fully remote roles use `jobLocationType` `TELECOMMUTE` with `applicantLocationRequirements`.
- When filled: set `validThrough` in the past, remove the markup, or return 404 or 410. Stale jobs can bring a manual action.
- To get it crawled quickly: once the approved page is live with `JobPosting` markup, send the URL through the Indexing API and keep it in the sitemap. The API needs a Google Cloud service account that is a verified owner in Search Console; until that is set up, use URL Inspection, Request indexing. The Indexing API is for JobPosting and livestream pages only, 200 publish requests a day by default (references/20). Never use it for service or blog pages.
- Anti-discrimination and pay rules apply to the ad itself (not covered here; confirm before publishing).

Template: templates/jsonld-snippets.html.

## Events
For venues running real events (trivia night, live music, open day). Australia (English) is on Google's event experience list. Check the live results page for the client's suburb before promising anything: showing is not guaranteed.
- Required: `name`, `startDate` (ISO 8601 with time zone), `location` with `name` and `address`.
- Physical events that the public can book. Not discounts, vouchers, opening hours or standing offers, and no sales wording in `name`.
- Cancelled or postponed: keep the page and set `eventStatus`.

## Menus and bookings
- **Menu:** add it in the GBP menu editor, or a menu link, and keep it current on the site as text (not only a PDF or photo). On Restaurant markup, Google documents the `menu` property (a URL); schema.org also defines `hasMenu`.
- **Bookings and orders:** GBP can show booking providers ("Reserve with Google" partners) or your own booking link. A provider may charge fees; check before switching one on. Performance data is not shown for your own link.
- **Restaurants:** OpenTable and TheFork appear on Google's Reserve with Google partner list. Whether either shows a booking button for an Australian venue is (unverified): check with the provider and on the live profile.
- **Health:** Healthengine announced on 6 February 2025 that Australian practices using it get a Google "Book Online" button, with usage fees still applying (vendor announcement). HotDoc's Google booking button is (unverified): ask HotDoc and check the live profile. Health advertising rules still apply (references/23).
- Never promise a booking partner before the owner's current provider confirms it.

## GBP products and services
- **Services** (service businesses in eligible categories): list each service with a plain description, and a price only if it is true. Google rejects prices or phone numbers inside a custom service name.
- **Products:** the product editor is for local stores selling physical goods (mainly those without an online store). Products must follow Shopping ads policy; a breach can remove all of them. Online shops use Merchant Center.
- **Prices:** show the total price including GST and compulsory fees (references/23). A "from" price must be one customers can really get.

## Site name and favicon
- Add `WebSite` markup with `name`, `url` and optional `alternateName` to the home page only (domain or subdomain root). Google does not support site names for subfolders. Keep the name the same in the title, headings and `og:site_name`.
- Favicon: square, at least 8x8 px, larger than 48x48 px recommended, stable URL, linked with `rel="icon"` on the home page. Do not block the home page or the icon in robots.txt.
- Changes can take days to weeks. Neither is guaranteed to show.

## Title links and snippets
Google may show a different title or snippet from yours. Check with a SERP CSV (manual private search, or a SERP tool within its quota):
```
python scripts/title_rewrite_check.py crawl_out/crawl.csv serp.csv --out rewrites.csv
```
SERP CSV columns: `keyword,url,title,snippet`. The result depends on query, device and location, so one capture is a sample.

Fix list for a rewritten title (Google's title link guidance):
1. Every page has a descriptive, concise `<title>`; no "Home".
2. No keyword stuffing and no near-identical boilerplate across pages.
3. Title matches what the page is about, and the visible H1 is the clear main heading.
4. Brand kept short, once, at the start or end. No old year left in it.
5. Same language and script as the content.

Snippets are usually taken from page content and vary by query, so a different snippet is not a fault. If it is poor: write a unique, specific meta description and put a clear answer in the visible text. There is no fixed length limit; long ones are cut to fit the screen.
