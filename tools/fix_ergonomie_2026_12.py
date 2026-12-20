#!/usr/bin/env python3
"""Correctifs d'ergonomie (19/12/2026), à lancer depuis la racine du repo.

1. Menu : remplace les <nav class="nav"></nav> vides par le menu complet du site.
2. Ajoute assets/site.js (menu mobile, FAQ) aux pages qui ne le chargent pas.
3. Corrige les doubles points (« partout.. Pour ») laissés par les générateurs.
Idempotent : relancer le script ne change rien de plus.
"""
import glob, re, sys

SKIP_PREFIX = ("prospection/", "node_modules/", "lp/")
CANON = "comparatifs/terminaux-paiement.html"

def canonical_nav():
    t = open(CANON, encoding="utf-8").read()
    m = re.search(r'<nav class="nav">.*?</nav>', t, re.S)
    nav = m.group(0)
    assert 'nav-item' in nav, "menu canonique introuvable"
    return nav

def main():
    nav = canonical_nav()
    stats = {"nav": 0, "js": 0, "dots": 0}
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(SKIP_PREFIX) or f.startswith("google"):
            continue
        t = open(f, encoding="utf-8").read()
        t0 = t
        if '<nav class="nav"></nav>' in t:
            t = t.replace('<nav class="nav"></nav>', nav, 1)
            stats["nav"] += 1
        if "site.js" not in t and "</body>" in t and 'class="header' in t:
            t = t.replace("</body>", '<script src="/assets/site.js" defer></script>\n</body>', 1)
            stats["js"] += 1
        t, n = re.subn(r'(?<=[^\s.])\.\.(?=\s|<)(?!\.)', '.', t)
        # ne touche pas aux "..." (le lookbehind exclut un point avant, le lookahead un point après)
        stats["dots"] += 1 if n else 0
        if t != t0:
            open(f, "w", encoding="utf-8").write(t)
    print(stats)

if __name__ == "__main__" and "--textes" not in sys.argv:
    main()

FEM = {"application","assurance","assurance-vie","banque","box","carte","eSIM","gestion","mutuelle","plateforme","solution"}
MASC = {"PER","VPN","compte","courtier","crédit","forfait","fournisseur","hébergeur","kit","logiciel","organisme","service","terminal"}

def _article(m):
    w = m.group(1)
    art = "une" if w in FEM else "un" if w in MASC else None
    return m.group(0) if not art else "Comment choisir %s %s" % (art, w)

def textes():
    """Retouches de textes visibles (19/12/2026)."""
    n = 0
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(SKIP_PREFIX[:2]):
            continue
        t = open(f, encoding="utf-8").read(); t0 = t
        t = t.replace(' (<code>rel="sponsored nofollow"</code>)', '')
        t = re.sub(r'>([^<]*?)\bMypos\b', lambda m: '>' + m.group(1) + 'myPOS', t)
        t = re.sub(r'Comment choisir (\S+)', _article, t)
        if t != t0:
            open(f, "w", encoding="utf-8").write(t); n += 1
    print("textes:", n)

if __name__ == "__main__" and "--textes" in sys.argv:
    textes()
