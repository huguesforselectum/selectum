#!/usr/bin/env python3
"""Corrections du 24/12/2026, 2e lot (idempotent, depuis la racine du repo).

A. Douze avis au gabarit « présentation et alternatives » renvoyaient vers le comparatif CRM, qui n'est pas leur
   catégorie : fil d'Ariane, liens du texte et puces renvoient vers le comparatif de leur catégorie quand la marque
   y figure, sinon vers la liste des comparatifs. Le lien « CRM / SaaS B2B » du menu n'est pas touché.
B. Orange Bank (fermée) : dernière carte restante, dans actualites/banque-en-ligne.html.
"""
import re

HEB = ("/comparatifs/hebergement-web.html", "Hébergement web", "comparatif des hébergeurs web", "Comparatif des hébergeurs web")
TOUS = ("/autres-comparatifs.html", "Comparatifs", "liste de comparatifs", "Tous nos comparatifs")
CAT = {"amen": HEB, "gandi": HEB, "lws": HEB, "planethoster": HEB,
       "legalplace": ("/comparatifs/domiciliation.html", "Domiciliation d'entreprise", "comparatif des sociétés de domiciliation", "Comparatif des sociétés de domiciliation"),
       "gocardless": ("/comparatifs/facturation.html", "Facturation", "comparatif des logiciels de facturation", "Comparatif des logiciels de facturation"),
       "bankin": TOUS, "linxo": TOUS, "malt": TOUS, "comeup": TOUS, "systemeio": TOUS, "captain-contrat": TOUS}
CRM = "/comparatifs/logiciels-crm.html"
MENU = '<a href="%s">CRM / SaaS B2B</a>' % CRM


def main():
    n = 0
    for slug, (url, fil, texte, puce) in CAT.items():
        f = "avis/%s.html" % slug; t = open(f, encoding="utf-8").read(); t0 = t
        t = t.replace(MENU, "\x00MENU\x00")
        t = re.sub(r'<a href="%s"( style="[^"]*")>Logiciel / saas pro</a>' % re.escape(CRM), lambda m: '<a href="%s"%s>%s</a>' % (url, m.group(1), fil), t)
        t = t.replace('<a href="%s">comparatifs logiciels pro</a>' % CRM, '<a href="%s">%s</a>' % (url, texte))
        t = t.replace("dans notre comparatifs logiciels pro.", "dans notre %s." % texte)
        t = t.replace('<a href="%s" class="rel-chip">Comparatifs logiciels pro →</a>' % CRM, '<a href="%s" class="rel-chip">%s →</a>' % (url, puce))
        t = t.replace('<a href="%s" class="rel-chip">Meilleur Logiciel CRM →</a>' % CRM, "")
        t = t.replace("\x00MENU\x00", MENU)
        if t != t0: open(f, "w", encoding="utf-8").write(t); n += 1
    f = "actualites/banque-en-ligne.html"; t = open(f, encoding="utf-8").read()
    t2 = re.sub(r'<div class="actu-item">\s*<div class="actu-logo"><img[^>]*logos/orangebank\.png[^>]*></div>\s*<div class="actu-body">.*?</div></div>\s*(?:<a href="/go/orangebank"[^>]*>[^<]*</a>\s*)?</div>', "", t, flags=re.S)
    if t2 != t: open(f, "w", encoding="utf-8").write(t2)
    print("avis rangés : %d · Orange Bank : %s" % (n, "carte retirée" if t2 != t else "rien à retirer"))


if __name__ == "__main__":
    main()
