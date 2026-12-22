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
DATE = "21 décembre 2026"
FILLES = {
    "comparatifs/meilleur-compte-pro.html": None,
    "comparatifs/banque-pro-en-ligne.html": None,
    "comparatifs/compte-pro-auto-entrepreneur.html": "ae",
    "comparatifs/compte-pro-sasu.html": "societe",
    "comparatifs/compte-pro-sas.html": "societe",
}
# (formule, prix HT/mois en annuel, opérations SEPA incluses, prix de l'opération au-delà)
GRILLES = {
    "Qonto": [("Basic", 9, 30, 0.20), ("Smart", 19, 100, 0.20), ("Premium", 39, 200, 0.10), ("Essential", 49, 250, 0.15), ("Business", 109, 500, 0.15), ("Enterprise", 199, 10000, 0.10)],
    "Shine": [("Free", 0, 3, 0.50), ("Start", 9, 30, 0.20), ("Plus", 20, 150, 0.20), ("Business", 45, 300, 0.20)],
}
ATTENDU = ["Basic</td><td>9 €", "Smart</td><td>19 €", "Premium</td><td>39 €", "Start</td><td>9 €", "Plus</td><td>20 €", "Business</td><td>45 €"]
NOTICE = ('<div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum est rémunéré par certaines des marques présentées, sous forme de commission ou de partenariat commercial. '
          'Les notes sont établies selon notre <a href="/methodologie.html">méthodologie</a>.</div>')
JSON_LD = r'<script type="application/ld\+json">(.*?)</script>'


def eur(x):
    s = ("%.2f" % x).replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def cout(marque, n):
    f, c = min(((p[0], p[1] + max(0, n - p[2]) * p[3]) for p in GRILLES[marque]), key=lambda x: x[1])
    return f, round(c + 1e-9, 2)


def seuil(a, b):
    """Nombre d'opérations à partir duquel la formule b devient moins chère que la formule a."""
    n = a[2]
    while a[1] + max(0, n - a[2]) * a[3] <= b[1] + max(0, n - b[2]) * b[3] and n < 100000:
        n += 1
    return n


def tableau():
    lig = ""
    for n in (3, 10, 20, 30, 50, 80, 120, 200, 300, 500):
        (fq, cq), (fs, cs) = cout("Qonto", n), cout("Shine", n)
        best = "Égalité" if abs(cq - cs) < 0.005 else ("Shine" if cs < cq else "Qonto")
        lig += "<tr><td><strong>%d</strong></td><td>%s (%s)</td><td>%s (%s)</td><td>%s</td></tr>" % (n, eur(cq), fq, eur(cs), fs, best)
    return ('<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Virements et prélèvements SEPA par mois</th><th>Qonto</th><th>Shine</th><th>Le moins cher</th></tr></thead><tbody>%s</tbody></table></div>\n' % lig)


