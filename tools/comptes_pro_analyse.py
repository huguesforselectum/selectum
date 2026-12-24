#!/usr/bin/env python3
"""Comparatif comptes pro : analyse poussée de la page mère (22/12/2026, demande de Hugues : « vraiment dingos »).

    python3 tools/comptes_pro_analyse.py      (après comptes_pro_plus.py et comptes_pro_fonctions.py ; idempotent)

- section « Notre analyse » (#analyse) posée avant les sources : où est l'argent (banque ou établissement de paiement),
  les frais hors prix mensuel, trois calculs que les grilles ne font pas, une fiche par compte ;
- tableau détaillé : plus aucune case « — » (consigne de Hugues : pas de case vide, chercher davantage) ;
- quatre questions ajoutées à la FAQ (visibles et données structurées) ;
- avis/qonto.html : Qonto est désormais agréé établissement de crédit (sa page de tarifs), l'ancienne réponse est corrigée.

Sources lues le 22/12/2026 : pages de tarifs officielles (Qonto, Pro by Crédit Agricole, Revolut Business, L by LCL Pro,
Finom et sa grille détaillée, Vivid Business, Hello bank! Pro, Wise Business, Manager.one, Memo Bank), aide en ligne
Revolut Business (formes juridiques acceptées). Aucun chiffre estimé : les calculs partent des taux et prix affichés.
"""
import json, re, sys
sys.path.insert(0, "tools")
import comptes_pro_plus as C

MAIN = "comparatifs/comptes-pro.html"
DATE = C.DATE


def eur(x): return C.eur(x)
def table(head, rows, petit=False):
    return ('<div class="comparison-table-wrap"><table class="comparison-table"%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>\n'
            % (' style="font-size:.9rem;"' if petit else "", "".join("<th>%s</th>" % h for h in head), "".join("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>" for r in rows)))


