# Manual action lookup

Types from Google's Manual Actions report help (support.google.com/webmasters/answer/9044175, CC BY 4.0, paraphrased, checked 2026-12-22). Check the live report for the current wording. Fix every affected page, make sure Google can crawl them, then request review once.

| Manual action | Likely cause | Fix | Say in the request |
|---|---|---|---|
| Unnatural links to your site | Bought or manipulative inbound links | Get links removed; disavow what cannot be removed (references/25) | Campaign stopped, removals logged, disavow file |
| Unnatural links from your site | Paid or swapped outbound links | Remove or qualify with `rel` | Which links and how qualified |
| Thin content with little or no added value | Doorway, scraped or thin affiliate pages | Improve or remove | Pages changed or removed |
| Site abused with third-party spam | Spam in forums, comments, uploads, search pages | Remove, moderate, `rel="ugc"`, block abuse | What was removed and prevention |
| User-generated spam | Spam posts and profiles | Remove and prevent | Controls added |
| Spammy free host | Many spam sites on a free host | Remove accounts, contact host | Abuse controls |
| Structured data issue | Misleading or hidden markup | Remove or correct it | Markup changed |
| Cloaking and/or sneaky redirects | Different content for Google or users; often a hack | Remove code (references/27) | Cause and clean-up |
| Sneaky mobile redirects | Mobile users sent elsewhere; hack or ad script | Audit scripts, remove | Script or code removed |
| Cloaked images | Google image shows something users do not see | Show the same image or block | Change made |
| Hidden text and/or keyword stuffing | Hidden or repeated keywords | Make visible or remove | Pages changed |
| Back button hijacking | Code changes browser history to trap users | Remove the script | Script removed |
| Major spam problems | Aggressive or repeated violations, scaled content abuse | Full policy clean-up | Full account of changes |
| Site reputation policy | Third-party content published to borrow the site's ranking | Move, remove or noindex it, or make it first party | Who made it and what changed |
| AMP content mismatch | AMP and normal page differ | Match them, fix canonical | Fix made |
| News and Discover policy violations | Dangerous, deceptive, hateful, sexual, violent, medical or other banned content | Remove or correct; show editorial changes | Policy change and examples |

Security issues (hacked content, malware, social engineering) are a separate report: references/27.
