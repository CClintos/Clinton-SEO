# Copy and inserted block quality

The owner's bar: copy must read as if an agency copywriter wrote it by hand. If it looks like AI filler, it will be called slop and rejected.

## Copy
- Plain, specific, human. Say who, what, when, how long. Cut buzzwords (seamless, robust, leverage, ensure, comprehensive, tailored, solutions-driven, empower, journey, peace of mind, "in today's fast paced world").
- Vary openings. Do not start every page with the same company sentence. Vary repeated paragraphs (start steps, FAQ answers, "how we can help").
- Headings and card titles follow the client's chosen case (Title Case or sentence case), recorded in their style file. No labels like "Step 1: check...". No lowercase starts in lists unless the site already does it.
- Follow the owner's punctuation, spelling and banned-word rules. These are per client, not universal: record them in a style file (start from templates/style-rules.example.json) and check with `scripts/check_copy.py --style FILE`. Without a style file only the generic checks run (buzzwords, long sentences, title and H1).
- Do not state what the business does not offer. Just never claim it. Do not write "9 to 5 with 24/7" style contradictions: confirm hours wording with the owner.
- No prices, staff counts, size ranges or client details the owner has not approved. Remove them everywhere when told.
- Guides: informative pieces people will read to the end, written by a named person with consent. Do not publish "checklist" or "template" guides unless there is real search demand and real substance. Reframe weak topics to another angle.
- Brochure phrases (Ready to Get Started?, Partner With Us) become plain ones (Talk to us). Keep a before and after file for approval.
- No exaggerated product claims, and no claims of experience or expertise added just to impress: every such claim must be checkable (rater guidance, https://static.googleusercontent.com/media/guidelines.raterhub.com/en//searchqualityevaluatorguidelines.pdf; not a new style rule).

## Inserted blocks (answer boxes, at a glance lists, FAQs, cards)
1. Reuse the site's existing components, classes and spacing. Never invent a new layout. If new CSS is truly needed, add one small stylesheet and bust the cache.
2. No label:value walls. Use real sentences, proper capitalisation, cards or lists the site already uses.
3. Check each block on the live page at desktop and mobile width before calling it done. Screenshots before and after.
4. After any block insert, run the structure check (scripts/html_check.py): balanced tags, one H1, nav and footer present.
5. Audit all blocks added in earlier waves when one is rejected; fix the pattern, not one page.

## Missing tag breakage (a real failure)
A missing closing nav tag silently blanked five pages for days because the page rendered but the main content sat inside an unclosed element. It was found only when someone looked at the live pages. So: run html_check.py on every changed file, look at every new page visually on the live site, and re check a sample of pages a few days later in Search Console (indexed but empty pages are a warning sign).

## Images, testimonials and AI (media ethics)
- Never present AI or stock images as job photos, staff, premises or results. Label illustrative images as illustrative.
- Never AI-generate testimonials, case studies or reviews.
- Full rules, consent and the media rights log: references/28 and references/23.