# ---- 1. Où est l'argent
ARGENT = [
    ("Qonto", "Établissement de crédit agréé par la BCE, supervisé par l'ACPR (Qonto SA)", "Dépôts couverts par le FGDR jusqu'à 100 000 € par déposant"),
    ("Pro by Crédit Agricole", "Banque : caisses régionales de Crédit Agricole", "Garantie des dépôts d'une banque française (FGDR, 100 000 € par déposant)"),
    ("Revolut Business", "Établissement de crédit agréé par l'ACPR et la BCE (Revolut Bank S.A.)", "FGDR jusqu'à 100 000 € par déposant"),
    ("L by LCL Pro", "Banque : LCL", "Garantie des dépôts d'une banque française (FGDR, 100 000 € par déposant)"),
    ("Finom", "Établissement de monnaie électronique agréé par la Banque des Pays-Bas (Finom Payments B.V.)", "Fonds cantonnés, détenus chez BNP Paribas par une fondation de sauvegarde ; pas de garantie des dépôts bancaire"),
    ("Vivid Business", "Établissement de monnaie électronique luxembourgeois (Vivid Money S.A.)", "Fonds cantonnés"),
    ("Shine", "Établissement de paiement", "Fonds cantonnés"),
    ("Hello bank! Pro", "Banque : BNP Paribas", "Garantie des dépôts d'une banque française (FGDR, 100 000 € par déposant)"),
    ("Wise Business", "Établissement de paiement agréé en Belgique", "Fonds cantonnés ; IBAN belge"),
    ("Manager.one", "Banque : Banque Wormser Frères", "Garantie des dépôts d'une banque française (FGDR, 100 000 € par déposant)"),
    ("Memo Bank", "Établissement de crédit agréé par la BCE, contrôlé par l'ACPR", "Garantie des dépôts d'une banque française (FGDR, 100 000 € par déposant)"),
]
# ---- 2. Ce qui se paie en plus du prix mensuel
EN_PLUS = [
    ("Qonto", "Chèque : 2 € l'unité au-delà du forfait (aucun compris en Basic) · prélèvement émis vers vos clients : 0,40 € en Basic et Smart · virement SWIFT sortant : 0,8 %, minimum 5 € · découvert : TAEG de 17,5 % · dépôt de capital : 69 €"),
    ("Pro by Crédit Agricole", "Opération hors forfait : 0,50 € (0,30 € en Intégral) · dépôt de chèques ou d'espèces : 2 € avec Liberté · carte plafonnée à 3 000 € de paiements par mois avec Liberté · paiements et retraits à l'étranger hors forfait"),
    ("Revolut Business", "Retrait au distributeur : 2 % · change hors quota : 0,6 %, et 1 % en dehors des heures de marché · virement international : 5 € (aucun compris en Basique) · carte Metal : 57,99 € · outil Dépenses : 8 € par personne et par mois"),
    ("L by LCL Pro", "Opération hors forfait : 0,40 € · retrait : 2 compris par mois, puis 2 € · paiement en devise : 1,9 % · découvert : TEG de 15 %, après étude du dossier"),
    ("Finom", "Sorties au-delà du montant gratuit : 0,3 % en Solo, dans la limite de 150 € par virement · retraits : 1 % jusqu'à 500 € par mois en Solo, 3 % ensuite · paiement en devise : 3 % en Solo, 2 % au-delà de 500 € en Basic · paiement international : 5 € plus 1 % en Solo · solde négatif : 1 € par jour"),
    ("Vivid Business", "Retraits : gratuits jusqu'à 200 € par mois en Basic, 500 € en Pro, puis 1 % · paiement en devise : 1 % · virement SWIFT : 5 € au-delà du quota"),
    ("Shine", "Opération hors forfait : 0,50 € HT en Free, 0,20 € HT ensuite · carte physique : 7 € HT en option avec Free · dépôt d'espèces : 2 à 5 % · chèque : 2 € HT (5 € en Free) · paiement hors zone euro : 2,5 % à 1 %"),
    ("Hello bank! Pro", "Facilité de caisse : 1 550 € au plus, 15 jours sur 30 · crédit professionnel : jusqu'à 50 000 €, après 6 mois de compte"),
    ("Wise Business", "Ouverture : 60 € une fois · retraits : gratuits jusqu'à 250 € par mois, puis 2,69 % · virement SWIFT reçu en euros : 2,39 € · carte supplémentaire : 4 €"),
    ("Manager.one", "Chèque : 5 remises comprises par an, puis 20 € par chèque · paiement et retrait hors zone euro : 2,5 % · virement international : 0,05 %, minimum 19 € · virement non SEPA reçu : 19 € · retrait : 2 compris par mois, puis 2 €"),
    ("Memo Bank", "Dès 449 € HT par mois : formule Core sans engagement, formule Scale avec engagement annuel · cartes, financements et virements internationaux sur devis"),
]
# ---- 3. Trésorerie : (compte et formule, abonnement mensuel, [(mois, taux %)], condition)
MONTANT = 20000
TRESO = [
    ("Vivid Business Prime", 6.90, [(5, 5.5), (7, 2.5)], "5,5 % pendant 5 mois, puis 2,5 % ; plafond de 50 000 €"),
    ("Finom Basic", 17, [(5, 5.0), (7, 1.25)], "5 % pendant 5 mois, puis 1,25 %"),
    ("Hello bank! Pro", 10.90, [(12, 2.5)], "Livret professionnel à 2,5 % brut jusqu'à 50 000 €"),
    ("Qonto Smart", 19, [(2, 5.0), (10, 1.5)], "5 % pendant 2 mois, puis 1,5 % ; 5 opérations par mois requises, plafond de 50 000 €"),
    ("Revolut Business Basique", 10, [(12, 1.25)], "1,25 % brut, taux variable"),
]
def interets(t): return round(sum(MONTANT * taux / 100 * mois / 12 for mois, taux in t[2]) + 1e-9, 2)
# ---- 4. Une fiche par compte : (nom, à savoir, pour qui)
FICHES = [
    ("Qonto", "Qonto est agréé établissement de crédit : les dépôts sont couverts par le FGDR jusqu'à 100 000 €. Il propose un découvert (TAEG de 17,5 %, sous réserve d'éligibilité) et un paiement fractionné à partir de 0,62 % par mois. Basic ne comprend aucun chèque ; au-delà du forfait, chaque chèque coûte 2 €. Un prélèvement émis vers vos clients coûte 0,40 € en Basic et Smart.",
     "indépendants et sociétés qui veulent un seul outil pour le compte, la facturation, le terminal de paiement et le dépôt de capital."),
    ("Pro by Crédit Agricole", "Le tarif d'Intégral (75 € HT) est celui de la Caisse régionale Nord Est : il varie d'une caisse à l'autre. Liberté plafonne la carte à 3 000 € de paiements par mois et facture 2 € chaque dépôt de chèques ou d'espèces. Avec Essentiel et Intégral, les chèques émis comptent dans le forfait d'opérations. Découvert et financement se demandent en agence.",
     "commerçants et professionnels qui déposent des chèques et des espèces et veulent une agence."),
    ("Revolut Business", "Le compte est tenu par Revolut Bank S.A., établissement de crédit : les dépôts sont couverts par le FGDR. Chaque retrait au distributeur coûte 2 %. Le change au taux interbancaire s'arrête à 1 000 € par mois en Basique, puis coûte 0,6 %, et 1 % en dehors des heures de marché. Basique ne comprend aucun virement international (5 € l'un). Ni chèques ni espèces. Le dépôt de capital passe par le partenaire LegalPlace. Les associations ne sont pas acceptées.",
     "sociétés qui paient et encaissent en devises, équipes qui veulent une carte par membre."),
    ("L by LCL Pro", "Une seule formule à 9 € HT, gratuite pour les clients particuliers LCL. 2 retraits compris par mois, puis 2 € l'un. Paiement par carte en devise : 1,9 %. Découvert possible après étude du dossier, au TEG de 15 %. La grille ne prévoit ni dépôt de chèques ni dépôt d'espèces, et le compte n'a qu'un utilisateur.",
     "indépendants et petites sociétés, surtout s'ils sont déjà clients LCL."),
    ("Finom", "Le compte est fourni par Finom Payments B.V., établissement de monnaie électronique néerlandais : les fonds sont cantonnés et détenus chez BNP Paribas. Solo n'est gratuit que jusqu'à 2 500 € sortants par mois et ne comprend aucune carte physique. En Solo, les retraits coûtent 1 % jusqu'à 500 € par mois puis 3 %, les paiements en devise 3 %, un paiement international 5 € plus 1 %. Un solde négatif coûte 1 € par jour.",
     "indépendants qui sortent peu d'argent (Solo) et petites sociétés qui font beaucoup de virements (Basic, 17 € HT jusqu'à 25 000 € sortants)."),
    ("Vivid Business", "Vivid Money S.A. est un établissement de monnaie électronique luxembourgeois. Le taux de 5,5 % ne dure que 5 mois : ensuite, 0,5 % en Standard (jusqu'à 10 000 €), 2,5 % en Prime, 2,6 % en Pro et 2,7 % en Pro+. Pas de dépôt de capital en France, ni chèques ni espèces. Retraits gratuits jusqu'à 200 € par mois en Basic et 500 € en Pro, puis 1 %.",
     "indépendants et sociétés déjà créées qui font beaucoup de virements SEPA et veulent rémunérer leur trésorerie."),
    ("Shine", "Free facture 0,50 € HT par opération au-delà de 3 par mois, et la carte physique y est une option à 7 € HT. Déposer des espèces coûte 2 à 5 % du dépôt, un chèque 2 € HT (5 € en Free). Le compte ne rémunère pas la trésorerie.",
     "micro-entrepreneurs et indépendants qui font moins de 22 opérations par mois (Free) ou veulent un compte simple à 9 € HT (Start)."),
    ("Hello bank! Pro", "L'offre est réservée aux entreprises unipersonnelles : entrepreneurs individuels, micro-entrepreneurs, EURL, SASU, SELASU, SELEURL, avec un seul utilisateur. Facilité de caisse de 1 550 € au plus, 15 jours sur 30 ; crédit professionnel jusqu'à 50 000 € après 6 mois de compte. L'offre à 0 € pendant 3 mois vaut pour une souscription signée au plus tard le 31 décembre 2026.",
     "indépendants seuls qui font beaucoup de virements en France et déposent chèques et espèces dans les automates BNP Paribas."),
    ("Wise Business", "L'ouverture coûte 60 € une seule fois, et l'IBAN est belge. Retraits gratuits jusqu'à 250 € par mois, puis 2,69 %. Recevoir un virement SWIFT en euros coûte 2,39 €. « Intérêts » est un placement en fonds monétaire : le capital n'est pas garanti.",
     "entreprises qui facturent ou paient en devises, en complément d'un compte principal."),
    ("Manager.one", "Le prix de 29,99 € par mois n'apparaît pas dans le corps de sa page de tarifs. 5 remises de chèques comprises par an, puis 20 € par chèque. Paiements et retraits hors zone euro : 2,5 %. Virement international : 0,05 %, minimum 19 € ; en recevoir un coûte 19 €. Le compte de dépôt et d'augmentation de capital est compris.",
     "sociétés qui veulent des cartes en nombre illimité et un forfait unique."),
    ("Memo Bank", "Banque agréée, à partir de 449 € HT par mois. La formule Core est sans engagement, la formule Scale engage sur un an avec des tarifs dégressifs. Cartes, financements et virements internationaux se chiffrent sur devis.",
     "PME et ETI à fort volume de paiements."),
]
QUESTIONS = [
    ("Qonto est-il une banque ?", "Oui. Qonto indique sur sa page de tarifs être agréé établissement de crédit par la Banque centrale européenne et supervisé par l'ACPR. Les dépôts sont couverts par le Fonds de garantie des dépôts et de résolution jusqu'à 100 000 € par déposant, et Qonto propose un découvert au TAEG de 17,5 %, sous réserve d'éligibilité."),
    ("Mon argent est-il garanti sur un compte pro en ligne ?", "Cela dépend du statut de l'établissement. Qonto, Revolut Business, L by LCL Pro, Pro by Crédit Agricole, Hello bank! Pro, Manager.one et Memo Bank sont des banques ou sont adossés à une banque : les dépôts sont couverts par le fonds de garantie jusqu'à 100 000 € par déposant. "
     "Finom, Vivid Business, Shine et Wise Business sont des établissements de paiement ou de monnaie électronique : les fonds des clients sont cantonnés, c'est-à-dire séparés de ceux de l'établissement."),
    ("Combien rapporte la trésorerie sur un compte pro ?", None),
    ("Quel compte pro accepte les espèces et les chèques ?", "Pro by Crédit Agricole accepte les dépôts de chèques et d'espèces en agence : 2 € par dépôt avec Liberté, sans frais dès Essentiel. Hello bank! Pro passe par les automates et les agences BNP Paribas. Shine accepte les espèces contre 2 à 5 % du dépôt et les chèques à 2 € HT (5 € en Free). "
     "Qonto encaisse les chèques (2 € l'unité au-delà du forfait). Les grilles de Revolut Business, Vivid Business et L by LCL Pro ne prévoient ni chèques ni espèces."),
]
# ---- 5. Les classements des autres comparateurs, lus sur leurs pages le 24/12/2026 (ordre de leur page, quatre premiers)
DATE_AUTRES = "24 décembre 2026"
AUTRES = [
    ("Tool Advisor", "https://tool-advisor.fr/blog/banque-pro-en-ligne/", ["Qonto", "Shine", "Indy", "Hello bank! Pro"]),
    ("independant.io (EURL)", "https://independant.io/banque-pro-eurl/", ["Qonto", "Shine", "Hello bank! Pro", "Finom"]),
    ("Détective Banque (sociétés)", "https://www.detective-banque.fr/meilleures-banques-en-ligne-pour-professionnels/", ["Vivid Business", "Qonto", "L by LCL Pro", "Shine"]),
    ("PayFit", "https://payfit.com/fr/fiches-pratiques/meilleurs-comptes-pro-2024/", ["Shine", "Qonto", "Hello bank! Pro", "Revolut Business"]),
    ("Digitiz", "https://digitiz.fr/banques-en-ligne-professionnelles/", ["Indy", "Shine", "Qonto", "Revolut Business"]),
    ("Moneyradar", "https://moneyradar.org/banque/meilleure-banque-pro/", ["Finom", "Shine", "Revolut Business", "Qonto"]),
]
# Notes Trustpilot lues le 24/12/2026 : (compte, note, nombre d'avis, périmètre de la page).
# Non publiées tant que Hugues n'a pas tranché (L by LCL Pro : 2,5 sur 50 avis ; Crédit Agricole : 2,3, toute la banque).
TRUSTPILOT_PUBLIE = False
TRUSTPILOT = [
    ("Qonto", "4,8", "64 000", "page Qonto"), ("Finom", "4,8", "17 000", "page Finom"), ("Vivid Business", "4,7", "32 000", "page Vivid, particuliers et professionnels"),
    ("Revolut Business", "4,7", "517 000", "page Revolut, particuliers et professionnels"), ("Shine", "4,6", "8 000", "page Shine"),
    ("Wise Business", "4,3", "309 000", "page Wise, particuliers et professionnels"), ("Wallester Business", "4,2", "310", "page Wallester"),
    ("Hello bank! Pro", "4,1", "10 000", "page Hello bank! France, particuliers et professionnels"), ("L by LCL Pro", "2,5", "50", "page L by LCL Pro"),
    ("Pro by Crédit Agricole", "2,3", "5 000", "page Crédit Agricole, toute la banque ; pas de page propre à l'offre"), ("Manager.one", "2,3", "32", "page Manager.one"),
    ("Memo Bank", "2,9", "2", "page Memo Bank"),
]


