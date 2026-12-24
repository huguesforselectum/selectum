#!/usr/bin/env python3
"""Corrections du 24/12/2026 demandées par Hugues (idempotent, à lancer depuis la racine du repo).

A. Blank : le groupe Crédit Agricole arrête la marque et transfère ses clients vers Pro by Crédit Agricole, au plus tard
   en janvier 2027 (annonce de juillet 2026). Même traitement qu'Orange Bank :
   - ses 7 pages (avis, code promo, parrainage, guide, 3 duels) : bandeau, noindex, titres « archive » pour les 4 pages marque,
     encart « offre en cours » retiré, boutons renvoyés vers le comparatif des comptes pro ;
   - partout ailleurs : cartes, lignes de tableau, puces et liens vers Blank retirés ;
   - /go/blank mène au comparatif des comptes pro.
B. comparatifs/meilleur-compte-pro.html visait la même requête que le comparatif principal : page supprimée,
   redirection 301 vers /comparatifs/comptes-pro.html, liens internes mis à jour, sitemap nettoyé.
C. /go/keobiz : lien d'affiliation fourni par Hugues (affilié 1058).
"""
import glob, os, re

COMP = "/comparatifs/comptes-pro.html"
BLANK = {"avis/blank.html": "Blank : le compte pro s'arrête (page d'archive)",
         "code-promo/blank.html": "Code promo Blank : plus d'offre, le compte pro s'arrête",
         "parrainage/blank.html": "Parrainage Blank : programme arrêté, le compte pro s'arrête",
         "guides/blank.html": "Guide Blank : le compte pro s'arrête (page d'archive)",
         "comparatifs/shine-vs-blank.html": None, "comparatifs/qonto-vs-blank.html": None, "comparatifs/blank-vs-finom.html": None}
BANDEAU = ('<div class="highlight-box" data-closed="blank" style="border-left-color:#d97706;"><p>⚠️ <strong>Blank n\'ouvre plus de comptes.</strong> '
           'Le groupe Crédit Agricole arrête la marque et transfère ses clients vers Pro by Crédit Agricole, au plus tard en janvier 2027. '
           'Cette page est conservée à titre d\'archive. Voir notre <a href="%s">comparatif des comptes pro</a>.</p></div>' % COMP)
DOUBLON = "comparatifs/meilleur-compte-pro.html"
KEOBIZ = "https://www.keobiz.fr/programme-affiliation-keobiz-2/?utm_campaign=affilie1058&utm_medium=lp&utm_source=affilie&ae=1058"
LIEN_BLANK = r'href="[^"]*(?:/blank\.html|blank-vs-[a-z-]+\.html|-vs-blank\.html)"'


def sans_blank(t):
    t = re.sub(r'<div class="actu-item">\s*<div class="actu-logo"><img[^>]*logos/blank\.png.*?<a href="/go/blank"[^>]*>[^<]*</a>\s*</div>', "", t, flags=re.S)
    t = re.sub(r'<div class="result-card"[^>]*>\s*<div[^>]*><img src="/assets/logos/blank\.png".*?<a href="/go/blank"[^>]*>[^<]*</a>\s*</div>', "", t, flags=re.S)
    t = re.sub(r"<tr><td><strong>Blank</strong></td>.*?</tr>", "", t, flags=re.S)
    t = re.sub(r"<li>\s*<a %s[^>]*>[^<]*</a>[^<]*</li>" % LIEN_BLANK, "", t)
    t = re.sub(r'<a %s class="hub-item">.*?</a>\s?' % LIEN_BLANK, "", t, flags=re.S)
    t = re.sub(r'<a %s class="(?:rel-chip|vs-link-chip)">[^<]*</a>' % LIEN_BLANK, "", t)
    t = t.replace("<strong>Blank</strong>, ", "").replace(", <strong>Blank</strong>", "")
    return t


def sans_doublon(t):
    """Liens vers l'ancienne page « meilleur compte pro » : retirés si la page pointe déjà vers le comparatif, sinon redirigés."""
    lien = r'href="(?:\.\./|/)?comparatifs/meilleur-compte-pro(?:\.html)?"'
    deja = 'href="%s"' % COMP in t
    def puce(m):
        return "" if deja else m.group(0).replace(re.search(lien, m.group(0)).group(0), 'href="%s"' % COMP)
    t = re.sub(r'<a %s class="(?:rel-chip|hub-item|vs-link-chip)">.*?</a>\s?' % lien, puce, t, flags=re.S)
    t = re.sub(r'<a class="ac-card" %s>.*?</a>\s*' % lien, puce, t, flags=re.S)
    t = re.sub(r"<li>\s*<a %s[^>]*>[^<]*</a>[^<]*</li>" % lien, puce, t)
    return re.sub(lien, 'href="%s"' % COMP, t)


