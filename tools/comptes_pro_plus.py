#!/usr/bin/env python3
"""Comptes pro : comparatif principal étoffé et pages filles remises à jour (21/12/2026). Idempotent.

    python3 tools/comptes_pro_plus.py      (depuis la racine du repo)

Grilles Qonto, Shine et Finom revérifiées sur les pages officielles le 21/12/2026 (prix HT, facturation annuelle).
- comparatifs/comptes-pro.html : sommaire, coût selon le nombre d'opérations, seuils de bascule, tableau par
  statut, questions chiffrées, dates, mention de transparence ;
- pages filles : classement repris de la page principale (Blank a fermé), tableau de coût, lien vers la page mère.
Tous les coûts sont calculés : prix de la formule + opérations hors forfait.
"""
import json, re

MAIN = "comparatifs/comptes-pro.html"
DATE = "22 décembre 2026"
FILLES = {
    "comparatifs/banque-pro-en-ligne.html": None,
    "comparatifs/compte-pro-auto-entrepreneur.html": "ae",
    "comparatifs/compte-pro-sasu.html": "societe",
    "comparatifs/compte-pro-sas.html": "societe",
}
# Les cinq premiers du classement (demande de Hugues, 22/12/2026) : les tableaux de tarifs, de coût et de seuils
# portent sur eux. Grilles relevées en direct sur les sites officiels le 22/12/2026.
# Depuis le 24/12/2026 (demande de Hugues : classement tenant compte de Trustpilot), les cinq premiers sont :
TOP5 = ["Qonto", "Finom", "Revolut Business", "Vivid Business", "Shine"]
A_L_OPERATION = ["Qonto", "Revolut Business", "Vivid Business", "Shine"]
SANS_LIMITE = 10 ** 6          # Vivid Business : virements SEPA sortants gratuits, aucun prix à l'opération
# (formule, prix HT/mois, opérations incluses, prix de l'opération au-delà, cartes physiques)
GRILLES = {
    "Qonto": [("Basic", 9, 30, 0.20, "1"), ("Smart", 19, 100, 0.20, "2"), ("Premium", 39, 200, 0.10, "2"), ("Essential", 49, 250, 0.15, "5"), ("Business", 109, 500, 0.15, "10"), ("Enterprise", 199, 10000, 0.10, "30")],
    "Pro by Crédit Agricole": [("Liberté", 10, 10, 0.50, "1 Mastercard Pro"), ("Essentiel", 25, 15, 0.50, "1 Mastercard Business"), ("Intégral", 75, 80, 0.30, "1 Mastercard Business World")],
    "Revolut Business": [("Basique", 10, 10, 0.20, "Jusqu'à 3 par membre"), ("Grow", 35, 100, 0.20, "Jusqu'à 3 par membre"), ("Scale", 125, 1000, 0.20, "Jusqu'à 3 par membre")],
    "L by LCL Pro": [("Offre unique", 9, 40, 0.40, "1 Visa Platinum Business")],
    "Shine": [("Free", 0, 3, 0.50, "En option (7 € HT)"), ("Start", 9, 30, 0.20, "1"), ("Plus", 20, 150, 0.20, "3"), ("Business", 45, 300, 0.20, "5")],
    "Vivid Business": [("Standard, indépendants", 0, SANS_LIMITE, 0, "Cartes physiques et virtuelles gratuites"), ("Basic, sociétés", 6.90, SANS_LIMITE, 0, "Cartes physiques et virtuelles gratuites")],
}
# ---- Trustpilot dans la note (demande de Hugues, 24/12/2026). Notes lues sur fr.trustpilot.com le 24/12/2026 :
# (note sur 5, nombre d'avis, page). Règle : la sous-note « service client » (20 % de la note) devient la moyenne de la
# sous-note existante et de la note Trustpilot ramenée sur 10, pour toute page d'au moins TP_MIN avis ; la page retenue
# est celle de l'offre pro si elle existe, sinon celle de la marque. Vivid Business garde la sous-note 6 fixée par
# Hugues le 22/12 (TP_FIXE). Qonto, Shine et Finom n'ont pas de sous-notes dans ce script : leur note du comparatif
# (9,0 · 8,4 · 8,6) est corrigée de 20 % de l'écart, à partir de la sous-note « service client » de leur fiche avis.
TP = {"Qonto": (4.8, 64000, "page Qonto"), "Finom": (4.8, 17000, "page Finom"), "Shine": (4.6, 8000, "page Shine"),
      "Vivid Business": (4.7, 32000, "page Vivid, particuliers et professionnels"), "Revolut Business": (4.7, 517000, "page Revolut, particuliers et professionnels"),
      "Wise Business": (4.3, 309000, "page Wise, particuliers et professionnels"), "Hello bank! Pro": (4.1, 10000, "page Hello bank! France, particuliers et professionnels"),
      "L by LCL Pro": (2.5, 50, "page L by LCL Pro"), "Pro by Crédit Agricole": (2.3, 5000, "page Crédit Agricole, toute la banque"),
      "Manager.one": (2.3, 32, "page Manager.one"), "Memo Bank": (2.9, 2, "page Memo Bank")}
TP_MIN = 30
TP_FIXE = {"Vivid Business"}
HISTO = {"Qonto": (9.0, 8.8), "Shine": (8.4, 8.4), "Finom": (8.6, 8.0)}      # (note du comparatif, sous-note service client de la fiche avis)


def service_tp(nom, s):
    """Sous-note service client après prise en compte de Trustpilot (dixième, demi supérieur)."""
    if nom in TP_FIXE or nom not in TP or TP[nom][1] < TP_MIN: return s
    return (int(round(s * 10)) + int(round(TP[nom][0] * 20)) + 1) // 2 / 10


def note_histo(nom):
    base, s = HISTO[nom]
    return (int(round(base * 1000)) + int(round((service_tp(nom, s) - s) * 200)) + 50) // 100 / 10
AFFICHE = {"Qonto": 3}          # formules montrées dans le tableau des tarifs (les autres : tableau détaillé)
UNITE = {"Revolut Business": ("virements locaux", "le virement")}
# Finom : (formule, prix HT/mois, montant de virements et prélèvements sortants gratuit par mois, % au-delà, cartes)
FINOM = [("Solo", 0, 2500, 0.30, "0 (1 carte virtuelle)"), ("Basic", 17, 25000, 0.03, "1 par utilisateur"), ("Smart", 37, 50000, 0.025, "3 par utilisateur")]
PROFILS_COUT = [("Freelance qui démarre", 5, 1000), ("Indépendant installé", 25, 5000), ("TPE active", 120, 20000), ("Société en croissance", 300, 60000)]
PROFILS_SOCIETE = {"TPE active", "Société en croissance"}
VOLUMES = (3, 10, 20, 30, 50, 80, 120, 200, 300, 500)
MONTANTS = (1000, 2500, 5000, 10000, 25000, 50000, 100000)
# « Le meilleur selon votre profil » : chaque ligne reprend un chiffre publié sur cette page.
PROFILS = [
    ("Micro-entrepreneur, peu d'opérations", "Finom Solo (0 €, virements sortants gratuits jusqu'à 2 500 € par mois) ou Shine Free (0 €, 3 opérations par mois)"),
    ("Création de SASU ou d'EURL", "Qonto (dépôt de capital à 69 €) ; gratuit en agence avec Pro by Crédit Agricole ou L by LCL Pro"),
    ("Société avec associés ou salariés", "Qonto Essential (49 € HT : 5 cartes physiques, utilisateurs illimités) ou Revolut Business (membres d'équipe illimités dès 10 € par mois)"),
    ("Commerce avec espèces et chèques", "Pro by Crédit Agricole (dépôts en agence sans frais dès Essentiel) ou Hello bank! Pro (automates BNP Paribas)"),
    ("Beaucoup de virements, petit budget", "Vivid Business (virements SEPA sortants gratuits) ou Hello bank! Pro (illimités en France pour 10,90 € HT)"),
    ("Trésorerie à placer", "Vivid Business (jusqu'à 2,7 % après les 5 premiers mois), Hello bank! Pro (livret à 2,5 % brut jusqu'à 50 000 €) ou Qonto (1,5 % à 2,5 % selon la formule)"),
    ("Clients ou fournisseurs à l'étranger", "Wise Business (conversion dès 0,2 %) ou Revolut Business (change au taux interbancaire jusqu'à 1 000 € par mois en Basique)"),
    ("Cashback sur les dépenses", "Finom (1 % en Basic, 3 % en Smart) ou Vivid Business (0,1 % à 1 % garanti)"),
    ("Encaisser par carte", "Qonto (terminal à 0,7 % par paiement)"),
    ("Déjà client particulier LCL", "L by LCL Pro (0 € au lieu de 9 € HT par mois)"),
    ("PME et ETI", "Memo Bank (dès 449 € HT par mois)"),
]
ATTENDU = []
NOTICE = ('<div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum est rémunéré par certaines des marques présentées, sous forme de commission ou de partenariat commercial. '
          'Les notes sont établies selon notre <a href="/methodologie.html">méthodologie</a>.</div>')