def autres():
    cites = {}
    for _, _, top in AUTRES:
        for n in top: cites[n] = cites.get(n, 0) + 1
    partout = [n for n, k in cites.items() if k == len(AUTRES)]
    rares = sorted(((n, k) for n, k in cites.items() if n in ("Pro by Crédit Agricole", "L by LCL Pro", "Vivid Business", "Finom", "Revolut Business")), key=lambda x: -x[1])
    h = ('      <h3>5. Ce que classent les autres comparateurs</h3>\n'
         '      <p>Pour situer notre classement, nous avons relevé les quatre premiers comptes de six autres comparatifs, dans l\'ordre de leur page, le %s.</p>\n      ' % DATE_AUTRES
         + table(["Comparatif", "1<sup>er</sup>", "2<sup>e</sup>", "3<sup>e</sup>", "4<sup>e</sup>"],
                 [['<a href="%s" target="_blank" rel="nofollow noopener">%s</a>' % (u, n)] + top for n, u, top in AUTRES], True)
         + '      <p>%s figurent dans les quatre premiers des six classements. %s. Pro by Crédit Agricole n\'apparaît dans les quatre premiers d\'aucun des six : chacun pondère ses critères à sa façon, et notre barème est détaillé dans la <a href="/methodologie.html">méthodologie</a>.</p>\n'
         % (" et ".join(partout), " ; ".join("%s y figure %s" % (n, "une fois" if k == 1 else "%d fois" % k) for n, k in rares)))
    if TRUSTPILOT_PUBLIE:
        h += ('      <p><strong>Les notes des clients sur Trustpilot</strong>, relevées le %s :</p>\n      ' % DATE_AUTRES
              + table(["Compte", "Note sur 5", "Nombre d'avis", "Page notée"], [["<strong>%s</strong>" % a, b, "environ " + c if len(c) > 3 else c, d] for a, b, c, d in TRUSTPILOT], True))
    return h


