# International SEO and hreflang

For clients with AU and NZ (or other) versions of the same pages. Source: Google Search Central, localised versions, multi-regional sites and locale-adaptive pages (CC BY 4.0, paraphrased, checked 22 Dec 2026). Cross-check with the installed seo-hreflang skill if it is there.

Contents: When not to bother; Set-up; Codes; Rules; Methods; Redirects; Checking.

## When not to bother
Skip hreflang if the site has one version in one language for one market. An Australian business that also serves some New Zealand customers from the same pages does not need it. Adding near-copy NZ pages only to use hreflang creates thin duplicates. Use it when there are real, separate pages per language or country: different prices, currency, spelling, stock or contact details.

## Set-up
- Choose the URL shape: country domain (.co.nz), subdomain or folder (/nz/). A folder is usually the least work for a small business. URL parameters are not recommended.
- Server location and location meta tags are weak or ignored signals. A country domain, hreflang, local address, currency and links matter more.
- Change the content for the market (prices, currency, phone, address), not only the country name.

## Codes
- Language: ISO 639-1 (`en`, `zh`). Optional script: ISO 15924 (`zh-Hant`). Optional region: ISO 3166-1 alpha-2 (`en-AU`, `zh-Hant-TW`).
- A region on its own is invalid. Use `en-GB`, not `en-UK` (`UK`, `EU` and `UN` are ignored). `es-419` is not supported.
- `x-default` marks the fallback page, such as a country selector or the main site.

## Rules
- Every version lists itself and every other version. The set is the same on each.
- A link that is not returned is ignored.
- Full URLs with `https://`, not relative ones.
- Each target returns 200, is indexable and is its own canonical.
- Tags go in the `<head>`.

## Methods
HTML `<link rel="alternate" hreflang="..." href="...">`, the HTTP `Link` header (useful for PDFs) and the XML sitemap (`xhtml:link`) are equivalent to Google. Using more than one gives no extra benefit and is harder to maintain, so prefer one. If more than one is present they must agree: the checker flags conflicts, not the mere use of two.

## Redirects
Do not redirect visitors automatically by IP address or browser language. Google advises against it because users and crawlers may not reach every version, and Googlebot sends no `Accept-Language` header. Show a visible link or banner and let the visitor choose.

## Checking
```
python scripts/hreflang_check.py https://example.com.au/ --sitemap https://example.com.au/sitemap.xml
```
It starts at the given URLs (and the sitemap entries), follows every alternate, and reports bad codes, missing self or return links, targets that are not canonical 200 pages, and conflicts between methods. `x-default` missing is a warning. It reads raw HTML, so tags added by JavaScript are not seen. Exit code 1 means errors. Run it only on sites the owner has authorised. After fixing, check again and watch Search Console.