JSON_LD = r'<script type="application/ld\+json">(.*?)</script>'


def eur(x):
    s = ("%.2f" % x).replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def cout(marque, n):
    f, c = min(((p[0], p[1] + max(0, n - p[2]) * p[3]) for p in GRILLES[marque]), key=lambda x: x[1])
    return f, round(c + 1e-9, 2)


def cout_finom(m):
    """Finom facture au montant : formule la moins chère pour m euros de virements et prélèvements sortants par mois."""
    f, c = min(((p[0], p[1] + max(0, m - p[2]) * p[3] / 100) for p in FINOM), key=lambda x: x[1])
    return f, round(c + 1e-9, 2)


def seuil(a, b):
    """Nombre d'opérations à partir duquel la formule b devient moins chère que la formule a (None : jamais)."""
    n = a[2]
    while a[1] + max(0, n - a[2]) * a[3] <= b[1] + max(0, n - b[2]) * b[3] and n < 20000:
        n += 1
    return n if n < 20000 else None


def milliers(x):
    return ("{:,}".format(int(x))).replace(",", "&nbsp;")


def pct(x):
    return ("%g" % x).replace(".", ",") + " %"


def tableau():
    lig = ""
    for n in VOLUMES:
        c = [(cout(m, n)[1], m, cout(m, n)[0]) for m in A_L_OPERATION]
        mini = min(x[0] for x in c)
        gagnants = [x[1] for x in c if abs(x[0] - mini) < 0.005]
        lig += "<tr><td><strong>%d</strong></td>%s<td>%s</td></tr>" % (n, "".join("<td>%s%s (%s)%s</td>" % ("<strong>" if abs(x[0] - mini) < 0.005 else "", eur(x[0]), x[2], "</strong>" if abs(x[0] - mini) < 0.005 else "") for x in c),
                                                                    " et ".join(gagnants) if len(gagnants) < 3 else "Égalité")
    return ('<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Opérations par mois</th>%s<th>Le moins cher</th></tr></thead><tbody>%s</tbody></table></div>\n' % ("".join("<th>%s</th>" % m for m in A_L_OPERATION), lig))


def tableau_finom():
    lig = "".join("<tr><td><strong>%s €</strong></td><td>%s</td><td>%s</td></tr>" % (milliers(m), eur(cout_finom(m)[1]), cout_finom(m)[0]) for m in MONTANTS)
    return ('<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Virements et prélèvements sortants par mois</th><th>Coût Finom</th><th>Formule la moins chère</th></tr></thead><tbody>%s</tbody></table></div>\n' % lig)


def bloc_tarifs():
    """Du titre « Tableau comparatif des tarifs » à la simulation par profil : les cinq premiers du classement."""
    lig = ""
    for m in TOP5:
        if m == "Finom":
            rows = [(f, eur(p), "Virements et prélèvements sortants gratuits jusqu'à %s € par mois" % milliers(s), "%s du montant au-delà" % pct(t), c) for f, p, s, t, c in FINOM]
        else:
            u = UNITE.get(m, ("opérations", "l'opération"))
            rows = [(f, eur(p), "Virements SEPA sortants gratuits" if n >= SANS_LIMITE else "%s %s" % (milliers(n), u[0]), "Aucun frais à l'opération" if n >= SANS_LIMITE else "%s %s" % (eur(x), u[1]), c)
                    for f, p, n, x, c in GRILLES[m][:AFFICHE.get(m, 9)]]
        for i, r in enumerate(rows):
            lig += "<tr>" + ('<td rowspan="%d"><strong>%s</strong></td>' % (len(rows), m) if i == 0 else "") + "".join("<td>%s</td>" % x for x in r) + "</tr>\n      "
    sim = ""
    for nom, n, m in PROFILS_COUT:
        def cellule(x):
            if x == "Finom": return (cout_finom(m)[1], cout_finom(m)[0])
            if x == "Vivid Business" and nom in PROFILS_SOCIETE: return (GRILLES[x][1][1], GRILLES[x][1][0])      # Standard est réservée aux indépendants
            return (cout(x, n)[1], cout(x, n)[0])
        c = [cellule(x) for x in TOP5]
        mini = min(x[0] for x in c)
        sim += "<tr><td><strong>%s</strong></td><td>%d opérations · %s € sortants</td>%s</tr>\n      " % (nom, n, milliers(m), "".join("<td>%s%s (%s)%s</td>" % ("<strong>" if abs(x[0] - mini) < 0.005 else "", eur(x[0]), x[1], "</strong>" if abs(x[0] - mini) < 0.005 else "") for x in c))
    return ('<h2 id="tableau">Tableau comparatif des tarifs : les 5 premiers du classement (vérifié le %s)</h2>\n'
            '      <p style="color:var(--gray-600);font-size:.95rem;">Prix <strong>hors taxes</strong> par mois, tels que publiés sur les grilles tarifaires officielles (facturation annuelle chez Qonto et Finom). « Opérations » = virements et prélèvements SEPA inclus chaque mois. Les grilles des onze comptes sont dans le <a href="#comparatif-detaille">tableau détaillé</a>.</p>\n'
            '      <div class="comparison-table-wrap"><table class="comparison-table">\n'
            '      <thead><tr><th>Compte pro</th><th>Formule</th><th>Prix / mois HT</th><th>Inclus chaque mois</th><th>Au-delà</th><th>Cartes physiques</th></tr></thead>\n'
            '      <tbody>\n      %s</tbody></table></div>\n'
            '      <p style="color:var(--gray-600);font-size:.9rem;">À noter : Qonto, Revolut Business et Shine comptent les opérations <strong>à l\'unité</strong>, Finom raisonne en <strong>montant</strong> sortant, et Vivid Business ne facture pas les virements SEPA sortants. La formule Standard de Vivid Business est réservée aux indépendants ; les sociétés commencent à Basic (6,90 € par mois). Chez Revolut Business, le forfait compte les virements locaux. Qonto vend aussi trois formules pour les équipes (Essential 49 €, Business 109 €, Enterprise 199 € HT). Qonto affiche 1 mois d\'essai gratuit, Finom 30 jours d\'essai sur ses formules payantes. Finom vend aussi deux formules pour les équipes, Pro (119 € HT par mois) et Grow (249 € HT par mois) ; en paiement mensuel, Basic passe à 21 € HT et Smart à 45 € HT.</p>\n\n'
            '      <h2 id="simulation-cout">💶 Simulation de coût mensuel selon votre profil</h2>\n'
            '      <p style="color:var(--gray-600);font-size:.95rem;">Coût mensuel HT calculé par Selectum à partir des grilles ci-dessus : pour chaque compte, nous retenons <strong>la formule la moins chère</strong> pour le nombre d\'opérations indiqué (opérations hors forfait comprises) et, pour Finom, pour le montant sortant indiqué. Le coût le plus bas de chaque ligne est en gras.</p>\n'
            '      <div class="comparison-table-wrap"><table class="comparison-table">\n'
            '      <thead><tr><th>Profil</th><th>Usage mensuel</th>%s</tr></thead>\n'
            '      <tbody>\n      %s</tbody></table></div>\n'
            '      <p style="color:var(--gray-600);font-size:.9rem;">Le calcul porte sur les virements et prélèvements : le nombre de cartes, d\'utilisateurs, les dépôts de chèques et d\'espèces et les options peuvent justifier une formule supérieure.</p>\n\n'
            '      <div class="highlight-box"><p>🧮 Pour une estimation à votre usage exact, utilisez notre <a href="/outils/cout-banque-pro-12-mois.html">simulateur de coût compte pro</a>.</p></div>\n\n      '
            % (DATE, lig, "".join("<th>%s</th>" % m for m in TOP5), sim))


