# Accessibility quick wins: [site] [date]

A short check for problems that also cost search visibility and leads. It is not a WCAG audit and not legal advice. A pass here does not mean the site conforms to WCAG (references/23).

| Check | SEO and lead overlap | How to check | Result | Fix |
|---|---|---|---|---|
| Images that carry meaning have useful alt text; decorative images have alt="" | Image search and page context | Source or axe | | |
| Link and button names say where they go (no bare "click here" or icon with no name) | Internal link anchor text | Tab through; screen reader link list | | |
| One clear H1; headings in a sensible order | Page topic and structure | Heading outline | | |
| Every form field has a visible label; errors are stated in text | Form completions | Submit an empty form | | |
| `<html lang="en-AU">` (or the real language) | Language signal | View source | | |
| Text and buttons have enough contrast (WCAG 2.2 AA: 4.5 to 1 for normal text, 3 to 1 for large text) | Readability on phones | DevTools contrast picker | | |
| Menu, form and call button work by keyboard, with visible focus | Every visitor can enquire | Keyboard only | | |
| Page still works at 200% zoom and on a narrow phone | Mobile conversion | Browser zoom | | |

## Tools and their limits
- Automated checks miss many issues. Keyboard, zoom, screen reader and reading-order checks are manual.
- axe-core (MPL-2.0; external tool only, nothing copied here). Deque says it finds about 57% of WCAG issues on average: **Study (vendor study)**, not a fact about your site.
- pa11y (LGPL-3.0; external tool only): `pa11y https://example.com.au --runner axe`. Pa11y 10 needs an even-numbered Node.js, 22.13 or newer.
- Lighthouse accessibility score: a subset of automated checks, not a compliance score.

## Overlays and widgets
Accessibility overlays and widgets are not a WCAG fix. Never sell or recommend one. Fix the underlying HTML, styles and content.
