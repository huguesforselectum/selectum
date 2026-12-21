#!/usr/bin/env python3
"""Tarifs TPE : source unique des calculs de coût (pages métier + comparatif principal).

Les taux ci-dessous sont ceux du tableau de comparatifs/terminaux-paiement.html
(grilles officielles vérifiées le 16/12/2026, Qonto le 18/12/2026). verifier() contrôle que la
page principale affiche toujours ces valeurs : si un tarif change, on corrige les deux endroits.
Hypothèse de tous les calculs : cartes de particuliers de l'Espace économique européen, en présentiel,
hors achat du terminal. Rien n'est estimé : coût = commission x encaissements + abonnement.
"""
DATE_TARIFS = "16 décembre 2026"
DATE_FONCTIONS = "21 décembre 2026"
DATE_MAJ = "21 décembre 2026"

# (nom affiché, formules [(libellé, taux %, abonnement €/mois)], terminal dès, lien /go/)
ACTEURS = [
    {"n": "SumUp", "go": "/go/sumup", "plans": [("sans abonnement", 1.75, 0), ("Plus", 0.89, 19), ("Max", 0.69, 49)], "materiel": "34 € (Solo Lite) · 0 € avec Tap to Pay"},
    {"n": "Qonto", "go": "/go/qonto-tpe", "plans": [("terminal + compte pro", 0.7, 9)], "materiel": "99 € (Pocket)", "compte": True},
    {"n": "PayPal Zettle", "go": "/go/zettle", "plans": [("taux unique", 1.75, 0)], "materiel": "29 € (lecteur)"},
    {"n": "myPOS", "go": "/go/mypos", "plans": [("One", 1.69, 0), ("Plus", 0.89, 19), ("Pro", 0.79, 39)], "materiel": "Sur devis"},
    {"n": "Flatpay", "go": "/go/flatpay", "plans": [("taux maximum", 1.29, 0)], "materiel": "0 € au démarrage", "minimum": 1300, "redevance": 50},
    {"n": "Square", "go": "/go/square", "plans": [("taux unique", 1.65, 0)], "materiel": "19 € (Reader)"},
]
QONTO_AUTRES_CARTES = 2.6   # cartes professionnelles et hors Union européenne
PLAFOND_SIMU = 20000        # au-delà, Qonto passe à 0,5 % : non simulé

# Ce que la page principale doit contenir pour que ces taux soient à jour
ATTENDU = ["1,75 % sans abo · 0,89 % (Plus 19 €/mois) · 0,69 % (Max 49 €/mois)", "0,7 % cartes UE", "dès 9 €/mois HT",
           "1,75 % (taux unique)", "1,69 % (One) · 0,89 % (Plus 19 €/mois) · 0,79 % (Pro 39 €/mois)", "max 1,29 %",
           "1,65 % (+1,5 % cartes hors France)", "2,6 % hors-UE", "1 300 €/mois"]

# Fonctions vérifiées sur les pages officielles le 21/12/2026 (None = non vérifié : on l'écrit tel quel)
FONCTIONS = {
    "SumUp": {"tr": "Oui, via Conecs (agrément CNTR requis)", "tip": "Oui", "mob": "Solo : 4G et Wi-Fi intégrés, mode hors ligne · Solo Lite : via le téléphone",
              "bref": {"base": "sans compte pro, abonnement facultatif", "tr": "titres-restaurant via Conecs", "tip": "pourboire à l'écran", "mob": "4G intégrée sur le Solo"}},
    "Qonto": {"tr": "Oui : Swile et Conecs (agrément CNTR requis)", "tip": "Oui", "mob": "Pocket : 3G/4G et Wi-Fi intégrés",
              "bref": {"base": "compte pro Qonto requis (dès 9 € HT par mois)", "tr": "titres-restaurant Swile et Conecs", "tip": "pourboire", "mob": "3G/4G sur le terminal Pocket"}},
    "PayPal Zettle": {"tr": "Réseau Conecs non indiqué par PayPal", "tip": "À vérifier auprès de PayPal", "mob": "Lecteur relié au téléphone",
              "bref": {"base": "taux unique de 1,75 %, versement sur le compte PayPal", "mob": "lecteur relié au téléphone"}},
    "myPOS": {"tr": "Oui, via Conecs (identifiant Conecs requis)", "tip": "Oui", "mob": "Carte SIM 4G gratuite",
              "bref": {"base": "versement instantané", "tr": "titres-restaurant via Conecs", "tip": "pourboire", "mob": "carte SIM 4G gratuite"}},
    "Flatpay": {"tr": "Oui, avec un identifiant Conecs", "tip": "À vérifier auprès de Flatpay", "mob": "À vérifier auprès de Flatpay",
              "bref": {"base": "même taux pour toutes les cartes, minimum de 1 300 € encaissés par mois", "tr": "titres-restaurant avec identifiant Conecs"}},
    "Square": {"tr": "Certaines cartes ; pas les cartes co-badgées Conecs et CB", "tip": "Oui", "mob": "Reader relié au téléphone", "bref": {"base": "taux unique de 1,65 %"}},
}
ENTETES = {"tr": "Cartes titres-restaurant", "tip": "Pourboire à l'écran", "mob": "Connexion en déplacement"}