def bloc_plus():
    q, rv, sh = GRILLES["Qonto"], GRILLES["Revolut Business"], GRILLES["Shine"]
    return ("<!--cp-plus-->\n"
        '      <h2 id="seuils">📊 Quel compte pro est le moins cher selon votre nombre d\'opérations ?</h2>\n'
        '      <p>Trois des cinq premiers du classement (Qonto, Revolut Business, Shine) facturent à l\'opération : une formule, un nombre de virements et prélèvements inclus, puis un prix à l\'unité. Vivid Business ne facture pas les virements SEPA sortants. Le tableau retient pour chacun la formule la moins chère à chaque volume, opérations hors forfait comprises.</p>\n      '
        + tableau() +
        ('      <p style="color:var(--gray-500);font-size:.85rem;">Prix HT par mois, grilles officielles vérifiées le %s. Le calcul porte sur les opérations seules : le nombre de cartes, d\'utilisateurs et les options peuvent justifier une formule supérieure. La formule Standard de Vivid Business (0 €) est réservée aux indépendants ; pour une société, Basic coûte 6,90 € par mois.</p>\n'
        '      <h3>Finom : le coût dépend du montant, pas du nombre d\'opérations</h3>\n'
        '      <p>Finom ne compte pas les opérations : les virements et prélèvements sortants sont gratuits jusqu\'à un montant mensuel, puis facturés en pourcentage de ce qui dépasse (%s en Solo, %s en Basic, %s en Smart), dans la limite de 150 € par virement.</p>\n      '
        % (DATE, pct(FINOM[0][3]), pct(FINOM[1][3]), pct(FINOM[2][3])))
        + tableau_finom() +
        '      <h3>Les seuils de bascule</h3>\n      <ul>\n'
        '      <li><strong>Qonto Basic</strong> (9 € HT, 30 opérations puis 0,20 €) cède la place à Qonto Smart (19 € HT, 100 opérations) à partir de <strong>%d opérations</strong> ; Smart à Premium (39 € HT, 200 opérations puis 0,10 €) à partir de %d.</li>\n'
        '      <li><strong>Shine Free</strong> (0 €, 3 opérations puis 0,50 € HT) cède la place à Start (9 € HT, 30 opérations puis 0,20 €) à partir de <strong>%d opérations</strong> ; Start à Plus (20 € HT, 150 opérations) à partir de %d.</li>\n'
        '      <li><strong>Revolut Business Basique</strong> (10 € par mois, 10 virements locaux puis 0,20 €) %s</li>\n'
        '      <li><strong>Vivid Business</strong> ne facture pas les virements SEPA sortants : Standard (0 €, réservée aux indépendants) ou Basic (6,90 € par mois, sociétés), quel que soit le nombre d\'opérations.</li>\n'
        '      <li><strong>Finom Solo</strong> (0 €, gratuit jusqu\'à 2 500 € sortants puis %s de ce qui dépasse) cède la place à Basic (17 € HT) à partir de <strong>%s € sortants par mois</strong>. %s</li>\n'
        '      <li><strong>Hors des cinq premiers</strong> : Pro by Crédit Agricole (Liberté : 10 € HT, 10 opérations puis 0,50 €) et L by LCL Pro (9 € HT, 40 opérations puis 0,40 €) sont classés 6<sup>e</sup> et 7<sup>e</sup> ; leurs grilles figurent dans le <a href="#comparatif-detaille">tableau détaillé</a> et sur la page <a href="/comparatifs/compte-pro-moins-cher.html">compte pro le moins cher</a>.</li>\n      </ul>\n'
        '      <h2 id="statuts">🧾 Quel compte pro pour quel statut ?</h2>\n'
        '      <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Statut</th><th>Ce qui compte</th><th>Les chiffres à connaître</th><th>Notre page</th></tr></thead><tbody>'
        '<tr><td><strong>Auto-entrepreneur</strong></td><td>Un compte dédié devient obligatoire au-delà de 10 000 € de chiffre d\'affaires deux années de suite. Peu d\'opérations : une formule à 0 € peut suffire.</td><td>Finom Solo : 0 €, virements sortants gratuits jusqu\'à 2 500 € par mois. Qonto Basic et L by LCL Pro : 9 € HT, 30 et 40 opérations. Hors des cinq premiers : Shine Free, 0 €, 3 opérations incluses.</td><td><a href="/comparatifs/compte-pro-auto-entrepreneur.html">Compte pro auto-entrepreneur</a></td></tr>'
        '<tr><td><strong>SASU, EURL</strong></td><td>Le dépôt de capital et l\'attestation, nécessaires à l\'immatriculation.</td><td>Dépôt de capital : 69 € chez Qonto ; gratuit en agence chez Pro by Crédit Agricole et L by LCL Pro.</td><td><a href="/comparatifs/compte-pro-sasu.html">Compte pro pour SASU</a></td></tr>'
        '<tr><td><strong>SAS, SARL avec associés ou salariés</strong></td><td>Le nombre de cartes et d\'accès inclus.</td><td>Qonto Essential (49 € HT) : 5 cartes physiques, utilisateurs illimités, 250 opérations. Revolut Business : membres d\'équipe illimités dès Basique (10 € par mois). Pro by Crédit Agricole Intégral (75 € HT) : 5 accès à l\'outil de gestion.</td><td><a href="/comparatifs/compte-pro-sas.html">Compte pro pour SAS</a></td></tr>'
        '<tr><td><strong>Commerçant qui encaisse par carte, en espèces ou par chèque</strong></td><td>Le coût du terminal et celui des dépôts, ajoutés à celui du compte.</td><td>Terminal Qonto : 0,7 %% par paiement, avec un compte dès 9 € HT par mois. Pro by Crédit Agricole : dépôts de chèques et d\'espèces en agence à 2 € l\'un avec Liberté, sans frais dès Essentiel.</td><td><a href="/comparatifs/terminaux-paiement.html">Comparatif des terminaux de paiement</a></td></tr>'
        '</tbody></table></div>\n'
        % (seuil(q[0], q[1]), seuil(q[1], q[2]),
           seuil(sh[0], sh[1]), seuil(sh[1], sh[2]),
           ("reste la formule la moins chère quel que soit le nombre de virements : Grow (35 € par mois, 100 virements) se choisit pour son quota de change au taux interbancaire (15 000 € par mois contre 1 000 €) et ses outils de gestion des dépenses." if seuil(rv[0], rv[1]) is None
            else "cède la place à Grow (35 € par mois, 100 virements) à partir de <strong>%d virements</strong>." % seuil(rv[0], rv[1])),
           pct(FINOM[0][3]), milliers(seuil_finom(FINOM[0], FINOM[1])),
           ("Basic cède la place à Smart (37 € HT) à partir de %s € sortants par mois." % milliers(seuil_finom(FINOM[1], FINOM[2])) if seuil_finom(FINOM[1], FINOM[2]) <= 100000
            else "Basic reste ensuite la formule la moins chère au montant, y compris à 100 000 € sortants par mois (%s) : Smart (37 € HT) se choisit pour ses 3 cartes physiques par utilisateur et son cashback de 3 %%." % eur(cout_finom(100000)[1])))
        + "      <!--/cp-plus-->\n")


