#!/usr/bin/env python3
"""Met dans sitemap.xml la date de dernière modification de chaque page, lue dans l'historique git. Idempotent.

    python3 tools/sitemap_dates.py      (depuis la racine du repo, après avoir commité les pages modifiées)
"""
import re, subprocess

out = subprocess.run(["git", "log", "--name-only", "--format=@@%as"], capture_output=True, text=True).stdout
last, d = {}, None
for l in out.splitlines():
    if l.startswith("@@"): d = l[2:]
    elif l and l not in last: last[l] = d
s = open("sitemap.xml", encoding="utf-8").read()
s2 = re.sub(r"<loc>https://selectum\.fr/([^<]*)</loc><lastmod>([^<]*)", lambda m: "<loc>https://selectum.fr/%s</loc><lastmod>%s" % (m.group(1), last.get(m.group(1) or "index.html", m.group(2))), s)
open("sitemap.xml", "w", encoding="utf-8").write(s2)
print("sitemap.xml : dates relues dans l'historique git")
