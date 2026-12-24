#!/usr/bin/env python3
"""Domiciliation : logos sur les cartes du classement (demande de Hugues, 24/12/2026). Idempotent.

Les cartes de comparatifs/domiciliation.html n'avaient pas de bloc logo. Logos repris des sites officiels le 24/12/2026
(Digidom, SeDomicilier, Kandbaz : logo du site ; Les Tricolores : emblème du site et nom en lettres foncées, le site
l'affichant en blanc sur fond de couleur ; LegalPlace : logo déjà présent dans assets/logos).
"""
import glob, re

LOGOS = {"Digidom": "digidom.png", "Les Tricolores": "les-tricolores.png", "SeDomicilier": "sedomicilier.png", "LegalPlace": "legalplace.png", "Kandbaz": "kandbaz.png"}


def page(t):
    def carte(m):
        c = m.group(0)
        nom = re.search(r'class="(?:offer-name|tp-name)">([^<]+)', c)
        if not nom or nom.group(1).strip() not in LOGOS or re.search(r'class="(?:offer-logo|tp-logo)', c): return c
        n = nom.group(1).strip()
        bloc = '<div class="offer-logo brand"><img width="104" height="60" src="/assets/logos/%s" alt="%s" loading="lazy" style="object-fit:contain;"></div>' % (LOGOS[n], n)
        return re.sub(r'(<div class="(?:offer-rank|tp-rank)">\d+</div>)(\s*)', lambda x: x.group(1) + x.group(2) + bloc + x.group(2), c, count=1)
    return re.sub(r'<div class="offer-card[^"]*">.*?(?=<div class="offer-card|</div>\s*<p class="rank-note|<h2)', carte, t, flags=re.S)


if __name__ == "__main__":
    n = 0
    for f in sorted(glob.glob("comparatifs/*.html")):
        t = open(f, encoding="utf-8").read()
        if "domiciliation" not in f and "Digidom" not in t: continue
        t2 = page(t)
        if t2 != t: open(f, "w", encoding="utf-8").write(t2); n += 1; print("logos ajoutés :", f)
    print("%d page(s)" % n)