def seuil_finom(a, b):
    """Montant sortant, à l'euro près, à partir duquel la formule b coûte moins que la formule a."""
    m = a[2]
    while a[1] + max(0, m - a[2]) * a[3] / 100 <= b[1] + max(0, m - b[2]) * b[3] / 100 and m < 10 ** 6:
        m += 1
    return m


def questions():
    q = GRILLES["Qonto"]
    c50 = [(cout(m, 50)[1], m, cout(m, 50)[0]) for m in A_L_OPERATION]
    return [("À partir de combien d'opérations faut-il passer de Qonto Basic à Qonto Smart ?", "À partir de %d virements et prélèvements SEPA par mois. En dessous, Basic (9 € HT, 30 opérations puis 0,20 €) reste moins cher ; au-delà, Smart (19 € HT, 100 opérations) l'emporte." % seuil(q[0], q[1])),
            ("Combien coûte un compte pro pour 50 opérations par mois ?", " ; ".join("%s HT chez %s (%s)" % (eur(c), m, f) for c, m, f in c50) + ", opérations hors forfait comprises. Finom facture au montant : %s HT pour 10 000 € de virements et prélèvements sortants par mois (%s)." % (eur(cout_finom(10000)[1]), cout_finom(10000)[0])),
            ("Finom Solo ou Finom Basic ?", "Finom Solo (0 €) est gratuit jusqu'à 2 500 € de virements et prélèvements sortants par mois, puis facture %s de ce qui dépasse. À partir de %s € sortants par mois, Finom Basic (17 € HT, gratuit jusqu'à 25 000 €) coûte moins." % (pct(FINOM[0][3]), milliers(seuil_finom(FINOM[0], FINOM[1])).replace("&nbsp;", " ")))]


def maj_questions(t, qr):
    """Met à jour la réponse d'une question déjà présente (FAQ visible et données structurées), ajoute les autres."""
    ajout = []
    for a, b in qr:
        if a not in t:
            ajout.append((a, b)); continue
        t = re.sub(r'(<div class="faq-question">%s <span>\+</span></div><div class="faq-answer">).*?(</div>)' % re.escape(a), lambda x: x.group(1) + b + x.group(2), t, count=1, flags=re.S)
        def ld(x):
            try: d = json.loads(x.group(1))
            except Exception: return x.group(0)
            if d.get("@type") != "FAQPage": return x.group(0)
            for e in d["mainEntity"]:
                if e.get("name") == a: e["acceptedAnswer"]["text"] = re.sub(r"<[^>]+>", "", b).replace("&nbsp;", " ")
            return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
        t = re.sub(JSON_LD, ld, t, flags=re.S)
    return t, ajout


def profils(t):
    """Bloc « Le meilleur selon votre profil » et phrase d'introduction du bloc « En bref »."""
    liste = ('<div style="margin-top:12px;"><strong>🎯 Le meilleur selon votre profil</strong><ul style="margin:6px 0 0;">'
             + "".join("<li><strong>%s</strong> → %s</li>" % p for p in PROFILS) + "</ul></div>")
    t = re.sub(r'<div style="margin-top:12px;"><strong>🎯 Le meilleur selon votre profil</strong><ul style="margin:6px 0 0;">.*?</ul></div>', lambda x: liste, t, count=1, flags=re.S)
    t = re.sub(r"Pour <strong>débuter à 0 €</strong> : [^<]*?Pour <strong>les (?:pros|espèces et les chèques)</strong> : [^<]*?(?:Pour <strong>les devises</strong> : [^<]*?)?</p>",
               lambda x: "Pour <strong>débuter à 0 €</strong> : Finom Solo ou Shine Free. Pour <strong>les espèces et les chèques</strong> : Pro by Crédit Agricole. Pour <strong>les devises</strong> : Wise Business ou Revolut Business.</p>", t, count=1)
    return t


def faq_ld(t, ajout):
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") != "FAQPage": return x.group(0)
        d["mainEntity"] += [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in ajout]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    return re.sub(JSON_LD, ld, t, count=0, flags=re.S)