def main():
    st = dict(blank_pages=0, blank_ailleurs=0, doublon=0)
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "node_modules/", "youtube/")) or f.startswith("google") or f == DOUBLON:
            continue
        t = open(f, encoding="utf-8").read(); t0 = t
        if f in BLANK:
            if 'data-closed="blank"' not in t:
                t = re.sub(r'(<(?:main|div) class="article-body"[^>]*>)', lambda m: m.group(1) + BANDEAU, t, count=1)
                st["blank_pages"] += 1
            if re.search(r'<meta name="robots" content="[^"]*">', t):
                t = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, follow">', t, count=1)
            else:
                t = t.replace("</title>", '</title>\n<meta name="robots" content="noindex, follow">', 1)
            t = re.sub(r'<h2 id="teste">.*?(?=<h2 id="cas-usage">)', "", t, flags=re.S)
            # plus d'offre à présenter : encart « offre en cours » retiré, boutons renvoyés vers le comparatif
            t = re.sub(r'(?:<h2 id="offre">[^<]*</h2>\s*)?<div class="promo-box">.*?<p class="promo-note">.*?</p>\s*</div>\s*', "", t, flags=re.S)
            t = t.replace('<li><a href="#offre">L\'offre du moment</a></li>', "")
            t = re.sub(r'<div class="sidebar-cta"><h4>[^<]*</h4><p>[^<]*</p><a href="/go/blank"[^>]*>[^<]*</a></div>',
                       '<div class="sidebar-cta"><h4>👉 Comptes pro</h4><p>Blank n\'ouvre plus de comptes : voir les comptes pro comparés.</p><a href="%s" class="btn-green" style="width:100%%;justify-content:center;">Voir le comparatif →</a></div>' % COMP, t)
            t = re.sub(r'<a href="/go/blank" class="([^"]*)"( style="[^"]*")?[^>]*>[^<]*</a>', lambda m: '<a href="%s" class="%s"%s>Voir le comparatif des comptes pro →</a>' % (COMP, m.group(1), m.group(2) or ""), t)
            titre = BLANK[f]
            if titre:
                t = re.sub(r"<title>[^<]*</title>", "<title>%s | Selectum</title>" % titre, t, count=1)
                t = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + titre + " | Selectum" + m.group(2), t, count=1)
                t = re.sub(r"(<h1[^>]*>).*?(</h1>)", lambda m: m.group(1) + titre + m.group(2), t, count=1, flags=re.S)
        elif re.search(r"[Bb]lank\b", t) and "lank" in re.sub(r'target="_blank"', "", t):
            t1 = sans_blank(t)
            if f == "guides.html" and t1 != t:
                t1 = re.sub(r'(id="compte-pro-ind-pendants">[^<]*<span[^>]*>\()(\d+)(\))', lambda m: m.group(1) + str(len(re.findall(r'class="hub-item"', t1[m.end():t1.index("</section>", m.end())]))) + m.group(3), t1, count=1)
            if t1 != t: st["blank_ailleurs"] += 1; t = t1
        if "meilleur-compte-pro" in t:
            t1 = sans_doublon(t)
            if t1 != t: st["doublon"] += 1; t = t1
        if t != t0:
            open(f, "w", encoding="utf-8").write(t)

    if os.path.exists(DOUBLON): os.remove(DOUBLON)
    r = open("_redirects", encoding="utf-8").read()
    if "/comparatifs/meilleur-compte-pro.html " not in r:
        r = r.rstrip("\n") + "\n/comparatifs/meilleur-compte-pro.html  %s 301\n/comparatifs/meilleur-compte-pro  %s 301\n" % (COMP, COMP)
    r = re.sub(r"(?m)^/go/blank\s+\S+ 302$", "/go/blank              %s 302" % COMP, r)
    r = re.sub(r"(?m)^/go/keobiz\s+\S+ 302$", lambda m: "/go/keobiz             %s 302" % KEOBIZ, r)
    open("_redirects", "w", encoding="utf-8").write(r)
    s = open("sitemap.xml", encoding="utf-8").read()
    for p in ["comparatifs/meilleur-compte-pro"] + [f[:-5] for f in BLANK]:
        s = re.sub(r"\s*<url>\s*<loc>https://selectum\.fr/%s(?:\.html)?</loc>.*?</url>" % re.escape(p), "", s, flags=re.S)
    open("sitemap.xml", "w", encoding="utf-8").write(s)
    print(st)


if __name__ == "__main__":
    main()
