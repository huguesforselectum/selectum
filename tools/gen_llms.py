#!/usr/bin/env python3
"""Régénère llms.txt à partir des pages réelles (titre et description lus dans chaque page). Idempotent.

    python3 tools/gen_llms.py      (depuis la racine du repo)

Les sections et leur contenu sont définis ci-dessous ; une page absente du dépôt est ignorée.
"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tpe_metiers_data as D

SECTIONS = [
 ("Comparatifs professionnels", ["comparatifs/terminaux-paiement.html", "comparatifs/comptes-pro.html", "comparatifs/logiciel-paie.html", "comparatifs/facturation.html", "comparatifs/domiciliation.html", "comparatifs/logiciels-comptabilite.html"]),
 ("Comptes pro : prix, fonctionnalités et statuts", ["comparatifs/compte-pro-moins-cher.html", "guides/compte-pro-gratuit.html", "comparatifs/compte-pro-auto-entrepreneur.html", "comparatifs/compte-pro-sasu.html", "comparatifs/compte-pro-sas.html",
     "comparatifs/banque-pro-en-ligne.html", "avis/vivid-business.html", "comparatifs/qonto-vs-vivid-business.html", "comparatifs/qonto-vs-shine.html", "comparatifs/qonto-vs-finom.html", "avis/qonto.html", "avis/shine.html", "avis/finom.html"]),
 ("Terminaux de paiement par métier", ["comparatifs/meilleur-tpe-%s.html" % s for s in D.M] + ["comparatifs/tpe-sans-abonnement.html", "comparatifs/meilleur-tpe-pas-cher.html", "comparatifs/meilleur-tpe-mobile.html"]),
 ("Outils et données chiffrées", ["outils/calculateur-cout-tpe.html", "outils/cout-banque-pro-12-mois.html", "outils/barometre-frais-comptes-pro.html", "outils/simulateur-frais-crypto.html", "outils/calculateur-hebergement-3-ans.html"]),
 ("Guides", ["guides/questions-compte-pro.html", "guides/compte-pro-avec-terminal-de-paiement.html", "guides/qonto-quelle-formule.html", "guides/frais-qonto.html"]),
 ("Autres comparatifs", ["comparatifs/banque-en-ligne.html", "comparatifs/crypto.html", "comparatifs/trading-bourse.html", "comparatifs/vpn.html", "comparatifs/hebergement-web.html", "comparatifs/logiciels-crm.html", "comparatifs/mutuelle-sante.html", "comparatifs/assurance-auto.html"]),
 ("À propos", ["methodologie.html", "a-propos.html", "autres-comparatifs.html"]),
]
INTRO = ("# Selectum\n\n> Selectum (selectum.fr) est un comparateur français de services pour les professionnels et les particuliers : terminaux de paiement, comptes pro, logiciels de paie, facturation, domiciliation, banque, assurance. "
         "Les tarifs sont relevés sur les grilles officielles des éditeurs, datés, et les coûts sont simulés par profil d'usage.\n\n"
         "Les pages sont en HTML statique : tableaux de prix, simulations et questions-réponses sont lisibles sans JavaScript. Chaque comparatif donne une réponse directe en tête de page, un classement noté, les prix par formule et le coût calculé selon le volume.\n")


def ligne(f):
    if not os.path.exists(f): return None
    t = open(f, encoding="utf-8").read(6000)
    ti = re.search(r"<title>(.*?)</title>", t, re.S); de = re.search(r'<meta name="description" content="([^"]*)"', t)
    titre = html.unescape(ti.group(1)).replace(" | Selectum", "").strip() if ti else f
    return "- [%s](https://selectum.fr/%s)%s" % (titre, f, ": " + html.unescape(de.group(1)).strip() if de else "")


if __name__ == "__main__":
    out = [INTRO]; n = 0
    for nom, pages in SECTIONS:
        ls = [x for x in (ligne(f) for f in pages) if x]; n += len(ls)
        if ls: out.append("## %s\n\n%s\n" % (nom, "\n".join(ls)))
    out.append("## Index complet\n\n- [Plan du site (XML)](https://selectum.fr/sitemap.xml)\n")
    open("llms.txt", "w", encoding="utf-8").write("\n".join(out))
    print("llms.txt : %d pages" % n)