# ---- Comptes 4 à 10 : NOTES SUR DOCUMENTATION (22/12/2026) ----
# La méthodologie Selectum note après un parcours réel (ouverture de compte, test du support). Ces sept comptes n'ont
# pas été ouverts : ils sont notés avec la même pondération (tarifs 30 %, produit 30 %, service client 20 %,
# transparence et conformité 20 %), mais uniquement sur ce qui se lit sur les sites officiels. Le barème est fixe :
#   Tarifs      : coût mensuel HT du profil de référence (20 opérations SEPA, 1 carte physique ; frais d'ouverture
#                 lissés sur 12 mois). 0 € = 10 ; <= 5 € = 9,5 ; <= 10 € = 9 ; <= 15 € = 8,5 ; <= 20 € = 8 ; <= 30 € = 7 ;
#                 <= 50 € = 6 ; <= 100 € = 5 ; au-delà = 3. Moins 0,5 si une partie du coût n'est pas calculable.
#   Produit     : 5 + 0,5 par fonction documentée parmi dix (carte physique, cartes virtuelles, facturation, export ou
#                 connexion comptable, encaissement, dépôt de capital, accès à plusieurs utilisateurs, chèques, espèces,
#                 comptes en devises). Application et ergonomie non évaluées.
#   Service     : 6 + 1 chat + 1 téléphone + 1 joignable le soir ou le week-end + 1 conseiller dédié ou agences.
#                 Réactivité non testée.
#   Conformité  : grille publique (3 complète, 1,5 partielle) + statut (4 banque avec garantie des dépôts, 3 établissement
#                 de paiement ou de monnaie électronique) + 1,5 IBAN français + 1,5 sans engagement ou essai gratuit.
# Chaque sous-note : (valeur, justification affichée). Sources : pages officielles consultées le 22/12/2026.
DATE_NOTES = "22 décembre 2026"
POIDS = (("t", "Tarifs", 30), ("p", "Produit", 30), ("s", "Service client", 20), ("c", "Transparence et conformité", 20))
AUTRES = [
    dict(nom="L by LCL Pro", offre="L by LCL Pro est gratuit pour les clients particuliers LCL (0 € au lieu de 9 € HT par mois). L'offre de 6 mois offerts concernait les ouvertures de compte du 16 novembre au 20 décembre 2026.", src="https://www.l.lcl.fr/pro/tarifs", prio=-1,
         logo="l-by-lcl-pro.png", go="/go/l-by-lcl-pro", url="https://www.l.lcl.fr/pro", tags=["Indépendants", "Facturation"], prix="9 € HT par mois · 0 € pour les clients LCL",
         desc="Compte en ligne de LCL : 40 virements et prélèvements par mois, carte Visa Platinum Business, facturation Kolecto incluse.",
         t=(9, "9 € HT par mois, 40 virements et prélèvements inclus"),
         p=(7.5, "5 sur 10 : carte, cartes virtuelles, devis et factures (Kolecto), pré-comptabilité, dépôt de capital en agence"),
         s=(8, "téléphone, e-mail et chat ; horaires non indiqués"),
         c=(10, "grille publique, banque (Crédit Lyonnais), IBAN français, sans engagement")),
    dict(nom="Wise Business", offre="Wise Business ne facture pas d'abonnement : l'ouverture du compte coûte 60 € une seule fois. Aucune offre de bienvenue n'est affichée sur sa page tarifs.", src='https://wise.com/fr/pricing/business', logo="wise.png", go="/go/wise-business", url="https://wise.com/fr/pricing/business", tags=["Multidevise", "Sans abonnement"], prix="0 € par mois · 60 € à l'ouverture",
         desc="Compte multidevise sans abonnement : virements dès 0,2 % selon la devise, conversion dès 0,2 %.",
         t=(8.5, "0 € d'abonnement, 60 € à l'ouverture (5 € par mois sur un an), frais de virement variables selon la devise"),
         p=(7.5, "5 fonctions sur 10 : carte, connexion comptable, encaissement par carte, accès équipe, comptes en devises"),
         s=(8, "chat, e-mail et téléphone ; horaires non indiqués"),
         c=(7.5, "grille publique, établissement de paiement agréé en Belgique (fonds cantonnés, pas de garantie des dépôts), IBAN belge, sans abonnement")),
    dict(nom="Vivid Business", offre="Vivid Business offre 2 mois d'essai gratuit sur ses formules payantes ; la formule Standard reste à 0 € par mois.", src='https://vivid.money/fr-fr/business/plans/', logo="vivid.png", go="/go/vivid-business", url="https://vivid.money/fr-fr/business/plans/", tags=["Indépendants", "Facturation"], prix="Standard 0 € · Prime 6,90 €",
         desc="Virements SEPA sortants gratuits, cartes virtuelles et physiques gratuites, facturation incluse.",
         t=(10, "formule Standard à 0 €, virements SEPA sortants et cartes gratuits"),
         p=(8.5, "7 sur 10 : cartes physiques et virtuelles, facturation, export comptable, liens de paiement, accès équipe, comptes en devises"),
         s=(6, "note abaissée à la demande de Hugues le 22/12/2026 : équipe réduite en France"),
         c=(9, "grille publique, établissement de monnaie électronique (fonds cantonnés), IBAN français, 2 mois d'essai")),
    dict(nom="Revolut Business", offre="Aucune offre de bienvenue n'est affichée sur la page des formules Revolut Business. L'abonnement est mensuel et se modifie à tout moment.", src='https://www.revolut.com/fr-FR/business/business-account-plans/', logo="revolut.png", go="/go/revolut-business", url=None, tags=["International", "Équipe"], prix="Basique 10 € par mois",
         desc="10 virements domestiques par mois puis 0,20 €, change au taux interbancaire jusqu'à 1&nbsp;000&nbsp;€ par mois.",
         t=(8.5, "Basique 10 € + 10 virements hors forfait à 0,20 € = 12 €"),
         p=(8.5, "7 sur 10 : cartes physiques et virtuelles, facturation, connexion comptable, terminal et liens de paiement, accès équipe, comptes en devises"),
         s=(8, "chat dans l'application et e-mail, en français 24 h/24 et 7 j/7 ; pas de téléphone indiqué"),
         c=(10, "grille publique, banque (Revolut Bank S.A., garantie des dépôts), IBAN français, abonnement mensuel modifiable à tout moment")),
    dict(nom="Pro by Crédit Agricole", offre="Aucune offre de bienvenue n'est affichée sur la page tarifs de Pro by Crédit Agricole. Les offres sont sans engagement.", src='https://pro.credit-agricole.fr/tarifs', logo="pro-by-ca.png", go="/go/pro-credit-agricole", url="https://pro.credit-agricole.fr/tarifs", tags=["Agences", "Dépôt de capital"], prix="Liberté 10 € · Essentiel 25 €",
         desc="Compte en ligne adossé aux agences : dépôt de capital gratuit, chèques et espèces en agence.",
         t=(8.5, "Liberté 10 € + 10 opérations hors forfait à 0,50 € = 15 €"),
         p=(9, "8 sur 10 : carte, facturation (Kolecto), relevés au format comptable, solutions d'encaissement, dépôt de capital, accès multiples, chèques, espèces"),
         s=(8, "e-mail et tchat, conseiller dédié dès Essentiel, plus de 6 000 agences ; horaires non indiqués"),
         c=(10, "grille publique, banque, IBAN français, sans engagement")),
    dict(nom="Hello bank! Pro", offre='Hello bank! Pro est à 0 € par mois pendant les 3 premiers mois, pour une souscription signée en ligne au plus tard le 31 décembre 2026, sous conditions.', src='https://www.hellobankpro.fr/', logo="hellobank.png", go="/go/hello-bank-pro", url="https://www.hellobankpro.fr/", tags=["Indépendants", "Chèques et espèces"], prix="Offre unique 10,90 € HT",
         desc="Virements et prélèvements illimités en France, chèques et espèces dans les automates BNP Paribas.",
         t=(8.5, "offre unique à 10,90 € HT, virements et prélèvements illimités"),
         p=(7.5, "5 sur 10 : carte, devis et factures, terminal, chèques, espèces"),
         s=(9, "téléphone et chat, conseillers du lundi au samedi de 8 h à 20 h"),
         c=(8.5, "prix public, banque (BNP Paribas), IBAN français ; engagement non indiqué")),
    dict(nom="Manager.one", offre="Aucune offre de bienvenue n'est affichée sur la page tarifs de Manager.one. Le forfait unique est à 29,99 € par mois.", src='https://www.manager.one/fr/tarifs/', logo="manager-one.png", go="/go/manager-one", url="https://www.manager.one/fr/tarifs/", tags=["Forfait unique", "Cartes illimitées"], prix="29,99 € par mois",
         desc="100 virements SEPA sortants par mois, cartes illimitées, compte de dépôt de capital inclus.",
         t=(6.5, "29,99 € par mois, prix absent du corps de la page tarifs"),
         p=(8.5, "7 sur 10 : cartes physiques et virtuelles, exports comptables, terminal, dépôt de capital, utilisateurs illimités, chèques"),
         s=(6, "canaux et horaires non indiqués sur la page tarifs"),
         c=(7, "grille partielle, banque (Banque Wormser Frères), IBAN français ; engagement non indiqué")),
    dict(nom="Memo Bank", offre="Memo Bank n'affiche pas d'offre de bienvenue. Le tarif démarre à 449 € HT par mois, et la formule Core est sans engagement.", src='https://memo.bank/tarifs', logo="memo-bank.png", go="/go/memo-bank", url="https://memo.bank/tarifs", tags=["PME et ETI"], prix="Dès 449 € HT par mois",
         desc="Banque pour PME et ETI, tarification selon les volumes.",
         t=(3, "dès 449 € HT par mois : compte conçu pour les PME et ETI, hors du profil de référence"),
         p=(6.5, "3 sur 10 : API, module d'encaissement, trésorerie en devises"),
         s=(7, "chargé d'affaires attitré ; canaux non indiqués"),
         c=(8.5, "prix d'entrée public, tarifs détaillés sur devis, banque française agréée, formule Core sans engagement")),
]


