#!/usr/bin/env python3
"""Ligne de confiance sous le titre de 18 comparatifs (20/12/2026), à la place de l'ancien encart
« 4.x/5 — N avis » qui n'avait pas de source. Tout ce qu'elle affiche se vérifie sur la page :
nombre d'offres du tableau, date de relevé indiquée dans le titre du tableau (pages avec section Sources),
lien vers la méthodologie. Idempotent. À lancer depuis la racine du repo."""
import re
PAGES = ("formation courtage-immobilier transfert-argent assurance-emprunteur banque-en-ligne credit-conso "
         "rachat-credit epargne-pilotee cartes-famille box-abonnement change-multidevises facturation per-retraite "
         "trading-bourse comptes-pro assurance-vie terminaux-paiement assurance-auto").split()
LIEN = '<a href="/methodologie.html" style="color:#fff;text-decoration:underline;">Notre méthode de notation</a>'
n = 0
for p in PAGES:
    f = "comparatifs/%s.html" % p
    t = open(f, encoding="utf-8").read()
    t = re.sub(r'\s*<p class="trust-line" data-confiance="1".*?</p>', '', t, flags=re.S)
    cartes = len(re.findall(r'<div class="offer-card[ "]', t))
    m = re.search(r'id="tableau".*?<tbody>(.*?)</tbody>', t, re.S)
    lignes = len(re.findall(r'<tr', m.group(1))) if m else 0
    nb = max(cartes, lignes)
    mot = "solutions" if p == "terminaux-paiement" else "offres"
    morceaux = []
    if nb >= 3:
        morceaux.append("%d %s comparées" % (nb, mot))
    d = re.search(r'<h2 id="tableau">[^<]*\(vérifié le ([^)]+)\)</h2>', t)
    if d and re.search(r'id="sources"', t):
        morceaux.append("Tarifs relevés sur les grilles officielles le %s" % d.group(1))
    else:
        morceaux.append("Offres notées sur 10 selon une grille publique")
    morceaux.append(LIEN)
    ligne = ('\n    <p class="trust-line" data-confiance="1" style="margin:14px 0 0;color:rgba(255,255,255,.75);font-size:.875rem;">✔ '
             + " · ".join(morceaux) + "</p>")
    i = t.index("</h1>") + len("</h1>")
    t = t[:i] + ligne + t[i:]
    open(f, "w", encoding="utf-8").write(t); n += 1
    print(p, "->", re.sub(r"<[^>]+>", "", ligne).strip())
print(n, "pages")
