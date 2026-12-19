#!/usr/bin/env python3
"""Smoke tests for the scripts. Run: python3 tests/test_scripts.py
Spins up a tiny local site and runs every script against it. Fails loudly on any crash or missing expected finding."""
import sys, os, subprocess, tempfile, threading, http.server, socketserver, pathlib, json, functools

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = ROOT / "scripts"
tmp = pathlib.Path(tempfile.mkdtemp())
site = tmp / "site"; site.mkdir()
HEAD = '<!doctype html><html><head><meta name="viewport" content="width=device-width"><title>{t}</title><meta name="description" content="d"><link rel="canonical" href="/x"></head><body><nav><a href="/">Home</a> <a href="/plumbing.html">Plumbing</a></nav>'
(site / "index.html").write_text(HEAD.format(t="Home") + '<h1>Home</h1><p>' + "word " * 250 + '<a href="tel:0400000000">Call</a> Book now. We will call you within 1 hour.</p></body></html>')
(site / "plumbing.html").write_text(HEAD.format(t="Blocked drain plumber Sydney") + '<h1>Blocked drain plumber Sydney</h1><p>' + "drain " * 250 + '</p><a href="/orphanless.html">x</a><form><input name=a><input name=b></form>' +
    '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Plumber","name":"X"}</script></body></html>')
(site / "orphanless.html").write_text(HEAD.format(t="Blocked drain plumber Sydney") + '<h1>Blocked drain plumber Sydney</h1><p>' + "drain " * 250 + '</p></body></html>')
(site / "lonely.html").write_text(HEAD.format(t="Hot water repair") + '<h1>Hot water repair</h1><p>short</p></body></html>')

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
handler = functools.partial(Quiet, directory=str(site))
srv = socketserver.TCPServer(("127.0.0.1", 0), handler); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port}"
(site / "sitemap.xml").write_text("<urlset>" + "".join(f"<url><loc>{base}/{n}</loc></url>" for n in ("", "plumbing.html", "orphanless.html", "lonely.html")) + "</urlset>")

def run(*args, expect=None):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    assert r.returncode == 0, f"{args[0]} exited {r.returncode}\n{out}"
    for e in expect or []: assert e in out, f"{pathlib.Path(args[0]).name}: expected {e!r} in output:\n{out}"
    print("ok  ", pathlib.Path(args[0]).name); return out

crawl = tmp / "crawl"
run(S / "crawl_audit.py", base, "--out", crawl, expect=["Crawled", "Duplicate titles: 1"])
run(S / "internal_links.py", crawl, expect=["ORPHANS", "lonely.html"])
run(S / "conversion_check.py", base + "/plumbing.html", expect=["no tap-to-call", "what happens after"])
run(S / "schema_validate.py", base + "/plumbing.html", expect=["missing 'address'"])
run(S / "content_overlap.py", site, expect=["pair"])
run(S / "seo_diff.py", "snap", base + "/index.html", "--out", tmp / "a.json")
(site / "index.html").write_text((site / "index.html").read_text().replace("<title>Home", "<title>Changed"))
run(S / "seo_diff.py", "snap", base + "/index.html", "--out", tmp / "b.json")
run(S / "seo_diff.py", "diff", tmp / "a.json", tmp / "b.json", expect=["[MED]", "title"])

(tmp / "q.csv").write_text("Top queries,Clicks,Impressions,CTR,Position\nblocked drain plumber,2,400,0.5%,12.3\nbrandco,50,100,50%,1.0\nhot water cost,0,80,0%,25\n")
run(S / "gsc_opportunities.py", tmp / "q.csv", "--brand", "brandco", expect=["Striking distance", "blocked drain plumber"])
(tmp / "q2.csv").write_text("Top queries,Clicks,Impressions,CTR,Position\nblocked drain plumber,20,400,5%,6\n")
run(S / "content_decay.py", tmp / "q2.csv", tmp / "q.csv", expect=["-90%"])
(tmp / "kw.csv").write_text("keyword,volume\nblocked drain plumber sydney,300\nplumber blocked drains near me,200\nwhat is a blocked drain,900\nbest plumber reviews,50\n")
run(S / "keyword_cluster.py", tmp / "kw.csv", "--out", tmp / "c.csv", expect=["clusters"])
assert "transactional" in (tmp / "c.csv").read_text()
(tmp / "leads.csv").write_text("date,channel,landing_page,type,qualified,won,value,notes\n2026-12-02,organic,/plumbing,call,yes,yes,1200,\n2026-12-03,,/home,form,no,no,,\n")
run(S / "lead_report.py", tmp / "leads.csv", "--month", "2026-12", expect=["Enquiries           : 2", "$1,200", "no channel"])
srv.shutdown()
print("ALL PASSED")