# ---- Tableau détaillé : cases complétées (colonne, contenu)
CASES = {
    "Finom": {"Encaissement": "Lien de paiement intégré à chaque facture", "Dépôt de capital": "Offre « Sociétés en formation » ; prix non affiché",
              "Comptabilité": "Plus de 30 intégrations comptables · rapprochement des factures et des reçus", "Statuts acceptés": "Indépendants et entrepreneurs individuels, sociétés en formation, sociétés et PME"},
    "Revolut Business": {"Dépôt de capital": "Via le partenaire LegalPlace : attestation sous 24 heures, service payant", "Statuts acceptés": "Auto-entrepreneurs, professions libérales, EURL, SASU, SARL, SAS, sociétés civiles · associations non acceptées"},
    "Vivid Business": {"Dépôt de capital": "Non proposé en France", "Statuts acceptés": "Formules pour indépendants, TPE et PME"},
    "Hello bank! Pro": {"Dépôt de capital": "Non prévu dans l'offre"},
    "Wise Business": {"Dépôt de capital": "Non prévu dans l'offre", "Comptabilité": "Connexion à un logiciel de comptabilité", "Statuts acceptés": "Sociétés et entrepreneurs individuels"},
    "Pro by Crédit Agricole": {"Frais de change": "Paiements et retraits à l'étranger hors forfait, au tarif de la caisse régionale", "Statuts acceptés": "Professionnels, entrepreneurs individuels et sociétés ; ouverture en ligne ou en agence"},
    "L by LCL Pro": {"Encaissement": "Virements et prélèvements reçus ; ni chèques ni espèces dans la grille"},
    "Manager.one": {"Statuts acceptés": "Sociétés, y compris en création (compte de dépôt de capital)"},
    "Memo Bank": {"Cartes": "Cartes entreprise, sur devis", "Frais de change": "Virements internationaux, sur devis", "Dépôt de capital": "Augmentation de capital proposée",
                  "Comptabilité": "API de paiement et documentation d'intégration", "Statuts acceptés": "PME et ETI"},
}