def note(a):
    """Moyenne pondérée, arrondie au dixième (demi supérieur), calculée en entiers pour éviter les erreurs d'arrondi."""
    total = sum(int(round(a[k][0] * 10)) * w for k, _, w in POIDS)   # en millièmes
    return (total + 50) // 100 / 10


def fr(x):
    return ("%g" % x).replace(".", ",")


for _a in AUTRES:
    _s = service_tp(_a["nom"], _a["s"][0])
    if _s != _a["s"][0]:
        _a["s"] = (_s, "%s ; Trustpilot %s sur 5 (%s)" % (_a["s"][1], ("%g" % TP[_a["nom"]][0]).replace(".", ","), TP[_a["nom"]][2]))
    _a["note"] = note(_a)
AUTRES.sort(key=lambda a: -a["note"])
def section_notes():
    lig = "".join("<tr><td><strong>%s</strong></td>%s<td><strong>%s/10</strong></td></tr>"
                  % (a["nom"], "".join("<td><strong>%s</strong><br><span style=\"color:var(--gray-600);font-size:.85em;\">%s</span></td>" % (fr(a[k][0]), a[k][1]) for k, _, _ in POIDS), ("%.1f" % a["note"]).replace(".", ",")) for a in AUTRES)
    return ('      <h2 id="notes">🔎 Notes sur documentation : détail et barème</h2>\n'
            '      <p>Notre <a href="/methodologie.html">méthodologie</a> prévoit une note après ouverture de compte et test du support. Les sept comptes ci-dessous n\'ont pas été ouverts : leur note applique la même pondération, mais uniquement à ce qui figure sur leurs sites officiels, consultés le %s. L\'application, l\'ergonomie et la réactivité du support ne sont pas évaluées.</p>\n'
            '      <div class="comparison-table-wrap"><table class="comparison-table" style="font-size:.9rem;"><thead><tr><th>Compte</th>%s<th>Note</th></tr></thead><tbody>%s</tbody></table></div>\n'
            '      <p style="color:var(--gray-600);font-size:.9rem;"><strong>Barème.</strong> Tarifs : coût mensuel HT pour 20 opérations SEPA et une carte physique, frais d\'ouverture lissés sur 12 mois (0 € = 10 ; jusqu\'à 5 € = 9,5 ; 10 € = 9 ; 15 € = 8,5 ; 20 € = 8 ; 30 € = 7 ; 50 € = 6 ; 100 € = 5 ; au-delà = 3 ; moins 0,5 si une partie du coût n\'est pas calculable). '
            'Produit : 5 points, plus 0,5 par fonction documentée parmi dix (carte physique, cartes virtuelles, facturation, export ou connexion comptable, encaissement, dépôt de capital, accès à plusieurs utilisateurs, chèques, espèces, comptes en devises). '
            'Service client : 6 points, plus 1 pour le chat, 1 pour le téléphone, 1 pour un support joignable le soir ou le week-end, 1 pour un conseiller dédié ou des agences. '
            'Transparence et conformité : grille publique (3 si complète, 1,5 si partielle), statut (4 pour une banque avec garantie des dépôts, 3 pour un établissement de paiement ou de monnaie électronique), 1,5 pour un IBAN français, 1,5 pour une offre sans engagement ou un essai gratuit.</p>\n'
            % (DATE_NOTES, "".join("<th>%s (%d %%)</th>" % (lab, w) for _, lab, w in POIDS), lig))