def bloc_plus():
    q, s = GRILLES["Qonto"], GRILLES["Shine"]
    return ("<!--cp-plus-->\n"
        '      <h2 id="seuils">📊 Quel compte pro est le moins cher selon votre nombre d\'opérations ?</h2>\n'
        '      <p>Qonto et Shine facturent à l\'opération : une formule, un nombre de virements et prélèvements SEPA inclus, puis un prix à l\'unité. Le tableau retient pour chacun la formule la moins chère à chaque volume, opérations hors forfait comprises.</p>\n      '
        + tableau() +
        '      <p style="color:var(--gray-500);font-size:.85rem;">Prix HT par mois en facturation annuelle, grilles officielles vérifiées le %s. Le calcul porte sur les opérations SEPA seules : le nombre de cartes, d\'utilisateurs et les options peuvent justifier une formule supérieure.</p>\n'
        '      <h3>Les seuils de bascule</h3>\n      <ul>\n'
        '      <li><strong>Shine Free</strong> (0 €, 3 opérations puis 0,50 € HT) reste le moins cher jusqu\'à %d opérations par mois ; à partir de <strong>%d opérations</strong>, Shine Start (9 € HT) coûte moins.</li>\n'
        '      <li><strong>Shine Start</strong> cède la place à Shine Plus (20 € HT, 150 opérations) à partir de <strong>%d opérations</strong>, et Plus à Business (45 € HT, 300 opérations) à partir de %d.</li>\n'
        '      <li><strong>Qonto Basic</strong> (9 € HT, 30 opérations puis 0,20 €) cède la place à Qonto Smart (19 € HT, 100 opérations) à partir de <strong>%d opérations</strong> ; Smart à Premium (39 € HT, 200 opérations puis 0,10 €) à partir de %d.</li>\n'
        '      <li><strong>Jusqu\'à 30 opérations</strong>, Qonto Basic et Shine Start sont à égalité à 9 € HT. De 31 à 85 opérations, ils restent à égalité. Ensuite Shine est moins cher (%s contre %s à 120 opérations, %s contre %s à 300), puis Qonto repasse devant à fort volume (%s contre %s à 500 opérations).</li>\n'
        '      <li><strong>Finom</strong> ne compte pas les opérations mais le montant des virements sortants : gratuits jusqu\'à 2 500 € par mois en Solo (0 €), 25 000 € en Basic (17 € HT), 50 000 € en Smart (37 € HT).</li>\n      </ul>\n'
        '      <h2 id="statuts">🧾 Quel compte pro pour quel statut ?</h2>\n'
        '      <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Statut</th><th>Ce qui compte</th><th>Les chiffres à connaître</th><th>Notre page</th></tr></thead><tbody>'
        '<tr><td><strong>Auto-entrepreneur</strong></td><td>Un compte dédié devient obligatoire au-delà de 10 000 € de chiffre d\'affaires deux années de suite. Peu d\'opérations : une formule à 0 € peut suffire.</td><td>Shine Free : 0 €, 3 opérations incluses. Finom Solo : 0 €, virements sortants gratuits jusqu\'à 2 500 € par mois. Qonto Basic et Shine Start : 9 € HT, 30 opérations.</td><td><a href="/comparatifs/compte-pro-auto-entrepreneur.html">Compte pro auto-entrepreneur</a></td></tr>'
        '<tr><td><strong>SASU, EURL</strong></td><td>Le dépôt de capital et l\'attestation, nécessaires à l\'immatriculation.</td><td>Dépôt de capital : 69 € chez Qonto ; pack dès 69 € HT chez Shine, ou dès 108 € HT avec 12 mois de compte ; gratuit en agence chez Pro by Crédit Agricole.</td><td><a href="/comparatifs/compte-pro-sasu.html">Compte pro pour SASU</a></td></tr>'
        '<tr><td><strong>SAS, SARL avec associés ou salariés</strong></td><td>Le nombre de cartes et d\'accès inclus.</td><td>Qonto Essential (49 € HT) : 5 cartes physiques, utilisateurs illimités, 250 opérations. Shine Business (45 € HT) : 5 cartes, accès illimités, 300 opérations.</td><td><a href="/comparatifs/compte-pro-sas.html">Compte pro pour SAS</a></td></tr>'
        '<tr><td><strong>Commerçant qui encaisse par carte</strong></td><td>Le coût du terminal ajouté à celui du compte.</td><td>Terminal Qonto : 0,7 %% par paiement, avec un compte dès 9 € HT par mois.</td><td><a href="/comparatifs/terminaux-paiement.html">Comparatif des terminaux de paiement</a></td></tr>'
        '</tbody></table></div>\n'
        % (DATE, seuil(s[0], s[1]) - 1, seuil(s[0], s[1]), seuil(s[1], s[2]), seuil(s[2], s[3]), seuil(q[0], q[1]), seuil(q[1], q[2]),
           eur(cout("Shine", 120)[1]), eur(cout("Qonto", 120)[1]), eur(cout("Shine", 300)[1]), eur(cout("Qonto", 300)[1]), eur(cout("Qonto", 500)[1]), eur(cout("Shine", 500)[1]))
        + section_notes() + "      <!--/cp-plus-->\n")


