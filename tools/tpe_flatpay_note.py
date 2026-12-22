#!/usr/bin/env python3
"""Flatpay : la note baisse de 0,4 point partout où elle est affichée (décision de Hugues, 22/12/2026). Idempotent.

    python3 tools/tpe_flatpay_note.py      (depuis la racine du repo, avant tools/gen_tpe_metiers.py)

Motif : engagement de 36 mois, redevance de 50 € HT par mois sous 1 300 € encaissés et coût de sortie, qui
n'entraient pas dans la note. Classement général : 8,4 -> 8,0. Pages d'angle où Flatpay avait 9,2 : 8,8.
Fiche avis : 8,3 -> 8,0, avec un quatrième critère « Engagement et conditions » à 6,0 (moyenne des quatre : 8,0).
L'ordre des classements n'est pas modifié. Les pages métier reprennent la note du comparatif principal.
"""
import glob, re

NOUV = {"8,4": "8,0", "9,2": "8,8"}
ANC = "|".join(NOUV)
REGLES = [
    re.compile(r'(class="(?:offer-name|tp-name)">\s*Flatpay[^<]*</div>(?:(?!class="(?:offer-name|tp-name)").){0,2500}?class="(?:tp-score|offer-score-mini)"><b>)(%s)(</b>)' % ANC, re.S),
    re.compile(r'(<td><strong>Flatpay</strong></td>(?:<td>[^<]*</td>){0,2}<td>)(%s)(/10</td>)' % ANC),
    re.compile(r'(Flatpay \()(%s)(/10\))' % ANC),
    re.compile(r'(<h[23]>Flatpay</h[23]>(?:(?!<h[23]>).){0,500}?Note Selectum : )(%s)(/10)' % ANC, re.S),
    re.compile(r'(<h2>Flatpay(?: <span class="best-badge">[^<]*</span>)?</h2>\s*<div class="tp-score"[^>]*><b>)(%s)(</b>)' % ANC),
]


def page(t):
    for r in REGLES:
        t = r.sub(lambda m: m.group(1) + NOUV[m.group(2)] + m.group(3), t)
    return t


def avis():
    f = "avis/flatpay.html"; t = open(f, encoding="utf-8").read()
    t = t.replace("Note 8,3/10.", "Note 8,0/10.").replace('"ratingValue": "8.3"', '"ratingValue": "8.0"')
    t = t.replace('<div class="big-score">8.3<span>/10</span>', '<div class="big-score">8.0<span>/10</span>').replace('<div class="num">8,3</div>', '<div class="num">8,0</div>')
    barre = '<div class="rating-bar"><div class="label">Engagement et conditions</div><div class="track"><div class="fill" style="width:60%"></div></div><div class="val">6.0</div></div>'
    if "Engagement et conditions" not in t:
        ancre = '<div class="val">8.2</div></div>'
        assert t.count(ancre) == 1
        t = t.replace(ancre, ancre + barre, 1)
        t = t.replace('</div>\n      <h2 id="offre">', '</div>\n      <p style="color:var(--gray-600);font-size:.9rem;">Engagement et conditions : contrat de 36 mois, redevance de 50 € HT par mois et par terminal sous 1 300 € encaissés, sortie anticipée facturée 50 € HT par mois restant. Détail dans notre guide <a href="/guides/flatpay-engagement-resiliation.html">Flatpay : engagement et résiliation</a>.</p>\n      <h2 id="offre">', 1)
    open(f, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    n = 0
    for f in sorted(glob.glob("comparatifs/*.html") + glob.glob("lp/*.html") + glob.glob("guides/*.html")):
        t = open(f, encoding="utf-8").read(); t2 = page(t)
        if t2 != t: open(f, "w", encoding="utf-8").write(t2); n += 1
    avis()
    print("note Flatpay : %d pages modifiées, plus la fiche avis" % n)
