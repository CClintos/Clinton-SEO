WordPress-like fixture for later work packages (C1 crawl v3, A4 sitemap and redirects).
Cases: sitemap index with 2 child sitemaps (robots Sitemap: line), noindex page listed in the sitemap, orphan page in the sitemap only,
3-hop redirect chain /old-services/ -> /older-services/ (302) -> /services-v2/ (308) -> /services/, redirect loop /loop-a/ <-> /loop-b/,
soft 404 at /missing-page/ (200 with a not-found page), real 404 at /gone/, a link to a staging host, and a contact form injected by JavaScript.
