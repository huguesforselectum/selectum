#!/usr/bin/env python3
"""Correctifs de la liste « à traiter » (20/12/2026), à lancer depuis la racine du repo.
Idempotent : relancer le script ne change rien de plus.

1. Encart étoiles « 4.x/5 — N avis » sans source retiré de l'en-tête des comparatifs.
2. Millésime 2026 -> 2027 dans les titres, descriptions, H1, données structurées et textes de liens
   (jamais dans une date : « 11 juin 2026 », « 2026-06-11 » restent tels quels).
3. Bandeau « article archivé » sur les actualités « Promotions … juin 2026 ».
4. Deuxième bloc « Questions fréquentes » des comparatifs renommé.
5. Orange Bank (fermée) : bandeau + noindex sur ses pages, retirée des classements.
6. Luko -> Luko by Allianz Direct (nom commercial depuis 2024).
7. Retouches ponctuelles : Linxea Avenir 2+, date du comparatif TPE, égalité dans le calculateur TPE.
"""
import glob, re, os

MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre",
        "novembre","décembre","janv.","févr.","avr.","juil.","sept.","oct.","nov.","déc."]
GUARD = "".join("(?<!%s )" % re.escape(m) for m in MOIS) + r"(?<![\d/\-])(?<!Baromètre )(?<!Classement )"
YEAR = re.compile(GUARD + r"2026(?![\d\-/])")
def yr(s): return YEAR.sub("2027", s)

YEAR_DIRS = ("avis/","code-promo/","parrainage/","guides/","guide-achat/","outils/","comparatifs/")
YEAR_ROOT_SKIP = {"etudes.html","actualites.html","mentions-legales.html","politique-confidentialite.html"}

def fix_year(t):
    t = re.sub(r"(<title>)(.*?)(</title>)", lambda m: m.group(1)+yr(m.group(2))+m.group(3), t, flags=re.S)
    t = re.sub(r'(<meta (?:name|property)="(?:description|og:title|og:description|twitter:title|twitter:description)" content=")([^"]*)(")',
               lambda m: m.group(1)+yr(m.group(2))+m.group(3), t)
    t = re.sub(r"(<h1[^>]*>)(.*?)(</h1>)", lambda m: m.group(1)+yr(m.group(2))+m.group(3), t, flags=re.S)
    def ld(m):
        return re.sub(r'("(?:name|headline|description)": ")((?:[^"\\]|\\.)*)(")',
                      lambda k: k.group(1)+yr(k.group(2))+k.group(3), m.group(0))
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', ld, t, flags=re.S)
    def a(m):
        if "/etudes/" in m.group(1) or "/actualites/" in m.group(1): return m.group(0)
        return m.group(1)+yr(m.group(2))+m.group(3)
    t = re.sub(r"(<a\b[^>]*>)([^<]*2026[^<]*)(</a>)", a, t)
    return t

HERO = re.compile(r'\s*<div style="display:flex;align-items:center;gap:16px;margin-top:16px;flex-wrap:wrap;">\s*'
                  r'<div class="stars" style="font-size:16px;">(?:<span class="star">★</span>){5}</div>\s*'
                  r'<span style="color:rgba\(255,255,255,\.7\);font-size:\.875rem;">\d[.,]\d/5 — [^<]+ avis</span>\s*</div>')

ARCHIVE = ('<div class="highlight-box" data-archive="juin-2026"><p>📁 <strong>Article archivé.</strong> '
           'Ces offres datent de juin 2026 : elles ont pu changer ou expirer. Vérifiez les conditions en cours '
           'sur le site de chaque marque, ou consultez nos <a href="/code-promo.html">offres vérifiées du moment</a>.</p></div>')

OB_PAGES = ["avis/orangebank.html","code-promo/orangebank.html","parrainage/orangebank.html","guides/orangebank.html",
            "comparatifs/boursobank-vs-orangebank.html","comparatifs/fortuneo-vs-orangebank.html",
            "comparatifs/hellobank-vs-orangebank.html","comparatifs/monabanq-vs-orangebank.html"]
OB_BANNER = ('<div class="highlight-box" data-closed="orangebank" style="border-left-color:#d97706;"><p>⚠️ <strong>Orange Bank a cessé son activité en France.</strong> '
             'La banque a fermé et ses clients ont été orientés vers Hello bank! en 2024 : il n\'est plus possible d\'y ouvrir un compte. '
             'Cette page est conservée à titre d\'archive. Voir notre <a href="/comparatifs/banque-en-ligne.html">comparatif des banques en ligne</a>.</p></div>')

