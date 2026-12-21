# Unlighthouse (optional)

External tool, not bundled: harlan-zw/unlighthouse (MIT). It runs Lighthouse over many pages of a site on your own machine, so it uses no PageSpeed Insights quota. Checked on the project page 2026-12-22.

If the `seo-unlighthouse` skill is installed, use it for the workflow. This page only covers setup.

- Licence: MIT.
- Install: none needed for a one-off run; needs Node 24.13.1 or later and Chrome.
- Windows notes: run in PowerShell. A large site uses a lot of CPU and memory, so close other work.
- What it adds: a per-page view of performance, accessibility, best practices and SEO, which finds bad templates.

```
npx unlighthouse@beta --site https://example.com.au
pnpm add -D unlighthouse@beta
pnpm exec unlighthouse-ci --site https://example.com.au --budget 80 --reporter json
```

Rules: only crawl sites you manage or have permission to test. Lab scores are one simulated load, not field data. Keep report folders out of the skill repository.