def questions():
    q, s = GRILLES["Qonto"], GRILLES["Shine"]
    return [("À partir de combien d'opérations faut-il passer de Qonto Basic à Qonto Smart ?", "À partir de %d virements et prélèvements SEPA par mois. En dessous, Basic (9 € HT, 30 opérations puis 0,20 €) reste moins cher ; au-delà, Smart (19 € HT, 100 opérations) l'emporte." % seuil(q[0], q[1])),
            ("Shine Free ou Shine Start ?", "Shine Free (0 €, 3 opérations puis 0,50 € HT) est moins cher jusqu'à %d opérations par mois. À partir de %d, Shine Start (9 € HT, 30 opérations, 1 carte physique) coûte moins." % (seuil(s[0], s[1]) - 1, seuil(s[0], s[1]))),
            ("Combien coûte un compte pro pour 50 opérations par mois ?", "%s HT chez Qonto (%s) et %s HT chez Shine (%s), opérations hors forfait comprises." % (eur(cout("Qonto", 50)[1]), cout("Qonto", 50)[0], eur(cout("Shine", 50)[1]), cout("Shine", 50)[0]))]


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
    dict(nom="Wise Business", logo="wise.png", go="/go/wise-business", url="https://wise.com/fr/pricing/business", tags=["Multidevise", "Sans abonnement"], prix="0 € par mois · 60 € à l'ouverture",
         desc="Compte multidevise sans abonnement : virements dès 0,2 % selon la devise, conversion dès 0,2 %.",
         t=(8.5, "0 € d'abonnement, 60 € à l'ouverture (5 € par mois sur un an), frais de virement variables selon la devise"),
         p=(7.5, "5 fonctions sur 10 : carte, connexion comptable, encaissement par carte, accès équipe, comptes en devises"),
         s=(8, "chat, e-mail et téléphone ; horaires non indiqués"),
         c=(7.5, "grille publique, établissement de paiement agréé en Belgique (fonds cantonnés, pas de garantie des dépôts), IBAN belge, sans abonnement")),
    dict(nom="Vivid Business", logo="vivid.png", go="/go/vivid-business", url="https://vivid.money/fr-fr/business/plans/", tags=["Indépendants", "Facturation"], prix="Standard 0 € · Prime 6,90 €",
         desc="Virements SEPA sortants gratuits, cartes virtuelles et physiques gratuites, facturation incluse.",
         t=(10, "formule Standard à 0 €, virements SEPA sortants et cartes gratuits"),
         p=(8.5, "7 sur 10 : cartes physiques et virtuelles, facturation, export comptable, liens de paiement, accès équipe, comptes en devises"),
         s=(8, "chat et e-mail, 24 h/24 et 7 j/7 ; pas de téléphone indiqué"),
         c=(9, "grille publique, établissement de monnaie électronique (fonds cantonnés), IBAN français, 2 mois d'essai")),
    dict(nom="Revolut Business", logo="revolut.png", go="/go/revolut-business", url=None, tags=["International", "Équipe"], prix="Basique 10 € par mois",
         desc="10 virements domestiques par mois puis 0,20 €, change au taux interbancaire jusqu'à 1&nbsp;000&nbsp;€ par mois.",
         t=(8.5, "Basique 10 € + 10 virements hors forfait à 0,20 € = 12 €"),
         p=(8.5, "7 sur 10 : cartes physiques et virtuelles, facturation, connexion comptable, terminal et liens de paiement, accès équipe, comptes en devises"),
         s=(8, "chat dans l'application et e-mail, en français 24 h/24 et 7 j/7 ; pas de téléphone indiqué"),
         c=(10, "grille publique, banque (Revolut Bank S.A., garantie des dépôts), IBAN français, abonnement mensuel modifiable à tout moment")),
    dict(nom="Pro by Crédit Agricole", logo=None, go="/go/pro-credit-agricole", url="https://pro.credit-agricole.fr/tarifs", tags=["Agences", "Dépôt de capital"], prix="Liberté 10 € · Essentiel 25 €",
         desc="Compte en ligne adossé aux agences : dépôt de capital gratuit, chèques et espèces en agence.",
         t=(8.5, "Liberté 10 € + 10 opérations hors forfait à 0,50 € = 15 €"),
         p=(9, "8 sur 10 : carte, facturation (Kolecto), relevés au format comptable, solutions d'encaissement, dépôt de capital, accès multiples, chèques, espèces"),
         s=(8, "e-mail et tchat, conseiller dédié dès Essentiel, plus de 6 000 agences ; horaires non indiqués"),
         c=(10, "grille publique, banque, IBAN français, sans engagement")),
    dict(nom="Hello bank! Pro", logo="hellobank.png", go="/go/hello-bank-pro", url="https://www.hellobankpro.fr/", tags=["Indépendants", "Chèques et espèces"], prix="Offre unique 10,90 € HT",
         desc="Virements et prélèvements illimités en France, chèques et espèces dans les automates BNP Paribas.",
         t=(8.5, "offre unique à 10,90 € HT, virements et prélèvements illimités"),
         p=(7.5, "5 sur 10 : carte, devis et factures, terminal, chèques, espèces"),
         s=(9, "téléphone et chat, conseillers du lundi au samedi de 8 h à 20 h"),
         c=(8.5, "prix public, banque (BNP Paribas), IBAN français ; engagement non indiqué")),
    dict(nom="Manager.one", logo=None, go="/go/manager-one", url="https://www.manager.one/fr/tarifs/", tags=["Forfait unique", "Cartes illimitées"], prix="29,99 € par mois",
         desc="100 virements SEPA sortants par mois, cartes illimitées, compte de dépôt de capital inclus.",
         t=(6.5, "29,99 € par mois, prix absent du corps de la page tarifs"),
         p=(8.5, "7 sur 10 : cartes physiques et virtuelles, exports comptables, terminal, dépôt de capital, utilisateurs illimités, chèques"),
         s=(6, "canaux et horaires non indiqués sur la page tarifs"),
         c=(7, "grille partielle, banque (Banque Wormser Frères), IBAN français ; engagement non indiqué")),
    dict(nom="Memo Bank", logo=None, go="/go/memo-bank", url="https://memo.bank/tarifs", tags=["PME et ETI"], prix="Dès 449 € HT par mois",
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
    _a["note"] = note(_a)
AUTRES.sort(key=lambda a: -a["note"])
NOTE_RANG = ('<p class="rank-note" data-cp="1" style="font-size:.85rem;color:var(--gray-500);margin-top:12px;">Qonto, Shine et Finom gardent leur note Selectum. '
             'Les comptes 4 à 10 sont notés <strong>sur documentation</strong> : même pondération, mais à partir des seuls sites officiels, sans ouverture de compte ni test du support. '
             'Ils sont classés entre eux par note. <a href="/comparatifs/comptes-pro.html#notes">Détail des notes et barème</a>.</p>')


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
    """Ajoute les cartes 4 à 10 dans le classement de la page principale, et leurs liens /go/."""
    cartes = "<!--cp-cartes-->"
    for i, a in enumerate(AUTRES, 4):
        nom = a["nom"]
        img = ('<img width="104" height="60" src="/assets/logos/%s" alt="%s" loading="lazy">' % (a["logo"], nom)) if a["logo"] else ('<span style="font-weight:800;font-size:.95rem;color:var(--gray-900);text-align:center;line-height:1.2;">%s</span>' % nom)
        cartes += ('<div class="offer-card">\n          <div class="offer-rank">%d</div>\n          <div class="offer-logo brand">%s</div>\n          <div class="offer-info">\n            <div class="offer-name">%s</div>\n            <div class="offer-desc">%s</div>\n'
                   '            <div class="offer-tags">%s<span class="offer-tag price-tag">💶 %s</span><span class="offer-tag" style="background:#f1f5f9;color:#475569;">Note sur documentation</span></div>\n          </div>\n'
                   '          <div class="offer-score-mini"><b>%s</b><span>/10</span></div><div class="offer-buy"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a></div>\n        </div>'
                   % (i, img, nom, a["desc"], "".join('<span class="offer-tag">%s</span>' % x for x in a["tags"]), a["prix"], ("%.1f" % a["note"]).replace(".", ","), a["go"]))
    cartes += "<!--/cp-cartes-->"
    t = re.sub(r"<!--cp-cartes-->.*?<!--/cp-cartes-->", "", t, flags=re.S)
    t = re.sub(r'\s*<p class="rank-note" data-cp="1".*?</p>', "", t, flags=re.S)
    m = re.search(r'(</div>)(</div>)(\s*)(?=<h2 id="tableau">)', t)
    t = t[:m.start(2)] + cartes + m.group(2) + "\n      " + NOTE_RANG + m.group(3) + t[m.end():]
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
    r = open("_redirects", encoding="utf-8").read()
    for a in AUTRES:
        if a["url"] and not re.search(r"^%s\s" % re.escape(a["go"]), r, re.M):
            r = r.rstrip("\n") + "\n%-22s %s 302\n" % (a["go"], a["url"])
    open("_redirects", "w", encoding="utf-8").write(r)
    return t


def methodologie():
    f = "methodologie.html"; t = open(f, encoding="utf-8").read()
    bloc = ('<!--notes-doc--><h2 id="notes-documentation">Notes sur documentation</h2>\n<p>Quand une marque n\'a pas encore fait l\'objet d\'un parcours réel, sa note est établie <strong>sur documentation</strong> : même pondération, mais à partir des seules informations publiées sur son site officiel (grille tarifaire, fonctions, canaux du service client, statut réglementaire). '
            'L\'application, l\'ergonomie et la réactivité du support ne sont alors pas évaluées. Ces notes sont signalées par la mention « Note sur documentation », et leur barème est publié sur la page concernée, par exemple pour les <a href="/comparatifs/comptes-pro.html#notes">comptes pro</a>.</p><!--/notes-doc-->\n\n')
    t = re.sub(r"<!--notes-doc-->.*?<!--/notes-doc-->\n\n", "", t, flags=re.S)
    t = t.replace('<h2 id="affiliation">', bloc + '<h2 id="affiliation">', 1)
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
    if 'data-sommaire="1"' not in t:
        t = t.replace('<div id="en-bref"', '<p data-sommaire="1" style="font-size:.9rem;color:var(--gray-600);"><strong>Sur cette page :</strong> <a href="#classement">classement</a> · <a href="#tableau">tarifs par formule</a> · <a href="#simulation-cout">coût par profil</a> · <a href="#seuils">le moins cher selon le volume</a> · <a href="#statuts">par statut</a> · <a href="#notes">détail des notes</a> · <a href="#comparatif-detaille">10 comptes sur 8 critères</a> · <a href="#sources">sources</a></p>\n      <div id="en-bref"', 1)
    if '#notes">détail des notes' not in t:
        t = t.replace('<a href="#statuts">par statut</a> · <a href="#comparatif-detaille">', '<a href="#statuts">par statut</a> · <a href="#notes">détail des notes</a> · <a href="#comparatif-detaille">', 1)
    t = re.sub(r'<div class="affiliate-notice">.*?</div>', lambda x: NOTICE, t, count=1, flags=re.S)
    t = t.replace("Tableau comparatif des tarifs (vérifié le 18 décembre 2026)", "Tableau comparatif des tarifs (vérifié le %s)" % DATE)
    t = t.replace("Tarifs relevés sur les grilles officielles le 18 décembre 2026", "Tarifs Qonto, Shine et Finom vérifiés sur les grilles officielles le %s" % DATE)
    t = t.replace("Tarifs par formule relevés sur les grilles officielles le 18 décembre 2026.", "Tarifs par formule vérifiés sur les grilles officielles le %s." % DATE)
    t = re.sub(r'(<p class="updated">🗓️ Mis à jour le )[^—<]*', r"\g<1>%s " % DATE, t, count=1)
    note = " Finom vend aussi deux formules pour les équipes, Pro (119 € HT par mois) et Grow (249 € HT par mois) ; en paiement mensuel, Basic passe à 21 € HT et Smart à 45 € HT."
    if "Grow (249 €" not in t:
        t = t.replace("Finom 30 jours d'essai sur ses formules payantes.", "Finom 30 jours d'essai sur ses formules payantes." + note, 1)
        t = t.replace("vérifiés le <strong>18 décembre 2026</strong>, hors taxes.", "vérifiés le <strong>18 décembre 2026</strong>, hors taxes ; Qonto, Shine et Finom revérifiés le <strong>%s</strong>." % DATE, 1)
    ajout = [(a, b) for a, b in questions() if a not in t]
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
        extra = ('<!--cp-fille-->\n<h2 id="cout">Coût selon le nombre d\'opérations</h2>\n<p>Coût mensuel HT de Qonto et de Shine selon le nombre de virements et prélèvements SEPA, avec la formule la moins chère à chaque volume. Finom compte en montant : virements sortants gratuits jusqu\'à 2 500 € par mois en Solo (0 €), 25 000 € en Basic (17 € HT).</p>\n'
                 + tableau()
                 + ('<p><strong>Dépôt de capital :</strong> 69 € chez Qonto ; pack dès 69 € HT chez Shine, ou dès 108 € HT avec 12 mois de compte. Le certificat de dépôt est exigé pour l\'immatriculation de la société.</p>\n' if kind == "societe" else "")
                 + ('<p><strong>Auto-entrepreneur :</strong> un compte dédié devient obligatoire au-delà de 10 000 € de chiffre d\'affaires deux années de suite. Deux formules sont à 0 € par mois : Shine Free (3 opérations incluses) et Finom Solo.</p>\n' if kind == "ae" else "")
                 + '<p style="color:var(--gray-600);font-size:.9rem;">Grilles officielles vérifiées le %s. Les dix comptes comparés sur huit critères, les sources et la simulation par profil sont dans le <a href="/comparatifs/comptes-pro.html">comparatif complet des comptes pro</a>.</p>\n<!--/cp-fille-->\n' % DATE)
        t = re.sub(r"<!--cp-fille-->.*?<!--/cp-fille-->\n", "", t, flags=re.S)
        t = re.sub(r'<div id="en-bref".*?(?=<div class="faq">)', lambda x: bloc + "\n" + extra, t, count=1, flags=re.S)
        t = re.sub(r'<div class="affiliate-notice">.*?</div>', lambda x: NOTICE, t, count=1, flags=re.S)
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
    filles(principale())
    methodologie()
    print("comptes pro : page principale étoffée, %d pages filles mises à jour" % len(FILLES))