def section():
    treso = sorted(TRESO, key=lambda t: -(interets(t) - t[1] * 12))
    lignes = [["<strong>%s</strong>" % t[0], t[3], eur(interets(t)), eur(t[1] * 12), "<strong>%s</strong>" % eur(round(interets(t) - t[1] * 12, 2))] for t in treso]
    best, last = treso[0], treso[-1]
    return ("<!--cp-analyse-->\n"
        '      <h2 id="analyse">🔎 Notre analyse : ce que les grilles ne disent pas en premier</h2>\n'
        '      <p>Le prix mensuel ne dit ni où dort votre argent, ni ce que coûtent un retrait, un chèque ou un virement hors d\'Europe. Nous avons relu les grilles détaillées des onze comptes, y compris les lignes de bas de page, le %s.</p>\n'
        '      <h3>1. Banque ou établissement de paiement : où est votre argent</h3>\n'
        '      <p>Une banque fait bénéficier ses clients de la garantie des dépôts, jusqu\'à 100 000 € par déposant. Un établissement de paiement ou de monnaie électronique doit cantonner les fonds de ses clients, c\'est-à-dire les séparer des siens ; il ne prête pas et ne propose en général pas de découvert.</p>\n      ' % DATE
        + table(["Compte", "Statut de l'établissement", "Protection des fonds"], [["<strong>%s</strong>" % a, b, c] for a, b, c in ARGENT], True) +
        '      <h3>2. Ce qui se paie en plus du prix mensuel</h3>\n      '
        + table(["Compte", "Les frais à connaître"], [["<strong>%s</strong>" % a, b] for a, b in EN_PLUS], True) +
        '      <h3>3. Trois calculs que les grilles ne font pas</h3>\n'
        '      <p><strong>Finom Solo n\'est pas toujours gratuit.</strong> Les virements et prélèvements sortants sont gratuits jusqu\'à 2 500 € par mois, puis facturés 0,3 %% de ce qui dépasse : %s pour 5 000 € sortants, %s pour 8 000 €. À partir de %s € sortants par mois, Finom Basic (17 € HT) coûte moins.</p>\n'
        '      <p><strong>La trésorerie rémunérée, une fois l\'abonnement payé.</strong> %s € laissés douze mois, aux taux affichés le %s, intérêts bruts calculés au prorata des mois :</p>\n      '
        % (eur(C.cout_finom(5000)[1]) if C.cout_finom(5000)[0] == "Solo" else eur(0.003 * 2500), eur(round(0.003 * (8000 - 2500), 2)), C.milliers(C.seuil_finom(C.FINOM[0], C.FINOM[1])), C.milliers(MONTANT), DATE)
        + table(["Compte et formule", "Taux", "Intérêts sur un an", "Abonnement sur un an", "Intérêts moins abonnement"], lignes, True) +
        '      <p style="color:var(--gray-600);font-size:.9rem;">Abonnement déduit, %s rapporte %s de plus que %s sur l\'année. Le taux de bienvenue ne dure que 2 à 5 mois : c\'est le taux qui suit, et le prix de la formule qui y donne droit, qui font l\'écart. Intérêts bruts, avant impôt ; les taux sont variables.</p>\n'
        '      <p><strong>Déposer des espèces.</strong> Pour 2 000 € d\'espèces déposés dans le mois, Shine prélève de 40 à 100 € (2 à 5 %% du dépôt). Pro by Crédit Agricole facture 2 € par dépôt avec Liberté et rien à partir d\'Essentiel (25 € HT). Hello bank! Pro passe par les automates BNP Paribas. Les grilles de Qonto, Revolut Business, Vivid Business et L by LCL Pro ne prévoient pas de dépôt d\'espèces.</p>\n'
        '      <h3>4. Compte par compte : à savoir avant d\'ouvrir</h3>\n'
        % (best[0], eur(round((interets(best) - best[1] * 12) - (interets(last) - last[1] * 12), 2)), last[0])
        + "".join('      <p><strong>%s.</strong> %s <strong>Pour qui :</strong> %s</p>\n' % f for f in FICHES)
        + autres()
        + "      <!--/cp-analyse-->\n")