def cartes_autres(t):
    """Classement unique par note : la carte n°1 reste en tête, les autres cartes (existantes et ajoutées) sont triées
    par note décroissante et renumérotées. Chaque carte a son encart « Offre de bienvenue ». Idempotent."""
    i = t.index('<div class="offers-list">'); j = t.index('<h2 id="tableau">')
    seg = re.sub(r"<!--/?cp-cartes-->", "", t[i:j])
    seg = re.sub(r'\s*<p class="rank-note" data-cp="1".*?</p>', "", seg, flags=re.S)
    m = re.match(r'(<div class="offers-list">)(.*)</div>(\s*)$', seg, re.S)
    parts = re.split(r'(?=<div class="offer-card">)', m.group(2))
    top, autres_noms = parts[0].rstrip(), {a["nom"] for a in AUTRES}
    # Qonto, Shine, Finom : note du comparatif corrigée de Trustpilot (voir HISTO)
    nf = lambda n: ("%.1f" % note_histo(n)).replace(".", ",")
    top = re.sub(r'(class="tp-score"><b>)[\d,]+', lambda x: x.group(1) + nf("Qonto"), top, count=1)
    for k in range(1, len(parts)):
        nom = re.search(r'class="offer-name">([^<]+)', parts[k]).group(1).strip()
        if nom in HISTO: parts[k] = re.sub(r'(offer-score-mini"><b>)[\d,]+', lambda x: x.group(1) + nf(nom), parts[k], count=1)
    cartes = []
    for k, c in enumerate(parts[1:]):
        nom = re.search(r'class="offer-name">([^<]+)', c).group(1).strip()
        if nom in autres_noms: continue
        cartes.append((-float(re.search(r'offer-score-mini"><b>([\d,]+)', c).group(1).replace(",", ".")), k, c.rstrip()))
    for k, a in enumerate(AUTRES, 100):
        nom, slug = a["nom"], a["go"].split("/")[-1]
        img = '<img width="104" height="60" src="/assets/logos/%s" alt="%s" loading="lazy">' % (a["logo"], nom)
        c = ('<div class="offer-card">\n          <div class="offer-rank">0</div>\n          <div class="offer-logo brand">%s</div>\n          <div class="offer-info">\n            <div class="offer-name">%s</div>\n            <div class="offer-desc">%s</div>\n'
             '            <div class="offer-tags">%s<span class="offer-tag price-tag">💶 %s</span></div>\n          </div>\n'
             '          <div class="offer-score-mini"><b>%s</b><span>/10</span></div><div class="offer-buy"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a>'
             '<a class="card-bonus" href="/code-promo/%s.html" title="Offre de bienvenue %s">🎁 Offre de bienvenue</a></div>\n        </div>'
             % (img, nom, a["desc"], "".join('<span class="offer-tag">%s</span>' % x for x in a["tags"]), a["prix"], ("%.1f" % a["note"]).replace(".", ","), a["go"], slug, nom))
        cartes.append((-a["note"], a.get("prio", k), c))
    cartes.sort(key=lambda x: (x[0], x[1]))
    corps = "".join(re.sub(r'<div class="offer-rank">\d+</div>', '<div class="offer-rank">%d</div>' % r, c, count=1) for r, (_, _, c) in enumerate(cartes, 2))
    t = t[:i] + m.group(1) + top + corps + "</div>" + m.group(3) + t[j:]
    # « En bref » et introduction : même ordre que les cartes
    bloc = t[t.index('<div class="offers-list">'):t.index('<h2 id="tableau">')]
    rangs = [(re.search(r'class="tp-name">([^<]+)', top).group(1).strip().split(" — ")[0], re.search(r'class="tp-score"><b>([\d,]+)', top).group(1), None)]
    rangs += [(re.search(r'class="offer-name">([^<]+)', c).group(1).strip(), re.search(r'offer-score-mini"><b>([\d,]+)', c).group(1), re.search(r'class="offer-desc">(.*?)</div>', c, re.S).group(1).strip()) for _, _, c in cartes]
    eb = re.search(r'(<div id="en-bref".*?<tbody>)(.*?)(</tbody>)', t, re.S)
    premier = re.sub(r"<td>[\d,]+/10</td>", "<td>%s/10</td>" % rangs[0][1], re.search(r"<tr>.*?</tr>", eb.group(2), re.S).group(0), count=1)
    lignes = premier + "".join("<tr><td><strong>%d</strong></td><td><strong>%s</strong></td><td>%s/10</td><td>%s</td></tr>" % (r, n, note, d) for r, (n, note, d) in enumerate(rangs[1:], 2))
    t = t[:eb.start(2)] + lignes + t[eb.end(2):]
    t = re.sub(r"(Notre choix global : Qonto \()[\d,]+(/10\))", lambda x: x.group(1) + rangs[0][1] + x.group(2), t)
    t = re.sub(r"(<strong>Notre verdict : Qonto reste la référence</strong>, devant )[^.]*\.", lambda x: x.group(1) + "%s et %s." % (rangs[1][0], rangs[2][0]), t, count=1)
    noms = [x.strip() for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', t[t.index('<div class="offers-list">'):t.index('<h2 id="tableau">')])]
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") != "ItemList": return x.group(0)
        d["itemListElement"] = [{"@type": "ListItem", "position": i, "name": n} for i, n in enumerate(noms, 1)]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(JSON_LD, ld, t, flags=re.S)
    # tableau détaillé : informations relevées le 22/12/2026
    t = t.replace("Basique 10 € (Grow, Scale, Enterprise : voir grille)", "Basique 10 € · Grow 35 € · Scale 125 € · Enterprise sur devis")
    t = t.replace("<td>Forfait unique, prix sur demande</td>", "<td>Forfait unique à 29,99 € par mois</td>")
    lcl = ("<tr><td><strong>L by LCL Pro</strong></td><td>9 € HT · 0 € pour les clients particuliers LCL</td><td>40 virements et prélèvements, puis 0,40 €</td><td>1 Visa Platinum Business · 5 cartes virtuelles</td>"
           "<td>1,9 % par paiement en devise</td><td>Virements et prélèvements reçus ; ni chèques ni espèces dans la grille</td><td>Gratuit, en agence</td><td>Kolecto : devis, facturation électronique, pré-comptabilité</td><td>EI (dont micro-entreprise), EURL, SASU, SAS, SARL, SCI</td></tr>")
    if "40 virements et prélèvements, puis 0,40 €" not in t:
        mm = re.search(r"<tr><td><strong>Pro by Crédit Agricole</strong></td>.*?</tr>", t, re.S)
        t = t[:mm.end()] + "\n" + lcl + t[mm.end():]
        t = t.replace("Comparatif détaillé : 10 comptes pro sur 8 critères", "Comparatif détaillé : 11 comptes pro sur 8 critères").replace("10 comptes sur 8 critères", "11 comptes sur 8 critères").replace("10 offres comparées", "11 offres comparées")
        t = t.replace('<li>Pro by Crédit Agricole — ', '<li>L by LCL Pro — <a href="https://www.l.lcl.fr/pro/tarifs" target="_blank" rel="nofollow noopener">grille officielle</a></li>\n      <li>Pro by Crédit Agricole — ', 1)
    t = t.replace("10 comptes pro comparés", "11 comptes pro comparés")
    r = open("_redirects", encoding="utf-8").read()
    for a in AUTRES:
        if a["url"] and not re.search(r"^%s\s" % re.escape(a["go"]), r, re.M):
            r = r.rstrip("\n") + "\n%-22s %s 302\n" % (a["go"], a["url"])
    open("_redirects", "w", encoding="utf-8").write(r)
    return t


def pages_offres():
    """Une page code-promo par compte ajouté : l'offre réellement affichée par la marque, relevée le 22/12/2026."""
    import sys
    sys.path.insert(0, "tools")
    import gen_paie as g
    g.DATE, g.ISO = DATE_NOTES, "2026-12-22"
    hub = open("code-promo.html", encoding="utf-8").read(); smap = open("sitemap.xml", encoding="utf-8").read()
    modele = re.search(r"[ \t]*<url><loc>https://selectum\.fr/code-promo/finom\.html</loc>.*?</url>\n", smap, re.S)
    for a in AUTRES:
        n, slug = a["nom"], a["go"].split("/")[-1]
        faq = [("Existe-t-il une offre de bienvenue %s ?" % n, a["offre"] + " Relevé le %s." % DATE_NOTES),
               ("Combien coûte %s ?" % n, a["prix"] + ". Détail des formules dans le comparatif des comptes pro."),
               ("Faut-il un code promo pour ouvrir un compte %s ?" % n, "Non : aucune saisie de code n'est demandée. Les conditions affichées sur le site officiel s'appliquent à l'ouverture.")]
        corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>En bref :</strong> %s</p>\n' % a["offre"]
                 + '<h2 id="offre">L\'offre %s du moment</h2><p>%s Relevé sur le site officiel le %s ; une offre peut être retirée sans préavis.</p>\n' % (n, a["offre"], DATE_NOTES)
                 + '<p style="text-align:center;margin:22px 0;"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;">Voir l\'offre %s →</a></p>\n' % (a["go"], n)
                 + '<h2 id="tarifs">Les tarifs hors offre</h2><p><strong>%s</strong> — %s</p>\n' % (a["prix"], a["desc"])
                 + '<p>Note Selectum : <strong>%s/10</strong>. Classement, coût selon le nombre d\'opérations et comparaison sur huit critères dans le <a href="/comparatifs/comptes-pro.html">comparatif des comptes pro</a>.</p>\n' % ("%.1f" % a["note"]).replace(".", ",")
                 + '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list"><a href="/comparatifs/comptes-pro.html" class="rel-chip">Comparatif des comptes pro →</a><a href="/code-promo/qonto.html" class="rel-chip">Code promo Qonto →</a><a href="/code-promo/shine.html" class="rel-chip">Code promo Shine →</a><a href="/code-promo/finom.html" class="rel-chip">Code promo Finom →</a></div></div>\n'
                 + '<p style="color:var(--gray-600);font-size:.9rem;">Source : <a href="%s" target="_blank" rel="nofollow noopener">site officiel %s</a>, relevé le %s.</p>' % (a["src"], n, DATE_NOTES))
        g.annexe("code-promo/%s.html" % slug, [("Accueil", "/"), ("Codes promo", "/code-promo.html")], "Offre de bienvenue %s : ce qui existe vraiment" % n,
                 "Offre de bienvenue %s : l'offre vérifiée de décembre 2026" % n, ("Offre de bienvenue %s : %s" % (n, a["offre"]))[:158], corps, faq)
        if 'href="/code-promo/%s.html"' % slug not in hub:
            mm = re.search(r'<a href="/code-promo/finom\.html" class="hub-item">.*?</a>\n?', hub, re.S)
            if mm: hub = hub[:mm.end()] + '<a href="/code-promo/%s.html" class="hub-item">Offre %s</a>\n' % (slug, n) + hub[mm.end():]
        if modele and "/code-promo/%s.html</loc>" % slug not in smap:
            ligne = re.sub(r"<lastmod>[^<]*", "<lastmod>2026-12-22", modele.group(0).replace("/code-promo/finom.html", "/code-promo/%s.html" % slug))
            smap = smap.replace(modele.group(0), modele.group(0) + ligne, 1)
    open("code-promo.html", "w", encoding="utf-8").write(hub); open("sitemap.xml", "w", encoding="utf-8").write(smap)


