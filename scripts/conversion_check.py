#!/usr/bin/env python3
"""Check conversion pathways on pages: tap-to-call, forms, privacy and consent, price wording, and whether an AI agent can use the form.
Usage: conversion_check.py [--rendered] [--browser PATH] URL_OR_FILE...

Static check only. It cannot prove a form delivers email, or see server-side spam checks. Always do a real
test submission (owner approved) and confirm receipt. Privacy, spam and price lines are prompts to review
(references/23), not legal findings.

Lines starting "agent:" cover AI agents that fill in forms for people (references/15): fields with no name a machine can
read, and buttons built from div or span. The same faults block screen readers. A clean result does not prove an agent can
enquire: overlays, moving layouts and captchas need a real trial.

--rendered loads each page in headless Chrome, Edge or Chromium first, so forms added by JavaScript (some
form plugins and embed scripts) are seen. It cannot see inside a cross-origin iframe (hosted HubSpot,
Jotform, Typeform or Google forms) or open a popup that needs a click: check those by hand."""
import sys, os, re, html, pathlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse, read_text_any, decode_bytes

CTA = re.compile(r"\b(call|book|get a quote|request|enquire|enquiry|contact|free (quote|consult|assessment)|schedule|talk to|get started|reserve)\b", re.I)
NEXT = re.compile(r"(what happens next|we.ll (call|reply|respond|get back)|within \d+|same day|next business day)", re.I)
NOTICE = re.compile(r"collection notice|personal (information|details|data)|\bwe(\s+will|.ll)?\s+(only\s+)?(collect|use)\b[^.]{0,40}\b(your|details|information)\b|\byour (details|information|data)\b[^.]{0,40}\b(used|collected|shared|stored)\b", re.I)
MARKETING = re.compile(r"newsletter|marketing|special offers|\boffers\b|promotion|subscribe|\bupdates\b|mailing list", re.I)
SPAM = re.compile(r"g-recaptcha|recaptcha/(api|enterprise)\.js|cf-turnstile|challenges\.cloudflare\.com/turnstile|h-captcha|hcaptcha|honey.?pot|gform_validation_container|_gotcha|name=[\"'](?:bot-field|botcheck|hp_[\w-]*|[\w-]*_hp)[\"']", re.I)
HEARD = re.compile(r"how did you (hear|find)|heard?[-_ ]?about|referral[-_ ]?source", re.I)
EMBED = re.compile(r"<iframe[^>]+(hubspot|hsforms|typeform|jotform|docs\.google\.com/forms)|hbspt\.forms|js\.hsforms\.net|elementor-popup|popup%3Aopen|gform_ajax_frame|data-tf-widget", re.I)
FEE = re.compile(r"(\+|\bplus\b|\bexcl?\.?|\bexcluding\b)\s*gst\b|\b(call[- ]?out|booking|service|admin|delivery|card|processing)\s+fees?\b|\bsurcharge", re.I)
TOTAL = re.compile(r"\b(total price|inc\.?\s*gst|incl?\.?\s*gst|including gst|gst inclusive|all inclusive|no (call[- ]?out|booking|extra|hidden) fees?)\b", re.I)


def visible(fragment):
    fragment = re.sub(r"(?is)<!--.*?-->|<(script|style)\b.*?</\1>", " ", fragment)
    return " ".join(html.unescape(re.sub(r"(?s)<[^>]+>", " ", fragment)).split())


def privacy_link(fragment):
    for m in re.finditer(r"(?is)<a\b([^>]*)>(.*?)</a>", fragment):
        if "privacy" in (m.group(1) + m.group(2)).lower():
            return True
    return False


def form_checks(body):
    """Issues for each form that collects contact details."""
    out = []
    for i, m in enumerate(re.finditer(r"(?is)<form\b[^>]*>.*?(</form>|$)", body), 1):
        f = m.group(0)
        if not re.search(r"(?i)<textarea|type=[\"']?(email|tel)|name=[\"']?[\w\[\]-]*(email|phone|name)", f):
            continue  # search or filter form
        near = body[max(0, m.start() - 600):m.end() + 600]
        text = visible(near)
        if not privacy_link(near):
            out.append(f"form {i}: no privacy policy link near the form" + (" (there is one elsewhere on the page)" if privacy_link(body) else ""))
        if not NOTICE.search(text):
            out.append(f"form {i}: no collection notice text near the form (say what you collect and why)")
        labels = {a: visible(b) for a, b in re.findall(r"(?is)<label\b[^>]*for=[\"']([^\"']+)[\"'][^>]*>(.*?)</label>", f)}
        boxes = []
        for c in re.finditer(r"(?is)<input\b[^>]*type=[\"']?checkbox[^>]*>", f):
            tag = c.group(0)
            ident = re.search(r"(?i)\bid=[\"']([^\"']+)", tag)
            label = labels.get(ident.group(1), "") if ident else ""
            label = label or visible(f[c.end():c.end() + 160].split("<input")[0])
            if MARKETING.search(label + " " + tag):
                boxes.append(re.search(r"(?i)\schecked(\s|=|/|>)", tag) is not None)
        if any(boxes):
            out.append(f"form {i}: marketing opt-in is pre-ticked (leave it unticked)")
        elif not boxes and MARKETING.search(visible(f)) and re.search(r"(?i)<textarea|type=[\"']?tel", f):
            out.append(f"form {i}: mentions marketing but has no separate unticked opt-in box")
        if not SPAM.search(f) and not SPAM.search(body):
            out.append(f"form {i}: no captcha or honeypot visible (server-side checks cannot be seen from here)")
        if not HEARD.search(f):
            out.append(f'form {i}: no "How did you hear about us" field (optional, helps attribute leads)')
    return out