def text_nodes(t, fn):
    parts = re.split(r"(<[^>]+>)", t)
    return "".join(p if p.startswith("<") else fn(p) for p in parts)

def main():
    st = dict(hero=0, annee=0, archive=0, faq=0, orangebank=0, luko=0, divers=0)
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/","node_modules/","youtube/","lp/")) or f.startswith("google"):
            continue
        t = open(f, encoding="utf-8").read(); t0 = t

        if f.startswith("comparatifs/"):
            t, n = HERO.subn("", t); st["hero"] += n
            if t.count("<h2>❓ Questions fréquentes</h2>") >= 2:
                i = t.find("<h2>❓ Questions fréquentes</h2>")
                j = t.find("<h2>❓ Questions fréquentes</h2>", i + 1)
                t = t[:j] + "<h2>❓ Bien choisir : vos questions</h2>" + t[j+len("<h2>❓ Questions fréquentes</h2>"):]
                st["faq"] += 1

        if f.startswith(YEAR_DIRS) or ("/" not in f and f not in YEAR_ROOT_SKIP):
            t1 = fix_year(t)
            if t1 != t: st["annee"] += 1; t = t1

        if f.startswith("actualites/") and re.search(r"<title>[^<]*juin 2026", t) and 'data-archive="juin-2026"' not in t:
            t, n = re.subn(r'(<div class="article-body"[^>]*>)', lambda m: m.group(1) + ARCHIVE, t, count=1)
            st["archive"] += n

        if f in OB_PAGES and 'data-closed="orangebank"' not in t:
            t = re.sub(r'(<(?:main|div) class="article-body"[^>]*>)', lambda m: m.group(1) + OB_BANNER, t, count=1)
            t = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, follow">', t, count=1)
            t = re.sub(r'<h2 id="teste">.*?(?=<h2 id="cas-usage">)', '', t, flags=re.S)
            st["orangebank"] += 1
        if f not in OB_PAGES and "Orange Bank" in t and f.startswith("comparatifs/"):
            t1 = re.sub(r'<div class="offer-card">(?:(?!<div class="offer-card">).)*?/go/orangebank[^<]*>[^<]*</a>(?:<a class="card-bonus"[^>]*>[^<]*</a>)?</div>\s*</div>', '', t, flags=re.S)
            t1 = re.sub(r'<tr><td><strong>\d</strong></td><td><strong>Orange Bank</strong></td>.*?</tr>', '', t1, flags=re.S)
            t1 = re.sub(r'<tr>\s*<td><div class="brand-cell"><img src="/assets/logos/orangebank\.png".*?</tr>\s*', '', t1, flags=re.S)
            t1 = re.sub(r', \{"@type": "ListItem", "position": \d, "name": "Orange Bank"[^}]*\}', '', t1)
            t1 = t1.replace(", Monabanq, Orange Bank.", " et Monabanq.")
            if t1 != t: st["orangebank"] += 1; t = t1

        if "Luko" in t:
            t1 = text_nodes(t, lambda p: re.sub(r"\bLuko\b(?! by Allianz)", "Luko by Allianz Direct", p))
            if t1 != t: st["luko"] += 1; t = t1

        if f == "avis/linxea.html":
            t = re.sub(r"Avenir 2(?![+\d])", "Avenir 2+", t)
        if f == "comparatifs/terminaux-paiement.html":
            t = t.replace("vérifiés le <strong>9 décembre 2026</strong>", "vérifiés le <strong>16 décembre 2026</strong>")
        if f == "outils/calculateur-cout-tpe.html" and "sont à égalité" not in t:
            tie = (' if(s&&Math.abs(s.total-b.total)<0.005){var ex=res.filter(function(r){return Math.abs(r.total-b.total)<0.005;})'
                   '.map(function(r){return r.n;});document.getElementById("verdict").innerHTML=\'💡 Pour <strong>\'+fmt(ca)+\'</strong> de CA carte mensuel, <strong>\''
                   '+ex.join(\'</strong> et <strong>\')+\'</strong> sont à égalité : <strong>\'+fmt(b.total)+\'/mois</strong>. Hors achat du matériel.\';}\n')
            t = t.replace(" // Détail par formule", tie + " // Détail par formule", 1)
        if t != t0:
            if f in ("avis/linxea.html","comparatifs/terminaux-paiement.html","outils/calculateur-cout-tpe.html"): st["divers"] += 1
            open(f, "w", encoding="utf-8").write(t)
    print(st)

if __name__ == "__main__":
    main()