def question_treso():
    t = sorted(TRESO, key=lambda t: -interets(t))
    return ("Pour %s € laissés douze mois aux taux affichés le %s : " % ("{:,}".format(MONTANT).replace(",", " "), DATE)
            + " ; ".join("%s chez %s" % (eur(interets(x)).replace("&nbsp;", " "), x[0]) for x in t)
            + ". Ces montants sont des intérêts bruts, avant impôt et avant abonnement ; les taux de bienvenue ne durent que 2 à 5 mois.")


def detaille(t):
    a, b = t.index('<h2 id="comparatif-detaille">'), t.index('<h2 id="reponses">')
    s = t[a:b]
    cols = re.findall(r"<th>(.*?)</th>", s)
    def ligne(m):
        r = m.group(0)
        cells = re.findall(r"<td>(.*?)</td>", r, re.S)
        nom = re.sub(r"<[^>]+>", "", cells[0]).strip()
        for col, val in CASES.get(nom, {}).items():
            i = cols.index(col)
            if cells[i].strip() in ("—", "", val): cells[i] = val
        return "<tr>" + "".join("<td>%s</td>" % c for c in cells) + "</tr>"
    s = re.sub(r"<tr><td><strong>.*?</tr>", ligne, s, flags=re.S)
    s = s.replace(" « — » : non indiqué sur la grille publique.", "")
    return t[:a] + s + t[b:]