def methodologie():
    f = "methodologie.html"; t = open(f, encoding="utf-8").read()
    bloc = ('<!--notes-doc--><h2 id="notes-documentation">Notes sur documentation</h2>\n<p>Quand une marque n\'a pas encore fait l\'objet d\'un parcours réel, sa note est établie <strong>sur documentation</strong> : même pondération, mais à partir des seules informations publiées sur son site officiel (grille tarifaire, fonctions, canaux du service client, statut réglementaire). '
            'L\'application, l\'ergonomie et la réactivité du support ne sont alors pas évaluées. Leur barème est publié sur la page concernée, par exemple pour les <a href="/comparatifs/comptes-pro.html#notes">comptes pro</a>.</p><!--/notes-doc-->\n\n')
    t = re.sub(r"<!--notes-doc-->.*?<!--/notes-doc-->\n\n", "", t, flags=re.S)
    open(f, "w", encoding="utf-8").write(t)


def principale():
    t = open(MAIN, encoding="utf-8").read()
    manque = [x for x in ATTENDU if x not in re.sub(r"\s+", " ", t).replace("</td> <td>", "</td><td>")]
    if manque: raise SystemExit("Grille de la page principale différente de tools/comptes_pro_plus.py : " + " | ".join(manque))
    plus = bloc_plus()
    if "<!--cp-plus-->" in t:
        t = re.sub(r"<!--cp-plus-->.*?<!--/cp-plus-->\n", lambda x: plus, t, flags=re.S)
    else:
        t = t.replace('<h2 id="comparatif-detaille">', plus + '      <h2 id="comparatif-detaille">', 1)
    t = t[:t.index('<h2 id="tableau">')] + bloc_tarifs() + t[t.index("<!--cp-plus-->"):]
    t = profils(t)
    if 'data-sommaire="1"' not in t:
        t = t.replace('<div id="en-bref"', '<p data-sommaire="1" style="font-size:.9rem;color:var(--gray-600);"><strong>Sur cette page :</strong> <a href="#classement">classement</a> · <a href="#tableau">tarifs par formule</a> · <a href="#simulation-cout">coût par profil</a> · <a href="#seuils">le moins cher selon le volume</a> · <a href="#statuts">par statut</a> · <a href="#notes">détail des notes</a> · <a href="#comparatif-detaille">10 comptes sur 8 critères</a> · <a href="#sources">sources</a></p>\n      <div id="en-bref"', 1)
    t = t.replace('<a href="#notes">détail des notes</a> · ', '')
    t = t.replace("Tableau comparatif des tarifs (vérifié le 18 décembre 2026)", "Tableau comparatif des tarifs (vérifié le %s)" % DATE)
    t = t.replace("Tarifs relevés sur les grilles officielles le 18 décembre 2026", "Tarifs Qonto, Shine et Finom vérifiés sur les grilles officielles le %s" % DATE)
    t = t.replace("Tarifs par formule relevés sur les grilles officielles le 18 décembre 2026.", "Tarifs par formule vérifiés sur les grilles officielles le %s." % DATE)
    t = re.sub(r'(<p class="updated">🗓️ Mis à jour le )[^—<]*', r"\g<1>%s " % DATE, t, count=1)
    note = " Finom vend aussi deux formules pour les équipes, Pro (119 € HT par mois) et Grow (249 € HT par mois) ; en paiement mensuel, Basic passe à 21 € HT et Smart à 45 € HT."
    if "Grow (249 €" not in t:
        t = t.replace("Finom 30 jours d'essai sur ses formules payantes.", "Finom 30 jours d'essai sur ses formules payantes." + note, 1)
        t = t.replace("vérifiés le <strong>18 décembre 2026</strong>, hors taxes.", "vérifiés le <strong>18 décembre 2026</strong>, hors taxes ; Qonto, Shine et Finom revérifiés le <strong>%s</strong>." % DATE, 1)
    t, ajout = maj_questions(t, questions())
    if ajout:
        m = re.search(r'<div class="faq"><h2>❓ Questions fréquentes</h2>', t)
        items = "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % x for x in ajout)
        t = t[:m.end()] + items + t[m.end():]
        t = faq_ld(t, ajout)
    t = cartes_autres(t)
    open(MAIN, "w", encoding="utf-8").write(t)
    return t


def filles(t_main):
    bloc = re.search(r'<div id="en-bref".*?(?=\s*<h2 id="tableau">)', t_main, re.S).group(0)
    noms = [x.strip() for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', bloc)]
    for f, kind in FILLES.items():
        t = open(f, encoding="utf-8").read()
        extra = ('<!--cp-fille-->\n<h2 id="cout">Coût selon le nombre d\'opérations</h2>\n<p>Coût mensuel HT de quatre des cinq premiers du classement selon le nombre de virements et prélèvements, avec la formule la moins chère à chaque volume. Finom, cinquième, compte en montant : virements et prélèvements sortants gratuits jusqu\'à 2 500 € par mois en Solo (0 €), 25 000 € en Basic (17 € HT).</p>\n'
                 + tableau()
                 + ('<p><strong>Dépôt de capital :</strong> 69 € chez Qonto ; gratuit en agence chez Pro by Crédit Agricole et L by LCL Pro ; pack dès 69 € HT chez Shine. Le certificat de dépôt est exigé pour l\'immatriculation de la société.</p>\n' if kind == "societe" else "")
                 + ('<p><strong>Auto-entrepreneur :</strong> un compte dédié devient obligatoire au-delà de 10 000 € de chiffre d\'affaires deux années de suite. Deux formules sont à 0 € par mois : Finom Solo (virements sortants gratuits jusqu\'à 2 500 € par mois) et Shine Free (3 opérations incluses).</p>\n' if kind == "ae" else "")
                 + '<p style="color:var(--gray-600);font-size:.9rem;">Grilles officielles vérifiées le %s. Les onze comptes comparés sur huit critères, les sources et la simulation par profil sont dans le <a href="/comparatifs/comptes-pro.html">comparatif complet des comptes pro</a>.</p>\n<!--/cp-fille-->\n' % DATE)
        t = re.sub(r"<!--cp-fille-->.*?<!--/cp-fille-->\n", "", t, flags=re.S)
        t = re.sub(r'<div id="en-bref".*?(?=<div class="faq">)', lambda x: bloc + "\n" + extra, t, count=1, flags=re.S)
        t = re.sub(r'(<p class="updated">🗓️ Mis à jour le )[^—<]*', r"\g<1>%s " % DATE, t, count=1)
        t = t.replace("Qonto, Shine et Blank proposent", "Qonto et Shine proposent")
        def ld(x):
            try: d = json.loads(x.group(1))
            except Exception: return x.group(0)
            if d.get("@type") == "ItemList":
                d["itemListElement"] = [{"@type": "ListItem", "position": i, "name": n} for i, n in enumerate(noms, 1)]
                return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
            return x.group(0)
        t = re.sub(JSON_LD, ld, t, flags=re.S)
        open(f, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    pages_offres()
    filles(principale())
    methodologie()
    print("comptes pro : page principale étoffée, %d pages filles mises à jour" % len(FILLES))
