#!/usr/bin/env python3
"""Reconstruit sitemap.xml à partir des .html du site.
Exclut les pages noindex. Priorités : accueil 1.0 ; hubs/index de section & etudes 0.9 ;
comparatifs 0.8 ; avis/guides/code-promo/parrainage/actualites/guide-achat 0.7 ; reste 0.6.
Usage : python3 tools/build_sitemap.py
"""
import os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://selectum.fr"
TODAY = datetime.date.today().isoformat()
SKIP_DIRS = {".git", ".github", ".claude", ".netlify", "assets", "css", "tools", "lp"}

def priority(rel):
    if rel == "index.html":
        return "1.0"
    parts = rel.split("/")
    top = parts[0]
    name = parts[-1]
    if name == "index.html" or top == "etudes":
        return "0.9"
    if top == "comparatifs":
        return "0.8"
    if top in {"avis", "guides", "code-promo", "parrainage", "actualites", "guide-achat", "outils"}:
        return "0.7"
    return "0.6"

# Conserver les lastmod existants (ne pas prétendre que tout a changé aujourd'hui)
prev = {}
sp = os.path.join(ROOT, "sitemap.xml")
if os.path.exists(sp):
    txt = open(sp, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'<loc>([^<]+)</loc><lastmod>([0-9-]+)</lastmod>', txt):
        prev[m.group(1)] = m.group(2)

urls = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
    for fn in filenames:
        if not fn.endswith(".html"):
            continue
        full = os.path.join(dirpath, fn)
        rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
        try:
            head = open(full, encoding="utf-8", errors="ignore").read(4000)
        except Exception:
            continue
        if re.search(r'<meta[^>]+noindex', head, re.I):
            continue
        urls.append(rel)

urls.sort()
out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for rel in urls:
    loc = f"{BASE}/{rel}"
    lastmod = prev.get(loc, TODAY)
    out.append(f'  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod>'
               f'<changefreq>weekly</changefreq><priority>{priority(rel)}</priority></url>')
out.append('</urlset>')
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print(f"sitemap.xml : {len(urls)} URLs")