def attr(tag, name):
    m = re.search(r"(?is)\s%s\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))" % re.escape(name), tag)
    return html.unescape(next((g for g in m.groups() if g is not None), "")).strip() if m else ""


def agent_checks(body):
    """Issues that stop a browser agent (or a screen reader) understanding or sending a contact form."""
    out = []
    clean = re.sub(r"(?is)<!--.*?-->|<(script|style|template)\b.*?</\1>", " ", body)
    ids = {attr(m.group(0), "id") for m in re.finditer(r"(?s)<[a-zA-Z][^>]*\sid\s*=[^>]*>", clean)}
    label_for = {attr(m.group(1), "for") for m in re.finditer(r"(?is)(<label\b[^>]*>)(.*?)</label>", clean) if visible(m.group(2))}
    for i, m in enumerate(re.finditer(r"(?is)<form\b[^>]*>.*?(</form>|$)", clean), 1):
        f = m.group(0)
        if not re.search(r"(?i)<textarea|type=[\"']?(email|tel)|name=[\"']?[\w\[\]-]*(email|phone|name)", f):
            continue
        wrapped = [(w.start(), w.end()) for w in re.finditer(r"(?is)<label\b[^>]*>.*?</label>", f)
                   if visible(re.sub(r"(?is)<select\b.*?</select>", " ", w.group(0)))]
        unnamed, hint_only = [], []
        for c in re.finditer(r"(?is)<(input|select|textarea)\b[^>]*>", f):
            tag = c.group(0)
            if attr(tag, "type").lower() in ("hidden", "submit", "button", "image", "reset"):
                continue
            if attr(tag, "tabindex") == "-1" or attr(tag, "aria-hidden").lower() == "true" or SPAM.search(tag):
                continue  # honeypot: meant to be skipped
            named = (attr(tag, "aria-label") or attr(tag, "title") or attr(tag, "id") in label_for - {""}
                     or any(r in ids for r in attr(tag, "aria-labelledby").split())
                     or any(a < c.start() < b for a, b in wrapped))
            if named:
                continue
            (hint_only if attr(tag, "placeholder") else unnamed).append(attr(tag, "name") or attr(tag, "id") or c.group(1).lower())
        if unnamed:
            out.append(f"agent: form {i}: no label on {', '.join(unnamed)} (add <label for> or aria-label)")
        if hint_only:
            out.append(f"agent: form {i}: only placeholder text names {', '.join(hint_only)} (add a real label)")
    fake = [t for t in re.findall(r"(?is)<(?:div|span)\b[^>]*\sonclick\s*=[^>]*>", clean) if attr(t, "role").lower() not in ("button", "link")]
    if fake:
        out.append(f"agent: {len(fake)} clickable div or span with no role (use <button> or <a>)")
    return out


def price_hint(body):
    text = visible(body)
    if re.search(r"\$\s?\d", text) and FEE.search(text) and not TOTAL.search(text):
        return "price shown with a fee or tax on top and no total (check the ACL single price rule, references/23)"
    return ""


def render(target, browser):
    """Return the DOM after JavaScript, or None when no browser is available or it fails."""
    from crawl_audit import find_browser
    exe = find_browser(browser)
    if not exe:
        return None
    url = target if target.startswith("http") else pathlib.Path(target).resolve().as_uri()
    try:
        out = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--virtual-time-budget=8000", "--dump-dom", url],
                             capture_output=True, timeout=60).stdout
    except Exception:
        return None
    return decode_bytes(out, "utf-8") or None


def check(t, rendered=False, browser=None):
    if t.startswith("http"):
        st, fin, hdr, body = fetch(t)
    else:
        st, body = 200, read_text_any(t)
    note = ""
    if rendered:
        dom = render(t, browser) if st == 200 else None
        if dom:
            body, note = dom, "  (rendered)"
        else:
            note = "  (rendered mode unavailable, raw HTML checked)"
    p = parse(body); issues = []; txt = " ".join(" ".join(p.text).split())
    tel = [l["href"] for l in p.links if l["href"].startswith("tel:")]
    if not tel: issues.append("no tap-to-call link (tel:)")
    if "viewport" not in p.meta: issues.append("no viewport meta (mobile layout risk)")
    if not p.forms and not any(l["href"].startswith("mailto:") for l in p.links): issues.append("no form or email link")
    if EMBED.search(body) and (not p.forms or re.search(r"(?i)<iframe[^>]+(hubspot|hsforms|typeform|jotform|docs\.google\.com/forms)", body)):
        issues.append("a form or popup seems to be added by script or iframe: " + ("check it by hand" if rendered else "run with --rendered, or check it by hand"))
    for i, f in enumerate(p.forms, 1):
        if not f["submit"]: issues.append(f"form {i}: no submit button found")
        if f["fields"] > 6: issues.append(f"form {i}: {f['fields']} fields (long forms lower mobile conversion; ask only what is needed to respond)")
        if not f["action"]: issues.append(f"form {i}: no action attribute (JS handler? verify delivery)")
    issues += form_checks(body)
    issues += agent_checks(body)
    if price_hint(body): issues.append(price_hint(body))
    if not CTA.search(txt[:1500]): issues.append("no call-to-action wording near the top of the page")
    if not NEXT.search(txt): issues.append("does not say what happens after an enquiry")
    print(f"{t}  status {st}  forms {len(p.forms)}  tel links {len(tel)}{note}")
    for i in issues: print("   -", i)
    if not issues: print("   no static issues found. Still test the form end to end.")


def main(a):
    rendered, browser = False, None
    if "--rendered" in a:
        a.remove("--rendered"); rendered = True
    if "--browser" in a:
        i = a.index("--browser"); browser = a[i + 1]; del a[i:i + 2]
    if not a:
        print(__doc__); return 1
    for t in a:
        check(t, rendered, browser)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