def main():
    t = open(MAIN, encoding="utf-8").read()
    t = re.sub(r"<!--cp-analyse-->.*?<!--/cp-analyse-->\n", "", t, flags=re.S)
    i = t.index('<h2 id="sources">')
    i = t.rfind("\n", 0, i) + 1
    t = t[:i] + section() + t[i:]
    t = detaille(t)
    if '<a href="#analyse">' not in t:
        t = t.replace(' · <a href="#sources">sources</a></p>', ' · <a href="#analyse">notre analyse</a> · <a href="#sources">sources</a></p>', 1)
    qr = [(q, a or question_treso()) for q, a in QUESTIONS]
    t, ajout = C.maj_questions(t, qr)
    if ajout:
        m = re.search(r'<div class="faq"><h2>❓ Questions fréquentes</h2>', t)
        t = t[:m.end()] + "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % x for x in ajout) + t[m.end():]
        t = C.faq_ld(t, [(a, re.sub(r"<[^>]+>", "", b)) for a, b in ajout])
    # titre de la page : les trois premiers du classement
    t = t.replace("Comparatif (Qonto, Shine, Finom)", "Comparatif (Qonto, Pro by CA, Revolut)")
    t = t.replace("Comparatif (Qonto, Pro by Crédit Agricole, Revolut)", "Comparatif (Qonto, Pro by CA, Revolut)")
    open(MAIN, "w", encoding="utf-8").write(t)

    # avis Qonto : statut mis à jour d'après la page de tarifs de Qonto
    f = "avis/qonto.html"; a = open(f, encoding="utf-8").read()
    for old, new in (("Qonto est un établissement de paiement agréé, pas une banque : les dépôts sont cantonnés et protégés, mais sans crédit ni découvert classique.",
                      "Oui : Qonto indique être agréé établissement de crédit par la Banque centrale européenne et supervisé par l'ACPR. Les dépôts sont couverts par le fonds de garantie jusqu'à 100 000 € par déposant, et un découvert est proposé au TAEG de 17,5 %, sous réserve d'éligibilité."),
                     ("Qonto est un établissement de paiement agréé : les fonds sont cantonnés et protégés, mais il n'y a pas de crédit ni de découvert classique.",
                      "Qonto est agréé établissement de crédit : les dépôts sont couverts par le fonds de garantie jusqu'à 100 000 € par déposant, et un découvert est proposé au TAEG de 17,5 %, sous réserve d'éligibilité.")):
        a = a.replace(old, new)
    open(f, "w", encoding="utf-8").write(a)
    # avis Shine : cédé par Société Générale au danois Ageras (fin 2024), puis racheté par Cegid (annonce du 26/11/2025 ;
    # l'aide en ligne de Shine indique « Depuis novembre 2025, l'entreprise appartient au groupe Cegid »)
    f = "avis/shine.html"; a = open(f, encoding="utf-8").read()
    for old in ("Shine est un établissement de paiement (filiale de Société Générale) : dépôts cantonnés et protégés, sans crédit classique.",
                "Shine est un établissement de paiement, propriété du groupe danois Ageras depuis sa cession par Société Générale : dépôts cantonnés et protégés, sans crédit classique."):
        a = a.replace(old, "Shine est un établissement de paiement, qui appartient au groupe Cegid depuis son rachat annoncé en novembre 2025 : dépôts cantonnés et protégés, sans crédit classique.")
    for old in ("Lancée en 2018 et désormais filiale de Société Générale, Shine", "Lancée en 2018, rachetée par Société Générale en 2020 puis cédée au groupe danois Ageras, Shine"):
        a = a.replace(old, "Lancée en 2018, rachetée par Société Générale en 2020, cédée au danois Ageras fin 2024 puis rachetée par Cegid (annonce de novembre 2025), Shine")
    open(f, "w", encoding="utf-8").write(a)
    print("comptes pro : analyse posée, tableau détaillé complété, %d questions" % len(qr))


if __name__ == "__main__":
    main()
