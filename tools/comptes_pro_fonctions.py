#!/usr/bin/env python3
"""Comptes pro : fonctionnalités, formules gratuites, coût le plus bas, avis et duel Vivid Business (22/12/2026).

    python3 tools/comptes_pro_fonctions.py      (depuis la racine du repo ; idempotent)

- comparatifs/comptes-pro.html : section « Quel compte pro pour quelle fonctionnalité ? » (tableau 11 comptes x 10
  fonctions + réponses directes), ajoutée aussi aux données FAQ ;
- guides/compte-pro-gratuit.html (refait), comparatifs/compte-pro-moins-cher.html (nouveau) ;
- avis/vivid-business.html et comparatifs/qonto-vs-vivid-business.html (nouveaux).
Données relevées sur les sites officiels le 22/12/2026. Aucune case vide : « Non » quand l'offre ne prévoit pas la fonction
(vérifié sur la page de l'offre ; sources tierces concordantes pour L by LCL Pro, Hello bank! Pro, Memo Bank et l'IBAN de Wise).
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_paie as g
import comptes_pro_plus as C

DATE = "22 décembre 2026"
g.DATE, g.ISO = DATE, "2026-12-22"
MAIN = "comparatifs/comptes-pro.html"
COLS = [("remun", "Trésorerie rémunérée"), ("cash", "Cashback"), ("sous", "Sous-comptes"), ("cartes", "Cartes"), ("iban", "IBAN français"),
        ("dep", "Gestion des dépenses"), ("inter", "International"), ("factu", "Devis et factures"), ("users", "Utilisateurs et droits"), ("compta", "Expert-comptable et exports")]
F = {
 "Qonto": dict(remun="5 % pendant 2 mois, puis 1,5 % (Smart, Premium, Essential), 2 % (Business) ou 2,5 % (Enterprise) ; 5 opérations par mois requises",
    cash="Pas de cashback : points avec les cartes Plus, X et Ultra, échangeables contre des Miles Flying Blue ou des cartes cadeaux", sous="Smart 1 · Premium 4 · Essential 9 · Business 29 · Enterprise 99",
    cartes="Basic 1 physique et 2 virtuelles · Smart 2 et 50 · Essential 5 et 50 · Business 10 physiques", iban="Oui", dep="Notes de frais et rappels de reçus dès Smart ; plafonds, approbations et budgets par équipe sur les formules équipe",
    inter="Devises via Wise : 0,8 % (Basic, Smart), 0,56 % au-delà, minimum 5 € ; SWIFT entrant gratuit jusqu'à 500 €", factu="Devis et factures illimités, toutes formules",
    users="Basic 1 · Smart et Premium 2 · illimités sur les formules équipe (administrateur, employé, comptable)", compta="Accès expert-comptable et intégrations dès Smart"),
 "Pro by Crédit Agricole": dict(remun="Non incluse ; Livret Excédent Pro et dépôt à terme proposés à part", cash="Non", sous="Non", cartes="1 Mastercard par formule ; carte virtuelle avec son propre plafond", iban="Oui",
    dep="Kolecto : gestion financière, modules achats et ventes", inter="Virements vers la Suisse et le Royaume-Uni hors forfait, au tarif de la caisse régionale", factu="Devis et factures électroniques (Kolecto) : 150 par an, 200 avec Intégral",
    users="Liberté et Essentiel 1 · Essentiel+ 2 · Intégral 5", compta="1 accès expert-comptable (Kolecto), toutes formules"),
 "Revolut Business": dict(remun="1,25 % (Basique), 1,55 % (Grow), 2 % (Scale), taux brut variable", cash="Pas de cashback : réductions chez des marques partenaires", sous="Comptes multidevises, toutes formules",
    cartes="Jusqu'à 3 physiques et 50 virtuelles par membre ; cartes Metal dès Grow", iban="Oui",
    dep="Limites par carte sur toutes les formules ; approbations dès Grow ; outil Dépenses à 8 € par personne et par mois", inter="Change au taux interbancaire jusqu'à 1 000 € (Basique), 15 000 € (Grow), 60 000 € (Scale), puis 0,6 % ; virement international 5 € hors quota",
    factu="Factures, toutes formules", users="Membres illimités ; droits par compte dès Grow", compta="Intégrations aux logiciels comptables, toutes formules"),
 "L by LCL Pro": dict(remun="Non", cash="Non", sous="Non", cartes="1 Visa Platinum Business et 5 virtuelles", iban="Oui", dep="Plafonds : 10 000 € par mois sur la carte, 2 000 € par carte virtuelle ; gestion des achats (Kolecto)",
    inter="Paiement par carte en devise : 1,9 %", factu="Devis et facturation électronique (Kolecto)", users="1 utilisateur", compta="Pré-comptabilité (Kolecto)"),
 "Finom": dict(remun="5 % les 5 premiers mois, puis 0,5 % (Solo), 1,25 % (Basic), 1,5 % (Smart)", cash="Basic 1 % · Smart 3 %", sous="Portefeuilles avec IBAN (multi-comptes) dès Basic",
    cartes="Solo 1 virtuelle · Basic 1 physique et 3 virtuelles · Smart 3 et 10", iban="Oui",
    dep="Gestion des dépenses dès Basic ; rôles, paiements programmés et groupés", inter="Virements internationaux : 1 % (Solo), 0,5 % (Basic), 0,4 % (Smart) ; plus de 17 devises", factu="Outils de facturation inclus",
    users="Solo 1 · Basic 2 ; gestion des rôles", compta="Accès comptable ; plus de 30 intégrations comptables"),
 "Vivid Business": dict(remun="5,5 % les 5 premiers mois, puis 0,5 % à 2,7 % selon la formule", cash="0,1 % à 1 % garanti selon la formule ; jusqu'à 10 % par catégorie", sous="Comptes avec IBAN illimités (comptes en euros seulement en Standard)",
    cartes="Physiques et virtuelles gratuites, toutes formules", iban="Oui", dep="Justificatifs illimités ; budgets et approbations sur Enterprise et Pro+", inter="SWIFT sortant : 5 à 35 gratuits par mois puis 5 € ; change hors euro 1 %",
    factu="Factures illimitées", users="Membres illimités sur les formules sociétés", compta="Export pour le comptable ; intégrations Agicap, Sage, Pennylane"),
 "Shine": dict(remun="Non sur le compte ; compte à terme via le partenaire Cashbee, jusqu'à 3,19 %", cash="Non", sous="Start 1 · Plus 5 · Business 9, avec IBAN", cartes="Start 1 physique · Plus 3 · Business 5 ; virtuelles illimitées dès Plus", iban="Oui",
    dep="Notes de frais et cartes pour employés avec Business ; budgets par carte",
    inter="Virements en devises : 1,5 % à 0,5 % selon la formule ; carte hors zone euro : 2,5 % à 1 %", factu="Devis et factures illimités, toutes formules", users="Plus 2 accès · Business illimités ; 5 € HT par accès supplémentaire", compta="Exports comptables et intégrations aux logiciels comptables"),
 "Hello bank! Pro": dict(remun="Livret professionnel : 2,5 % brut jusqu'à 50 000 €, 1 % au-delà", cash="Non", sous="Non", cartes="1 carte Visa", iban="Oui", dep="Suivi des opérations en temps réel ; pilotage de la carte dans l'application",
    inter="Paiements et retraits par carte sans frais à l'étranger", factu="Devis et factures, avec base clients", users="1 utilisateur (offre réservée aux entreprises unipersonnelles)", compta="Pas d'accès dédié à l'expert-comptable"),
 "Wise Business": dict(remun="Intérêts : placement en fonds monétaire, capital à risque", cash="Non en France (0,5 % réservé aux entreprises britanniques)", sous="Comptes multidevises ; réception dans 22 devises", cartes="Première carte gratuite ; carte supplémentaire 4 €",
    iban="Non (IBAN belge)", dep="Cartes pour l'équipe et autorisations de dépenses par membre", inter="Envoi et conversion dès 0,2 % selon la devise", factu="Création de factures et liens de paiement",
    users="Accès d'équipe et autorisations de dépenses par membre", compta="Connexion à un logiciel de comptabilité"),
 "Manager.one": dict(remun="Non sur le compte ; compte à terme proposé à part", cash="Non", sous="Compte supplémentaire avec IBAN : 9,99 € par mois", cartes="Visa Corporate et virtuelles sans frais mensuel", iban="Oui",
    dep="Justificatifs illimités avec lecture automatique ; plafonds par carte en temps réel",
    inter="Virement non SEPA 0,05 % (minimum 19 €) ; change 0,9 % ; carte hors zone euro 2,5 %", factu="Réception des factures électroniques", users="Utilisateurs illimités", compta="Export du journal ; formats CSV, XLS, QIF, OFX"),
 "Memo Bank": dict(remun="Compte Booster et fonds monétaires (formule Scale)", cash="Non", sous="Comptes multiples et IBAN virtuels", cartes="Cartes Visa physiques et virtuelles, à débit immédiat ou différé", iban="Oui",
    dep="Cartes attribuées aux collaborateurs, chacune rattachée au compte de son choix", inter="Paiements dans plus de 100 devises ; comptes en EUR, USD, GBP, CHF et CAD", factu="Non",
    users="Utilisateurs illimités, droits par utilisateur et circuits de validation", compta="API"),
}
QR = [
 ("Quel compte pro rémunère la trésorerie ?", "Six comptes du comparatif rémunèrent la trésorerie. Vivid Business : 5,5 % les 5 premiers mois, puis 0,5 % à 2,7 % selon la formule. Qonto : 5 % pendant 2 mois, puis 1,5 % à 2,5 %, avec 5 opérations par mois. Finom : 5 % pendant 5 mois, puis 0,5 % à 2,5 % selon la formule. Revolut Business : 1,25 % à 2 % brut selon la formule. Hello bank! Pro : livret professionnel à 2,5 % brut jusqu'à 50 000 €. Memo Bank : compte Booster et fonds monétaires avec la formule Scale. Shine, Manager.one et Pro by Crédit Agricole ne rémunèrent pas le compte et proposent un placement à part (compte à terme, livret). L by LCL Pro ne rémunère pas la trésorerie."),
 ("Quelle carte pro avec cashback ?", "Deux comptes du comparatif affichent un cashback : Vivid Business (0,1 % à 1 % garanti selon la formule, jusqu'à 10 % sur certaines catégories) et Finom (1 % avec Basic, 3 % avec Smart). Qonto donne des points avec ses cartes Plus, X et Ultra, échangeables contre des Miles Flying Blue ou des cartes cadeaux. Revolut Business donne des réductions chez des marques partenaires. Les autres comptes n'ont pas de cashback en France."),
 ("Quel compte pro avec plusieurs sous-comptes ?", "Vivid Business ouvre des comptes avec IBAN en nombre illimité. Qonto en inclut 1 (Smart), 4 (Premium), 9 (Essential), 29 (Business) ou 99 (Enterprise). Shine en inclut 1 (Start), 5 (Plus) ou 9 (Business). Finom ouvre des portefeuilles avec IBAN dès la formule Basic. Manager.one facture 9,99 € par mois chaque compte supplémentaire. Revolut Business et Wise Business proposent des comptes multidevises, Memo Bank des comptes multiples et des IBAN virtuels. Pro by Crédit Agricole, L by LCL Pro et Hello bank! Pro n'en proposent pas."),
 ("Quel compte pro avec plusieurs cartes pour les salariés ?", "Qonto Essential (49 € HT par mois) inclut 5 cartes physiques et 50 virtuelles, Qonto Business 10 cartes physiques. Shine Business (45 € HT) inclut 5 cartes et les cartes pour employés. Revolut Business donne jusqu'à 3 cartes physiques et 50 virtuelles par membre, avec des membres illimités dès 10 € par mois. Chez Vivid Business, les cartes physiques et virtuelles sont gratuites sur toutes les formules."),
 ("Quel compte pro avec un IBAN français ?", "Qonto, Shine, Finom, Revolut Business, Vivid Business, Hello bank! Pro, L by LCL Pro, Pro by Crédit Agricole, Manager.one et Memo Bank fournissent un IBAN français. Wise Business fournit un IBAN belge."),
 ("Quel compte pro pour gérer les dépenses de l'entreprise ?", "Qonto : notes de frais et rappels de reçus dès Smart, plafonds, approbations et budgets par équipe sur les formules équipe. Revolut Business : limites par carte sur toutes les formules, approbations dès Grow, outil Dépenses à 8 € par personne et par mois. Vivid Business : justificatifs illimités, budgets et approbations sur Enterprise et Pro+. Manager.one : justificatifs avec lecture automatique et plafonds par carte en temps réel. Shine : notes de frais avec la formule Business."),
 ("Quel compte pro pour recevoir et envoyer des paiements à l'international ?", "Wise Business envoie et convertit dès 0,2 % selon la devise. Revolut Business change au taux interbancaire jusqu'à 1 000 € par mois en Basique (15 000 € en Grow), puis 0,6 %. Qonto facture 0,8 % en Basic et Smart, 0,56 % au-delà, avec un minimum de 5 €. Finom facture 1 % (Solo), 0,5 % (Basic) ou 0,4 % (Smart). Shine facture de 1,5 % à 0,5 % selon la formule. Vivid Business facture 1 % de change hors euro et 5 € par virement SWIFT hors quota."),
 ("Quel compte pro avec facturation intégrée ?", "Qonto et Shine incluent les devis et factures illimités sur toutes leurs formules. Vivid Business inclut les factures illimitées, Finom des outils de facturation, Revolut Business l'envoi de factures, Hello bank! Pro les devis et factures. L by LCL Pro et Pro by Crédit Agricole passent par Kolecto."),
 ("Quel compte pro avec plusieurs utilisateurs et des droits d'accès ?", "Qonto : utilisateurs illimités sur les formules équipe, avec des rôles administrateur, employé et comptable. Revolut Business : membres illimités, droits par compte dès Grow. Vivid Business : membres illimités sur les formules sociétés. Shine : accès illimités avec Business, 2 accès avec Plus. Manager.one : utilisateurs illimités. Pro by Crédit Agricole : jusqu'à 5 utilisateurs avec Intégral."),
 ("Quel compte pro avec un accès pour mon expert-comptable ?", "Qonto donne un accès expert-comptable dès la formule Smart, et un accès comptable illimité sur les formules équipe. Pro by Crédit Agricole le propose en option. Vivid Business fournit un export pour le comptable et des intégrations (Agicap, Sage, Pennylane). Shine fournit des exports comptables et des intégrations, Revolut Business et Finom des intégrations comptables, Manager.one l'export du journal."),
]


def tbl(tetes, lignes, style=""):
    return ('<div class="comparison-table-wrap"><table class="comparison-table"%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>\n'
            % (style, "".join("<th>%s</th>" % x for x in tetes), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in l) for l in lignes)))


def ordre_cartes(t):
    seg = t[t.index('<div class="offers-list">'):t.index('<h2 id="tableau">')]
    return [x.strip().split(" — ")[0] for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', seg)]


def section_fonctions(t):
    noms = [n for n in ordre_cartes(t) if n in F]
    lignes = [["<strong>%s</strong>" % n] + [F[n].get(k, "") for k, _ in COLS] for n in noms]
    bloc = ("<!--cp-fonctions-->\n      <h2 id=\"fonctions\">🧩 Quel compte pro pour quelle fonctionnalité ?</h2>\n"
            "      <p>Trésorerie rémunérée, cashback, sous-comptes, cartes, international, facturation, utilisateurs, expert-comptable : ce que prévoit chaque compte, relevé le %s. « Non » : l\'offre ne prévoit pas la fonction.</p>\n      " % DATE
            + tbl(["Compte"] + [x for _, x in COLS], lignes, ' style="font-size:.85rem;"')
            + "".join("      <h3>%s</h3>\n      <p>%s</p>\n" % x for x in QR) + "      <!--/cp-fonctions-->\n")
    if "<!--cp-fonctions-->" in t:
        t = re.sub(r"<!--cp-fonctions-->.*?<!--/cp-fonctions-->\n", lambda x: bloc, t, flags=re.S)
    else:
        t = t.replace('      <h2 id="comparatif-detaille">', bloc + '      <h2 id="comparatif-detaille">', 1)
    if '<a href="#fonctions">' not in t:
        t = t.replace('<a href="#statuts">par statut</a> · ', '<a href="#statuts">par statut</a> · <a href="#fonctions">par fonctionnalité</a> · ', 1)
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if not isinstance(d, dict) or d.get("@type") != "FAQPage": return x.group(0)
        rep = dict(QR); vus = set()
        for q in d["mainEntity"]:
            if q["name"] in rep: q["acceptedAnswer"]["text"] = rep[q["name"]]; vus.add(q["name"])
        d["mainEntity"] += [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in QR if a not in vus]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, t, flags=re.S)
    liens = ('<p data-cp-liens="1"><strong>Pages liées :</strong> <a href="/guides/compte-pro-gratuit.html">compte pro gratuit</a> · <a href="/comparatifs/compte-pro-moins-cher.html">compte pro le moins cher</a> · '
             '<a href="/avis/vivid-business.html">avis Vivid Business</a> · <a href="/comparatifs/qonto-vs-vivid-business.html">Vivid Business ou Qonto</a></p>\n      ')
    if 'data-cp-liens="1"' not in t:
        t = t.replace("<!--cp-fonctions-->", liens + "<!--cp-fonctions-->", 1)
    return t


# ---------- coût selon le nombre d'opérations ----------
REGLES = {  # (formule, prix, opérations incluses, prix au-delà)
    "Revolut Business": [("Basique", 10, 10, 0.20)],
    "L by LCL Pro": [("offre unique", 9, 40, 0.40)],
    "Pro by Crédit Agricole": [("Liberté", 10, 10, 0.50)],
    "Hello bank! Pro": [("offre unique", 10.90, 10 ** 6, 0)],
    "Vivid Business": [("Standard", 0, 10 ** 6, 0)],
}
OPS = (5, 20, 50, 100, 200)
NQ = ("%.1f" % C.note_histo("Qonto")).replace(".", ",")      # note de Qonto dans le comparatif (Trustpilot compris)


def cout(nom, n):
    if nom in C.GRILLES:
        return C.cout(nom, n)
    f, c = min(((p[0], p[1] + max(0, n - p[2]) * p[3]) for p in REGLES[nom]), key=lambda x: x[1])
    return f, round(c + 1e-9, 2)


def table_couts():
    noms = ["Vivid Business", "Shine", "Qonto", "L by LCL Pro", "Revolut Business", "Pro by Crédit Agricole", "Hello bank! Pro"]
    lignes = []
    for n in noms:
        lignes.append(["<strong>%s</strong>" % n] + ["%s (%s)" % (C.eur(cout(n, k)[1]), cout(n, k)[0]) for k in OPS])
    large = [("Finom", "0 € (Solo) jusqu'à 2 500 € de virements sortants par mois ; 17 € HT (Basic) jusqu'à 25 000 €"), ("Manager.one", "29,99 € par mois, 100 virements SEPA sortants inclus"),
             ("Wise Business", "0 € d'abonnement, 60 € à l'ouverture, frais par virement selon la devise"), ("Memo Bank", "Dès 449 € HT par mois, tarification selon les volumes")]
    mini = []
    for k in OPS:
        autres = sorted([(cout(n, k)[1], ("%s %s" % (n, cout(n, k)[0])).replace(" offre unique", "")) for n in noms if n != "Vivid Business"] + [(6.90, "Vivid Business Basic")])
        mini.append("Vivid Business Standard à 0 € pour un indépendant ; ensuite %s à %s, puis %s à %s" % (autres[0][1], C.eur(autres[0][0]), autres[1][1], C.eur(autres[1][0])))
    t = tbl(["Compte"] + ["%d opérations par mois" % k for k in OPS], lignes)
    t = t.replace("</tbody>", "".join('<tr><td><strong>%s</strong></td><td colspan="%d">%s</td></tr>' % (n, len(OPS), x) for n, x in large) + "</tbody>")
    return t, mini


def page_moins_cher():
    table, mini = table_couts()
    s20 = sorted(((cout(n, 20)[1], n, cout(n, 20)[0]) for n in ["Vivid Business", "Shine", "Qonto", "L by LCL Pro", "Revolut Business", "Pro by Crédit Agricole", "Hello bank! Pro"]))
    lab = lambda x: "%s (%s)" % (x[1], x[2]) if x[2] != "offre unique" else x[1]
    ex = " et ".join(lab(x) for x in s20 if abs(x[0] - s20[2][0]) < 0.005)
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>Réponse rapide.</strong> Pour 20 virements et prélèvements par mois, le compte pro le moins cher est %s à %s (formule réservée aux indépendants), devant %s à %s, puis %s à %s. Le classement change avec le nombre d\'opérations : le tableau donne le coût de chaque compte de 5 à 200 opérations.</p>\n'
             % (lab(s20[0]), C.eur(s20[0][0]), lab(s20[1]), C.eur(s20[1][0]), ex, C.eur(s20[2][0]))
             + '<h2 id="cout">Coût mensuel selon le nombre d\'opérations</h2>\n<p>Pour chaque compte : prix de la formule la moins chère à ce volume, virements et prélèvements SEPA hors forfait compris.</p>\n' + table
             + '<p style="color:var(--gray-600);font-size:.9rem;">Prix par mois tels qu\'affichés par chaque marque, relevés sur les grilles officielles le %s. Pro by Crédit Agricole : calcul sur la formule Liberté. Vivid Business : formule Standard, réservée aux indépendants ; pour une société, la formule Basic est à 6,90 € par mois.</p>\n' % DATE
             + '<h2 id="moins-cher">Le moins cher à chaque volume</h2>\n<ul>' + "".join("<li><strong>%d opérations par mois</strong> : %s.</li>" % (k, m) for k, m in zip(OPS, mini)) + "</ul>\n"
             + '<h2 id="seuils">Quand changer de formule</h2>\n<ul><li>Shine Free (0 €, 3 opérations puis 0,50 € HT) reste moins cher que Shine Start (9 € HT) jusqu\'à 21 opérations par mois.</li>'
               '<li>Qonto Basic (9 € HT, 30 opérations puis 0,20 €) reste moins cher que Qonto Smart (19 € HT) jusqu\'à 80 opérations.</li>'
               '<li>L by LCL Pro (9 € HT) inclut 40 opérations, puis 0,40 € l\'unité ; il est à 0 € pour les clients particuliers LCL.</li></ul>\n'
             + '<h2 id="frais">Les autres frais à regarder</h2>\n<ul><li><strong>Carte physique</strong> : en option à 7 € HT chez Shine Free ; aucune carte physique incluse chez Finom Solo.</li>'
               '<li><strong>Ouverture</strong> : 60 € une seule fois chez Wise Business.</li><li><strong>Dépôt de capital</strong> : 69 € chez Qonto ; pack dès 69 € HT chez Shine ; gratuit en agence chez Pro by Crédit Agricole et L by LCL Pro.</li>'
               '<li><strong>Paiements en devises</strong> : 1,9 % par paiement chez L by LCL Pro, 1 % de change chez Vivid Business, 0,6 % au-delà du quota chez Revolut Business.</li></ul>\n'
             + '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list"><a href="/comparatifs/comptes-pro.html" class="rel-chip">Comparatif des comptes pro →</a><a href="/guides/compte-pro-gratuit.html" class="rel-chip">Compte pro gratuit →</a><a href="/comparatifs/compte-pro-auto-entrepreneur.html" class="rel-chip">Compte pro auto-entrepreneur →</a><a href="/avis/vivid-business.html" class="rel-chip">Avis Vivid Business →</a></div></div>\n')
    corps = corps.replace("L by LCL Pro (offre unique) à", "L by LCL Pro à").replace("Hello bank! Pro (offre unique) à", "Hello bank! Pro à")
    faq = [("Quel compte pro a les frais les moins chers ?", "Cela dépend du nombre d'opérations. " + " ".join("À %d opérations par mois : %s." % (k, m) for k, m in zip(OPS, mini))),
           ("Quel est le compte pro le moins cher pour une société ?", "Vivid Business Basic est à 6,90 € par mois, Qonto Basic, Shine Start et L by LCL Pro à 9 € HT, Revolut Business Basique et Pro by Crédit Agricole Liberté à 10 €, Hello bank! Pro à 10,90 € HT."),
           ("Un compte pro à 0 € coûte-t-il vraiment 0 € ?", "Shine Free facture 0,50 € HT par opération au-delà de 3 par mois : 20 opérations reviennent à 8,50 €. Finom Solo est gratuit jusqu'à 2 500 € de virements sortants par mois. Vivid Business Standard ne facture pas les virements SEPA sortants.")]
    g.annexe("comparatifs/compte-pro-moins-cher.html", [("Accueil", "/"), ("Comptes pro", "/comparatifs/comptes-pro.html")], "Quel compte pro a les frais les moins chers en 2027 ?",
             "Compte pro le moins cher 2027 : coût réel de 5 à 200 opérations", "Compte pro le moins cher : coût mensuel de 11 comptes selon le nombre d'opérations (Vivid Business, Shine, Qonto, L by LCL Pro, Revolut Business…), seuils et frais annexes.", corps, faq)


def page_gratuit():
    lignes = [["<strong>Vivid Business</strong> — Standard", "0 €", "Virements SEPA sortants gratuits", "Cartes physiques et virtuelles gratuites", "Comptes en euros uniquement ; formule réservée aux indépendants", "Indépendant qui veut des virements et des cartes sans frais"],
              ["<strong>Shine</strong> — Free", "0 €", "3 virements et prélèvements, puis 0,50 € HT", "1 carte virtuelle ; carte physique en option à 7 € HT", "Au-delà de 21 opérations par mois, Shine Start (9 € HT) coûte moins", "Activité qui démarre, moins de 20 opérations par mois"],
              ["<strong>Finom</strong> — Solo", "0 €", "Virements sortants gratuits jusqu'à 2 500 € par mois", "1 carte virtuelle, pas de carte physique incluse", "1 utilisateur ; virements internationaux à 1 %", "Indépendant avec peu de sorties d'argent"],
              ["<strong>L by LCL Pro</strong>", "0 € pour les clients particuliers LCL (9 € HT sinon)", "40 virements et prélèvements, puis 0,40 €", "1 Visa Platinum Business et 5 cartes virtuelles", "Gratuité liée à un compte particulier LCL", "Indépendant ou dirigeant déjà client LCL"],
              ["<strong>Wise Business</strong>", "0 € par mois", "Frais par virement selon la devise, dès 0,2 %", "Première carte gratuite ; carte supplémentaire 4 €", "60 € à l'ouverture ; IBAN belge", "Activité tournée vers l'international"]]
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>Réponse rapide.</strong> Cinq comptes pro du comparatif n\'ont pas de frais mensuels : Vivid Business (Standard), Shine (Free), Finom (Solo), L by LCL Pro pour les clients particuliers LCL, et Wise Business, qui facture 60 € à l\'ouverture. Le plus complet à 0 € est Vivid Business Standard, avec virements SEPA sortants et cartes gratuits ; il est réservé aux indépendants.</p>\n'
             '<h2 id="comparatif">Les comptes pro sans frais mensuels</h2>\n'
             + tbl(["Compte et formule", "Prix par mois", "Opérations incluses", "Cartes", "Limites", "Pour qui"], lignes)
             + '<p style="color:var(--gray-600);font-size:.9rem;">Formules relevées sur les grilles officielles le %s.</p>\n' % DATE
             + '<h2 id="cout-reel">Ce que coûte un compte gratuit selon l\'usage</h2>\n'
             + tbl(["Opérations par mois", "Shine Free", "Vivid Business Standard", "Qonto Basic (pour comparer)"], [["<strong>%d</strong>" % n, C.eur(0 + max(0, n - 3) * 0.5), "0 €", C.eur(C.cout("Qonto", n)[1])] for n in (3, 10, 20, 30, 50)])
             + '<p>Chez Shine, la formule Free devient plus chère que la formule Start (9 € HT, 30 opérations) à partir de 22 opérations par mois. Chez Finom, la gratuité dépend du montant : au-delà de 2 500 € de virements sortants par mois, la formule Basic est à 17 € HT.</p>\n'
               '<h2 id="payant">À 9 ou 10 € par mois, ce qu\'on obtient en plus</h2>\n<ul><li><strong>Qonto Basic</strong> (9 € HT) : 30 opérations, 1 carte physique et 2 virtuelles, devis et factures illimités.</li><li><strong>Shine Start</strong> (9 € HT) : 30 opérations, 1 carte physique, 1 sous-compte.</li>'
               '<li><strong>L by LCL Pro</strong> (9 € HT) : 40 opérations, carte Visa Platinum Business, facturation Kolecto.</li><li><strong>Revolut Business Basique</strong> (10 €) : 10 virements, membres d\'équipe illimités, IBAN français.</li>'
               '<li><strong>Hello bank! Pro</strong> (10,90 € HT) : virements et prélèvements illimités en France.</li></ul>\n'
               '<h2 id="societe">Société ou indépendant : qui peut ouvrir un compte à 0 € ?</h2>\n<p>Vivid Business réserve sa formule Standard aux indépendants, et Finom présente Solo comme son offre pour les indépendants. Pour une société, les premiers prix sont Vivid Business Basic à 6,90 € par mois, puis Qonto Basic, Shine Start et L by LCL Pro à 9 € HT. L by LCL Pro accepte les entreprises individuelles, EURL, SASU, SAS, SARL et SCI. Un auto-entrepreneur doit avoir un compte dédié à son activité lorsque son chiffre d\'affaires dépasse 10 000 € deux années de suite.</p>\n'
               '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list"><a href="/comparatifs/comptes-pro.html" class="rel-chip">Comparatif des comptes pro →</a><a href="/comparatifs/compte-pro-moins-cher.html" class="rel-chip">Compte pro le moins cher →</a><a href="/comparatifs/compte-pro-auto-entrepreneur.html" class="rel-chip">Compte pro auto-entrepreneur →</a><a href="/avis/vivid-business.html" class="rel-chip">Avis Vivid Business →</a></div></div>\n')
    faq = [("Quel compte professionnel sans frais mensuels ?", "Vivid Business (formule Standard), Shine (Free), Finom (Solo) et Wise Business n'ont pas de frais mensuels. L by LCL Pro est à 0 € pour les clients particuliers LCL."),
           ("Quel compte pro gratuit choisir ?", "Vivid Business Standard pour des virements SEPA sortants et des cartes gratuits, si vous êtes indépendant. Shine Free jusqu'à une vingtaine d'opérations par mois. Finom Solo si vos virements sortants restent sous 2 500 € par mois. Wise Business pour une activité internationale, avec 60 € à l'ouverture."),
           ("Un compte pro gratuit est-il vraiment gratuit ?", "Le prix mensuel est de 0 €, mais l'usage peut être facturé : Shine Free facture 0,50 € HT par opération au-delà de 3 par mois, soit 8,50 € pour 20 opérations ; Finom Solo est gratuit jusqu'à 2 500 € de virements sortants par mois ; Wise Business facture 60 € à l'ouverture et des frais par virement."),
           ("Existe-t-il un compte pro gratuit pour une société ?", "Vivid Business réserve sa formule gratuite aux indépendants : pour une société, sa formule Basic est à 6,90 € par mois. Qonto Basic, Shine Start et L by LCL Pro sont à 9 € HT par mois ; L by LCL Pro est à 0 € pour les clients particuliers LCL.")]
    g.annexe("guides/compte-pro-gratuit.html", [("Accueil", "/"), ("Comptes pro", "/comparatifs/comptes-pro.html")], "Compte pro gratuit : les 5 formules à 0 € comparées (2027)",
             "Compte pro gratuit 2027 : 5 formules à 0 € comparées", "Compte pro gratuit ou sans frais mensuels : Vivid Business, Shine Free, Finom Solo, L by LCL Pro, Wise Business. Opérations incluses, cartes, limites et coût réel selon l'usage.", corps, faq)


VIVID_FORMULES = [("Standard (indépendants)", "0 €", "0,5 %", "0,1 %", "non disponible"), ("Prime (indépendants)", "6,90 €", "2,5 %", "0,2 %", "5 par mois"), ("Pro (indépendants)", "18,90 €", "2,6 %", "0,5 %", "10 par mois"),
                  ("Pro+ (indépendants)", "41 €", "2,7 %", "0,75 %", "15 par mois"), ("Basic (sociétés)", "6,90 €", "0,5 %", "0,2 %", "5 par mois"), ("Pro (sociétés)", "18,90 €", "1,55 %", "0,35 %", "10 par mois"),
                  ("Enterprise (sociétés)", "79 €", "2 %", "0,6 %", "15 par mois"), ("Enterprise+ (sociétés)", "249 €", "2,25 %", "1 %", "35 par mois")]


def page_avis_vivid():
    a = next(x for x in C.AUTRES if x["nom"] == "Vivid Business"); note = ("%.1f" % a["note"]).replace(".", ",")
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>En bref.</strong> Vivid Business est un compte pro en ligne avec une formule à 0 € pour les indépendants et des formules dès 6,90 € par mois pour les sociétés. Ses points distinctifs : une trésorerie rémunérée, du cashback sur les paiements par carte, des comptes avec IBAN français en nombre illimité et des cartes gratuites. Note Selectum : <strong>%s/10</strong>.</p>\n' % note
             + '<p style="text-align:center;margin:22px 0;"><a href="/go/vivid-business" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;">Voir l\'offre Vivid Business →</a></p>\n'
             + '<h2 id="formules">Formules et prix</h2>\n<p>Vivid Business a deux gammes : une pour les indépendants, une pour les sociétés. Les formules payantes ont 2 mois d\'essai gratuit.</p>\n'
             + tbl(["Formule", "Prix par mois", "Trésorerie rémunérée (après l'offre de départ)", "Cashback garanti", "Virements SWIFT sortants gratuits"], [list(x) for x in VIVID_FORMULES])
             + '<p style="color:var(--gray-600);font-size:.9rem;">Grille officielle relevée le %s.</p>\n' % DATE
             + '<h2 id="tresorerie">Trésorerie rémunérée</h2>\n<p>Les euros déposés sont rémunérés à 5,5 % pendant les 5 premiers mois, dans la limite de 10 000 € (Standard), 50 000 € (Prime), 100 000 € (Pro) ou 200 000 € (Pro+). Ensuite, le taux dépend de la formule : de 0,5 % à 2,7 %. Les comptes en dollars et en livres sont aussi rémunérés, de 0,5 % à 4 % selon la formule.</p>\n'
             + '<h2 id="cashback">Cashback</h2>\n<p>Chaque paiement par carte donne droit à un cashback garanti, de 0,1 % à 1 % selon la formule. Certaines catégories de dépenses montent jusqu\'à 10 % sur les formules sociétés et 8 % sur les formules indépendants.</p>\n'
             + '<h2 id="comptes">Comptes, IBAN et cartes</h2>\n<ul><li><strong>IBAN français</strong> sur toutes les formules, et comptes supplémentaires avec IBAN en nombre illimité (comptes en euros uniquement avec Standard).</li><li><strong>Cartes physiques et virtuelles gratuites</strong> sur toutes les formules ; carte en métal à 19,90 €.</li>'
               '<li><strong>Retraits</strong> : gratuits jusqu\'à 200 € par mois en Basic et 500 € en Pro et Enterprise, puis 1 %.</li><li><strong>Plafonds avancés et restrictions par catégorie</strong> sur les formules Pro, Enterprise, Enterprise+ et Pro+.</li></ul>\n'
             + '<h2 id="virements">Virements et international</h2>\n<ul><li>Virements SEPA sortants gratuits.</li><li>Virements SWIFT sortants : de 5 à 35 gratuits par mois selon la formule, puis 5 € ; non disponibles avec Standard.</li><li>Change hors euro : 1 % ; change entre comptes Vivid : 0,50 %.</li></ul>\n'
             + '<h2 id="gestion">Facturation, comptabilité et équipe</h2>\n<ul><li>Création et envoi de factures illimités.</li><li>Justificatifs illimités et export pour le comptable ; intégrations avec Agicap, Sage et Pennylane.</li><li>Membres d\'équipe illimités sur les formules sociétés ; budgets, rôles personnalisés et flux d\'approbation sur Enterprise, Enterprise+ et Pro+.</li></ul>\n'
             + '<h2 id="limites">Ce que Vivid Business ne fait pas</h2>\n<ul><li>La grille tarifaire ne prévoit ni dépôt d\'espèces ni encaissement de chèques.</li><li>Pas de dépôt de capital en France.</li><li>Service client par chat et par e-mail, 24 h/24 et 7 j/7.</li><li>La formule à 0 € est réservée aux indépendants.</li></ul>\n'
             + '<h2 id="fiable">Vivid Money est-il fiable ?</h2>\n<p>Vivid Business est proposé par Vivid Money S.A., un établissement de monnaie électronique agréé au Luxembourg et supervisé par la CSSF ; ce n\'est pas une banque. Les fonds des clients sont conservés séparément de ceux de l\'établissement, sur des comptes de cantonnement auprès de banques partenaires et dans un fonds monétaire. Les fonds détenus chez Natixis sont couverts par la garantie française des dépôts, jusqu\'à 100 000 € par client. Les comptes ont un IBAN français.</p>\n'
             + '<h2 id="note">Notre note : %s/10</h2>\n' % note
             + tbl(["Critère", "Poids", "Note"], [[lab, "%d %%" % w, "<strong>%s/10</strong>" % C.fr(a[k][0])] for k, lab, w in C.POIDS])
             + '<h2 id="pour-qui">Pour qui ?</h2>\n<ul><li><strong>Indépendant</strong> : la formule Standard à 0 € couvre les virements SEPA et les cartes.</li><li><strong>Société avec de la trésorerie</strong> : le taux après l\'offre de départ va de 0,5 % (Basic) à 2,25 % (Enterprise+).</li>'
               '<li><strong>Société à créer</strong> : le dépôt de capital n\'est pas proposé ; Qonto (69 €) et Shine (pack dès 69 € HT) le font.</li><li><strong>Activité avec espèces ou chèques</strong> : voir Shine, Hello bank! Pro ou Pro by Crédit Agricole.</li></ul>\n'
             + '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list"><a href="/comparatifs/qonto-vs-vivid-business.html" class="rel-chip">Vivid Business ou Qonto →</a><a href="/comparatifs/comptes-pro.html" class="rel-chip">Comparatif des comptes pro →</a><a href="/guides/compte-pro-gratuit.html" class="rel-chip">Compte pro gratuit →</a><a href="/code-promo/vivid-business.html" class="rel-chip">Offre de bienvenue Vivid Business →</a><a href="/avis/qonto.html" class="rel-chip">Avis Qonto →</a></div></div>\n'
             + '<p style="color:var(--gray-600);font-size:.9rem;">Source : <a href="https://vivid.money/fr-fr/business/plans/" target="_blank" rel="nofollow noopener">grille tarifaire officielle Vivid Business</a>, relevée le %s.</p>' % DATE)
    faq = [("Quel est notre avis sur Vivid Business ?", "Vivid Business obtient %s/10. Ses atouts : une formule à 0 € pour les indépendants, une trésorerie rémunérée, du cashback et des comptes avec IBAN français illimités. Ses limites : ni espèces ni chèques, pas de dépôt de capital en France." % note),
           ("Vivid Money est-il fiable ?", "Vivid Business est proposé par Vivid Money S.A., un établissement de monnaie électronique agréé au Luxembourg et supervisé par la CSSF. Les fonds des clients sont conservés séparément de ceux de l'établissement ; ceux détenus chez Natixis sont couverts par la garantie française des dépôts jusqu'à 100 000 € par client."),
           ("Vivid Business est-il gratuit ?", "Oui pour les indépendants, avec la formule Standard à 0 € par mois. Pour une société, la première formule, Basic, est à 6,90 € par mois. Les formules payantes ont 2 mois d'essai gratuit."),
           ("Quel taux pour la trésorerie chez Vivid Business ?", "5,5 % en euros pendant les 5 premiers mois, puis de 0,5 % à 2,7 % selon la formule."),
           ("Vivid Business donne-t-il un IBAN français ?", "Oui, sur toutes les formules, avec des comptes supplémentaires en nombre illimité."),
           ("Peut-on déposer des chèques ou des espèces chez Vivid Business ?", "Non, la grille tarifaire Vivid Business ne prévoit ni dépôt d'espèces ni encaissement de chèques."),
           ("Peut-on déposer le capital de sa société chez Vivid Business ?", "Non, le dépôt de capital n'est pas proposé en France. Qonto le facture 69 € et Shine propose un pack dès 69 € HT.")]
    g.annexe("avis/vivid-business.html", [("Accueil", "/"), ("Avis", "/avis.html")], "Avis Vivid Business 2027 : tarifs, trésorerie rémunérée, cashback et limites",
             "Avis Vivid Business 2027 : tarifs, trésorerie, cashback, limites", "Avis Vivid Business : formules de 0 € à 249 € par mois, trésorerie rémunérée, cashback, IBAN français, limites (ni espèces, ni chèques, ni dépôt de capital) et note Selectum.", corps, faq)


def page_duel():
    a = next(x for x in C.AUTRES if x["nom"] == "Vivid Business"); nv = ("%.1f" % a["note"]).replace(".", ",")
    q, v = F["Qonto"], F["Vivid Business"]
    lignes = [["Note Selectum", "<strong>%s/10</strong>" % nv, "<strong>%s/10</strong>" % NQ],
              ["Prix d'entrée", "0 € (Standard, indépendants) · 6,90 € (Basic, sociétés)", "9 € HT (Basic)"],
              ["Formules", "Standard, Prime, Pro, Pro+ · Basic, Pro, Enterprise, Enterprise+", "Basic, Smart, Premium · Essential, Business, Enterprise"],
              ["Virements SEPA", "Sortants gratuits", "30 (Basic), 100 (Smart), 200 (Premium) par mois, puis 0,20 € ou 0,10 €"],
              ["Essai gratuit", "2 mois sur les formules payantes", "1 mois"],
              ["Trésorerie rémunérée", v["remun"], q["remun"]], ["Cashback", v["cash"], q["cash"]], ["Sous-comptes", v["sous"], q["sous"]], ["Cartes", v["cartes"], q["cartes"]],
              ["IBAN français", "Oui", "Oui"], ["Dépôt de capital", "Non proposé en France", "69 €"], ["Espèces et chèques", "Non prévus dans la grille tarifaire", "Chèques : 2 € l'unité"],
              ["Devis et factures", v["factu"], q["factu"]], ["Gestion des dépenses", v["dep"], q["dep"]], ["Utilisateurs", v["users"], q["users"]],
              ["Expert-comptable", v["compta"], q["compta"]], ["International", v["inter"], q["inter"]]]
    sim = [["Indépendant, 20 opérations par mois", "0 € (Standard)", "%s (Basic)" % C.eur(C.cout("Qonto", 20)[1])],
           ["Société, 50 opérations par mois", "6,90 € (Basic)", "%s (%s)" % (C.eur(C.cout("Qonto", 50)[1]), C.cout("Qonto", 50)[0])],
           ["Société, 150 opérations par mois", "6,90 € (Basic)", "%s (%s)" % (C.eur(C.cout("Qonto", 150)[1]), C.cout("Qonto", 150)[0])],
           ["Équipe avec 5 cartes", "6,90 € (Basic, membres illimités, cartes gratuites)", "49 € HT (Essential, 5 cartes physiques)"]]
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>Réponse rapide.</strong> Vivid Business coûte moins cher : 0 € pour un indépendant et 6,90 € par mois pour une société, avec des virements SEPA sortants gratuits, du cashback et une trésorerie rémunérée jusqu\'à 2,7 %%. Qonto (dès 9 € HT) est plus complet pour créer et gérer une société : dépôt de capital, chèques, notes de frais, accès expert-comptable. Notes Selectum : Qonto %s/10, Vivid Business %s/10.</p>\n' % (NQ, nv)
             + '<h2 id="tableau">Vivid Business et Qonto, critère par critère</h2>\n' + tbl(["Critère", "Vivid Business", "Qonto"], lignes)
             + '<p style="color:var(--gray-600);font-size:.9rem;">Grilles officielles relevées le %s.</p>\n' % DATE
             + '<h2 id="cout">Combien ça coûte selon le profil</h2>\n' + tbl(["Profil", "Vivid Business", "Qonto"], sim)
             + '<p>Chez Qonto, le prix suit le nombre d\'opérations : Basic reste la formule la moins chère jusqu\'à 80 virements et prélèvements par mois, Smart ensuite. Chez Vivid Business, les virements SEPA ne changent pas le prix ; la formule se choisit pour le taux de rémunération, le cashback et les fonctions d\'équipe.</p>\n'
             + '<h2 id="choisir-vivid">Choisir Vivid Business si…</h2>\n<ul><li>vous êtes indépendant et voulez un compte à 0 € avec virements et cartes gratuits ;</li><li>vous gardez de la trésorerie sur le compte et voulez qu\'elle soit rémunérée au-delà des premiers mois ;</li><li>vous payez beaucoup par carte : le cashback garanti va de 0,1 % à 1 % ;</li><li>vous voulez plusieurs comptes avec IBAN sans surcoût.</li></ul>\n'
             + '<h2 id="choisir-qonto">Choisir Qonto si…</h2>\n<ul><li>vous créez une société : le dépôt de capital coûte 69 € ;</li><li>vous encaissez des chèques ;</li><li>vous avez besoin de notes de frais, de plafonds et d\'approbations par équipe ;</li><li>votre expert-comptable doit avoir son propre accès, disponible dès la formule Smart ;</li><li>vous voulez aussi un terminal de paiement : celui de Qonto prend 0,7 % par paiement.</li></ul>\n'
             + '<p style="text-align:center;margin:22px 0;"><a href="/go/vivid-business" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir Vivid Business →</a> <a href="/go/qonto" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir Qonto →</a></p>\n'
             + '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list"><a href="/avis/vivid-business.html" class="rel-chip">Avis Vivid Business →</a><a href="/avis/qonto.html" class="rel-chip">Avis Qonto →</a><a href="/comparatifs/comptes-pro.html" class="rel-chip">Comparatif des comptes pro →</a><a href="/comparatifs/qonto-vs-shine.html" class="rel-chip">Qonto ou Shine →</a><a href="/comparatifs/qonto-vs-finom.html" class="rel-chip">Qonto ou Finom →</a></div></div>\n')
    faq = [("Vivid ou Qonto : que choisir ?", "Vivid Business si le prix, la rémunération de la trésorerie et le cashback comptent le plus : 0 € pour un indépendant, 6,90 € par mois pour une société. Qonto si vous créez une société ou gérez une équipe : dépôt de capital à 69 €, chèques, notes de frais et accès expert-comptable, dès 9 € HT par mois."),
           ("Lequel est le moins cher, Vivid Business ou Qonto ?", "Vivid Business : 0 € par mois pour un indépendant (Standard) et 6,90 € pour une société (Basic), virements SEPA sortants compris. Qonto démarre à 9 € HT avec 30 opérations ; 50 opérations reviennent à %s." % C.eur(C.cout("Qonto", 50)[1])),
           ("Lequel rémunère le mieux la trésorerie ?", "Vivid Business : 5,5 % les 5 premiers mois, puis 0,5 % à 2,7 % selon la formule. Qonto : 5 % pendant 2 mois, puis 1,5 % à 2,5 %, avec au moins 5 opérations par mois."),
           ("Peut-on déposer son capital chez Vivid Business ou chez Qonto ?", "Chez Qonto, oui, pour 69 €. Vivid Business ne propose pas le dépôt de capital en France.")]
    g.annexe("comparatifs/qonto-vs-vivid-business.html", [("Accueil", "/"), ("Comptes pro", "/comparatifs/comptes-pro.html")], "Vivid Business ou Qonto : que choisir en 2027 ?",
             "Vivid Business ou Qonto 2027 : prix, trésorerie, cashback, lequel choisir", "Vivid Business ou Qonto : comparaison critère par critère (prix, virements, trésorerie rémunérée, cashback, sous-comptes, dépôt de capital) et coût selon le profil.", corps, faq)


def liens_et_sitemap():
    nouvelles = ["comparatifs/compte-pro-moins-cher.html", "avis/vivid-business.html", "comparatifs/qonto-vs-vivid-business.html"]
    s = open("sitemap.xml", encoding="utf-8").read()
    modele = re.search(r"[ \t]*<url><loc>https://selectum\.fr/comparatifs/comptes-pro\.html</loc>.*?</url>\n", s, re.S).group(0)
    for u in nouvelles:
        if "/%s</loc>" % u not in s:
            s = s.replace(modele, modele + re.sub(r"<lastmod>[^<]*", "<lastmod>2026-12-22", modele.replace("/comparatifs/comptes-pro.html", "/" + u)), 1)
    open("sitemap.xml", "w", encoding="utf-8").write(s)
    # page « avis Vivid » existante : lien vers l'avis Vivid Business ; hubs
    f = "avis/vivid.html"; t = open(f, encoding="utf-8").read()
    if "/avis/vivid-business.html" not in t:
        t = t.replace("</h1>", '</h1>\n<p style="margin:10px 0;"><strong>Compte professionnel :</strong> voir notre <a href="/avis/vivid-business.html">avis Vivid Business</a>.</p>', 1); open(f, "w", encoding="utf-8").write(t)
    for hub, ancre, item in (("avis.html", r'<a href="/avis/qonto\.html" class="hub-item">.*?</a>\n?', '<a href="/avis/vivid-business.html" class="hub-item">Avis Vivid Business</a>\n'),):
        if os.path.exists(hub):
            t = open(hub, encoding="utf-8").read(); m = re.search(ancre, t, re.S)
            if m and item.strip() not in t: open(hub, "w", encoding="utf-8").write(t[:m.end()] + item + t[m.end():])


if __name__ == "__main__":
    page_gratuit(); page_moins_cher(); page_avis_vivid(); page_duel()
    t = open(MAIN, encoding="utf-8").read(); open(MAIN, "w", encoding="utf-8").write(section_fonctions(t))
    liens_et_sitemap()
    print("comptes pro : section fonctionnalités, 4 pages générées")