SOURCES = {
    "tr": [("SumUp, partenariat Conecs", "https://www.sumup.com/fr-fr/press/partenariat-sumup-conecs/"),
           ("myPOS, titres-restaurant", "https://www.mypos.com/fr-fr/moyens-de-paiement/titres-restaurant"),
           ("Qonto, cartes titres-restaurant sur les terminaux", "https://support-fr.qonto.com/hc/en-us/articles/47426413232273-How-does-meal-voucher-acceptance-work-on-Qonto-card-readers"),
           ("Square, titres-restaurant", "https://squareup.com/help/fr/fr/article/7631-get-started-with-ticket-restaurant"),
           ("Flatpay, cartes déjeuner", "https://help.flatpay.com/en/support/solutions/articles/201000124102-lunch-cards-on-your-terminal-france-only-")],
    "tip": [("Qonto, encaissement en magasin", "https://qonto.com/fr/get-paid/retail"),
            ("SumUp Solo", "https://www.sumup.com/fr-fr/solo-terminal-de-paiement/"),
            ("myPOS, restauration", "https://www.mypos.com/fr-fr/industries/alimentation-et-boissons-tpe"),
            ("Square, pourboires", "https://squareup.com/help/fr/fr/article/8375-settle-payments-and-manage-tips")],
    "mob": [("SumUp Solo", "https://www.sumup.com/fr-fr/solo-terminal-de-paiement/"),
            ("Qonto, commander un terminal", "https://support-fr.qonto.com/hc/en-us/articles/35438211302417"),
            ("myPOS, restauration", "https://www.mypos.com/fr-fr/industries/alimentation-et-boissons-tpe")],
    "taxi": [("DGCCRF, fiche pratique taxi", "https://www.economie.gouv.fr/dgccrf/Publications/Vie-Pratique/Fiches-pratiques/taxi")],
    "asso": [("SumUp, organisations associatives", "https://www.sumup.com/fr-fr/type-d-entreprise/organisations-associatives/")],
}


def _groupe(n):
    s = str(int(n)); out = ""
    while len(s) > 3:
        out = "\u202f" + s[-3:] + out; s = s[:-3]
    return s + out


def eur(x, dec=2):
    x = round(x + 1e-9, dec)
    ent = _groupe(abs(x))
    d = ("%.*f" % (dec, abs(x) - int(abs(x))))[2:] if dec else ""
    return ("-" if x < 0 else "") + ent + ("," + d if dec else "") + " €"


def entier(x):
    return _groupe(round(x))


def pct(t):
    return ("%g" % t).replace(".", ",") + " %"


def cout(a, v):
    """(libellé de la formule la plus avantageuse, taux, abonnement, coût mensuel, hors_conditions)."""
    lab, taux, abo = min(a["plans"], key=lambda p: (v * p[1] / 100 + p[2], p[2]))
    c = v * taux / 100 + abo
    hors = bool(a.get("minimum") and v < a["minimum"])
    if hors:
        c += a["redevance"]
    return lab, taux, abo, round(c + 1e-9, 2), hors


def simulation(v):
    """Liste triée dans l'ordre d'ACTEURS : dict par acteur."""
    out = []
    for a in ACTEURS:
        lab, taux, abo, c, hors = cout(a, v)
        out.append({"n": a["n"], "f": lab, "taux": taux, "abo": abo, "c": c, "hors": hors, "compte": bool(a.get("compte")), "materiel": a["materiel"], "go": a["go"]})
    return out


def moins_chers(v, sans_compte=False):
    """Acteurs les moins chers (ex aequo possibles), hors acteurs dont les conditions ne sont pas remplies."""
    s = [r for r in simulation(v) if not r["hors"] and not (sans_compte and r["compte"])]
    m = min(r["c"] for r in s)
    return [r for r in s if abs(r["c"] - m) < 0.005]


def libelle(rs):
    """« SumUp (Plus) et myPOS (Plus), à égalité » ou « Qonto »."""
    def un(r):
        return r["n"] if len(next(a for a in ACTEURS if a["n"] == r["n"])["plans"]) == 1 else "%s (%s)" % (r["n"], r["f"])
    return un(rs[0]) if len(rs) == 1 else " et ".join(un(r) for r in rs) + ", à égalité"


def seuil(p1, p2):
    """Encaissement mensuel à partir duquel la formule p2 (abonnement plus élevé, taux plus bas) devient moins chère que p1."""
    return (p2[2] - p1[2]) / ((p1[1] - p2[1]) / 100)


def verifier(html_principale):
    manque = [x for x in ATTENDU if x not in html_principale]
    if manque:
        raise SystemExit("Tarifs de tools/tpe_tarifs.py à revoir : la page principale n'affiche plus " + " | ".join(manque))
