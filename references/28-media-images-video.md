# Images, video, YouTube and media ethics

Job photos and short videos are free lead channels for trades, engineering and similar clients. Misused images are a legal risk. Vendor facts checked 22 Dec 2026 (Google pages CC BY 4.0, paraphrased; image checks adapted from AgriciDaniel/claude-seo seo-images, MIT).

Contents: Ethics rules; Image SEO; Image speed; Licence metadata; Video on the site; YouTube; Search Console for social channels; Checklists.

## Ethics rules (apply before anything else)
- **Never present AI or stock images as job photos**, staff, premises or results. Label illustrative images as illustrative. This is an Australian Consumer Law misleading-conduct risk, and for health and cosmetic clients an Ahpra and TGA risk (references/23).
- **Never AI-generate testimonials**, case studies or reviews.
- Before and after images for health and cosmetic clients follow the Ahpra cosmetic rules (references/23).
- Every site image and video has a recorded source and licence in templates/media-rights-log.csv. Customer photos need the customer's consent. Photos of customers' homes show no house numbers, number plates or faces without consent.
- YouTube: use only licensed music, for example the YouTube Audio Library (some tracks need a credit). Do not reuse third-party footage without permission.
- Owner approves every upload.

## Image SEO
- Use `<img>` elements. Google does not index CSS background images.
- Keep a `src` fallback when using `srcset` or `<picture>`.
- Short descriptive file names (`switchboard-upgrade-parramatta.webp`, not `IMG_2041.jpg`).
- Alt text says what the image shows in the page's context. No keyword stuffing. Decorative images get `alt=""`.
- Captions name the job type and suburb where true and where the customer agrees.
- Put the image next to the text it illustrates, on a page about that subject.
- An image sitemap helps when images are loaded in ways Google may miss.

## Image speed
- The main above-the-fold (LCP) image: `fetchpriority="high"`, never `loading="lazy"`.
- Other images: `loading="lazy"` and `decoding="async"`.
- Set `width` and `height` on every `<img>` to prevent layout shift.
- Resize to the size shown (with 2x for sharp screens), then export WebP or AVIF. Recipe: integrations/image-optimise.md. It removes EXIF and GPS data by default.

## Licence metadata (optional)
- Google can show creator, credit and licence details from `ImageObject` structured data or IPTC photo metadata. A "Licensable" badge needs a licence link. Only useful when the client licenses photos.
- IPTC creator and copyright fields can be written with exiftool (integrations/image-optimise.md).
- If an image was made with generative AI and goes into Merchant Center, keep its IPTC `DigitalSourceType` tag: Google requires it. Do not strip that one.

## Video on the site
- Google wants a **watch page**: an indexed page whose main purpose is that one video, with its own title and description. A video in a corner of a service page may not be indexed as a video.
- Embed the video where it can be seen. Do not hide it behind other elements or require a click or swipe to load it.
- Give it a thumbnail at a stable, crawlable URL (at least 60x30 pixels; larger is better).
- `VideoObject` needs `name`, `thumbnailUrl` and `uploadDate`. Add `description`, `duration`, `contentUrl` or `embedUrl`, and `creator`. Snippet: templates/jsonld-snippets.html.
- Key moments: `Clip` (you list each segment) or `SeekToAction` (you give the timestamp URL pattern). The video must be at least 30 seconds and support links into the middle.

## YouTube
Use templates/youtube-video-checklist.md for each upload.
- Title: 100 characters is YouTube's limit. Keeping it near 60 to 70 characters so it is not cut off is a **heuristic**, not a YouTube rule.
- Chapters in the description: first at 00:00, at least three, in order, each at least 10 seconds.
- Description: what the job was, the suburb or service area, a link to the matching service page.
- Upload a transcript or check the automatic captions.
- One project, one short video. Real footage from real jobs.
- YouTube Data API (optional): `search.list` has its own quota bucket of 100 calls a day, separate from the 10,000-unit daily allowance for most other calls. Re-check the quota page before building on it.

## Search Console for social channels
Search Console offers **platform properties** for YouTube, Instagram, TikTok and X: clicks, impressions and queries for that content in Google Search (also News, Discover and generative AI reports where there is traffic). It does not show views on the platform itself. The rollout is gradual, so an account may not have it yet. API access for these properties is (unverified). If a connected Search Console tool lists creator or platform properties, read them; do not assume it does. Adding one needs the account owner to verify.

## Checklists
- templates/youtube-video-checklist.md
- templates/media-rights-log.csv (one row per file)
- integrations/image-optimise.md
