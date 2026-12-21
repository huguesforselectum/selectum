# -*- coding: utf-8 -*-
"""Données de la catégorie « logiciel de paie », relevées le 21/12/2026 sur les sites officiels des éditeurs.
Source unique pour le comparatif, le simulateur et les pages annexes (tools/gen_paie.py)."""
DATE = "21 décembre 2026"
ISO = "2026-12-21"
EFFECTIFS = [1, 3, 5, 10]

# paliers : (effectif maximum, part fixe mensuelle HT, prix par salarié et par mois HT, libellé)
MARQUES = [
 dict(slug="fiche-paie-net", nom="Fiche-Paie.net", go="/go/fiche-paie", note="8,8", mini=1, source="https://www.fiche-paie.net/prices",
  accroche="Le logiciel 100 % paie le moins cher pour 1 à 2 salariés, sans engagement en mensuel.", pilule="Dès 16,90 €/mois",
  atouts=["DSN automatisée", "Sans engagement en mensuel", "Support téléphonique", "Fiche à l'unité possible"],
  paliers=[(1, 16.90, 0, "abonnement 1 salarié"), (3, 29.85, 0, "abonnement 1 à 3 salariés"), (6, 49.90, 0, "abonnement 1 à 6 salariés"), (12, 89.90, 0, "abonnement 1 à 12 salariés"), (9999, 99.90, 0, "abonnement illimité")],
  tarifs="Abonnement : 16,90 € (1 salarié) · 29,85 € (1 à 3) · 49,90 € (1 à 6) · 89,90 € (1 à 12) · 99,90 € (illimité). À l'unité : 9,90 € la fiche",
  dsn_court="Automatisée en abonnement · à déposer soi-même à l'unité", eng_court="Mensuel résiliable en ligne · annuel : engagement d'un an",
  inclus="Journal de paie, espace salariés, support téléphonique, solde de tout compte (en abonnement)",
  bref="Fiche-Paie.net convient aux employeurs de 1 à 12 salariés qui veulent éditer leurs bulletins eux-mêmes au prix le plus bas : <strong>16,90 € HT par mois</strong> pour 1 salarié, DSN automatisée comprise.",
  formules=[("À l'unité", "9,90 € la fiche", "Pack 3 : 27,90 € · pack 12 : 99 € · pack 36 : 140,40 € (3,90 € la fiche). DSN à déposer soi-même"), ("Abonnement 1 salarié", "16,90 €", "169 € par an en formule annuelle"), ("Abonnement 1 à 3 salariés", "29,85 €", "299 € par an"), ("Abonnement 1 à 6 salariés", "49,90 €", "499 € par an"), ("Abonnement 1 à 12 salariés", "89,90 €", "899 € par an"), ("Abonnement illimité", "99,90 €", "999 € par an")],
  dsn="Automatisée avec un abonnement. Avec une fiche à l'unité ou un pack, la DSN reste à déposer soi-même.",
  engagement="Fiches à l'unité et packs sans engagement, crédits valables 12 mois. Abonnement mensuel résiliable en ligne jusqu'à 3 jours ouvrés avant le renouvellement. Abonnement annuel : engagement d'un an. Aucuns frais de mise en service affichés.",
  forts=["Prix le plus bas du comparatif pour 1 salarié", "Grille tarifaire publique et complète", "Abonnement mensuel sans engagement", "Support téléphonique et espace salariés en abonnement"],
  limites=["À l'unité, les options (compléments de salaire, avantages en nature, titres-restaurant) coûtent 5 € par fiche et la DSN reste à votre charge", "Pas de modules RH : congés, entretiens, notes de frais", "Plus cher que macompta.fr dès 3 salariés"],
  affiche="Logiciel en ligne entièrement dédié à la paie. Le site indique des données réglementaires mises à jour le 20 décembre 2026.",
  offre="Aucun code promo n'est affiché sur le site de Fiche-Paie.net. L'économie possible vient de la formule annuelle : 169 € par an pour 1 salarié au lieu de 202,80 € en mensuel, soit 33,80 € de moins.", promo=False,
  pour="si vous avez 1 ou 2 salariés et cherchez le prix le plus bas, sans engagement"),
 dict(slug="payfit", nom="PayFit", go="/go/payfit", note="8,6", mini=1, source="https://payfit.com/fr/offre-starter",
  accroche="La solution paie et RH la plus complète pour une équipe qui grandit, plus chère pour une TPE.", pilule="20 €/collab. + abonnement",
  atouts=["DSN et DSN événementielles", "Congés et absences", "Veille légale et conventionnelle", "Sans engagement"],
  paliers=[(3, 49, 20, "offre Paie, abonnement 49 €"), (9, 79, 20, "offre Paie, abonnement 79 €"), (15, 99, 20, "offre Paie, abonnement 99 €"), (24, 129, 20, "offre Paie, abonnement 129 €")],
  tarifs="Paie : 20 € par collaborateur + abonnement 49 € (1 à 3), 79 € (4 à 9), 99 € (10 à 15), 129 € (16 à 24) · Starter : 27 € par collaborateur (première paie) · Paie avancée 27 € et RH+ 32 € par collaborateur + abonnement",
  dsn_court="DSN et DSN événementielles incluses", eng_court="Sans engagement",
  inclus="Congés et absences, registre du personnel, veille légale et conventionnelle, support e-mail et chat · notes de frais en option (3 € par collaborateur)",
  bref="PayFit convient aux entreprises qui veulent la paie, les congés et les outils RH au même endroit. Comptez <strong>109 € HT par mois pour 3 collaborateurs</strong> avec l'offre Paie : c'est la solution la plus chère du comparatif pour une TPE.",
  formules=[("Starter", "27 € par collaborateur", "Sans abonnement. Réservée aux entreprises qui réalisent leur première paie. 81 € pour 3 collaborateurs"), ("Paie", "20 € par collaborateur + abonnement", "Abonnement : 49 € (1 à 3), 79 € (4 à 9), 99 € (10 à 15), 129 € (16 à 24). 109 € pour 3 collaborateurs"), ("Paie avancée", "27 € par collaborateur + abonnement", "130 € pour 3 collaborateurs"), ("RH+", "32 € par collaborateur + abonnement", "145 € pour 3 collaborateurs")],
  dsn="DSN mensuelle et DSN événementielles incluses dès l'offre Paie, avec les récapitulatifs de cotisations.",
  engagement="Toutes les offres sont affichées sans engagement. Chaque établissement (SIRET) supplémentaire ajoute 29 € par mois. Notes de frais en option : 3 € par collaborateur et par mois.",
  forts=["Paie, congés et absences au même endroit", "Veille légale et conventionnelle incluse", "DSN et DSN événementielles incluses", "Sans engagement"],
  limites=["Trois à quatre fois plus cher que Fiche-Paie.net à effectif égal", "Demande de congés par le salarié, pointeuse et signature électronique réservées aux offres supérieures", "Notes de frais en supplément"],
  affiche="PayFit annonce 22 000 entreprises clientes et plus de 500 mises à jour légales et conventionnelles par an.",
  offre="<strong>2 mois d'abonnement offerts</strong> avec le code PAYFIT2027, offre affichée « jusqu'au 31 décembre ». Elle est réservée aux nouveaux clients qui signent leur contrat et réalisent leur première paie au plus tard le 31 janvier 2027, et n'est pas cumulable avec une autre promotion.", promo=True,
  pour="si vous voulez gérer paie, congés et RH dans un seul outil et que le prix passe après"),
 dict(slug="macompta-paie", nom="macompta.fr Paie", go="/go/macompta", note="8,4", mini=1, source="https://www.macompta.fr/tarifs/",
  accroche="Le forfait le plus économique dès 3 salariés, relié à la comptabilité macompta.fr.", pilule="24,92 €/mois jusqu'à 5 bulletins",
  atouts=["DSN mensuelle", "Export comptable", "Virements SEPA", "Formule annuelle"],
  paliers=[(5, 24.92, 0, "jusqu'à 5 bulletins"), (10, 41.58, 0, "jusqu'à 10 bulletins"), (20, 74.92, 0, "jusqu'à 20 bulletins")],
  tarifs="24,92 € (jusqu'à 5 bulletins) · 41,58 € (jusqu'à 10) · 74,92 € (jusqu'à 20)",
  dsn_court="DSN mensuelle incluse", eng_court="Formule annuelle, payée en une fois à la souscription",
  inclus="Export comptable, virements SEPA des salaires, mises à jour réglementaires",
  bref="macompta.fr Paie convient aux TPE de 3 à 20 salariés qui cherchent le forfait le moins cher : <strong>24,92 € HT par mois jusqu'à 5 bulletins</strong>, DSN mensuelle comprise, en formule annuelle.",
  formules=[("Jusqu'à 5 bulletins par mois", "24,92 €", "Employeur de 1 à 5 salariés"), ("Jusqu'à 10 bulletins par mois", "41,58 €", "Employeur de 6 à 10 salariés"), ("Jusqu'à 20 bulletins par mois", "74,92 €", "Employeur de 11 à 20 salariés")],
  dsn="DSN mensuelle incluse, transmise à Net-Entreprises depuis le logiciel.",
  engagement="Prix en formule annuelle, payée en une fois à la souscription.",
  forts=["Forfait le moins cher du comparatif dès 3 salariés", "DSN mensuelle, export comptable et virements SEPA inclus", "Mises à jour réglementaires incluses", "Se relie à la comptabilité macompta.fr"],
  limites=["Paiement à l'année", "Pas de modules RH", "Grille publiée jusqu'à 20 bulletins par mois"],
  affiche="Logiciel de paie lancé fin 2020 par l'éditeur du logiciel de comptabilité en ligne macompta.fr. Profils de paie pré-paramétrés, taux et plafonds mis à jour automatiquement.",
  offre="Aucun code promo n'est affiché pour le logiciel de paie de macompta.fr. Le prix public correspond déjà à la formule annuelle.", promo=False,
  pour="si vous avez 3 à 20 salariés et cherchez le forfait le moins cher, payé à l'année"),
 dict(slug="malibou", nom="malibou", go="/go/malibou", note="8,2", mini=5, source="https://www.malibou.com/tarif",
  accroche="La paie produite par un gestionnaire dédié, logiciel RH compris, à partir de 5 salariés.", pilule="28 €/collab., dès 5 salariés",
  atouts=["Expert paie dédié", "Logiciel RH inclus", "Sans engagement", "Prix unique"],
  paliers=[(29, 0, 28, "28 € par collaborateur")],
  tarifs="28 € par collaborateur (moins de 30 salariés, à partir de 5) · prix sur mesure à partir de 30 salariés · 50 € de frais de mise en place par salarié le premier mois",
  dsn_court="Paie et déclarations produites par un gestionnaire dédié", eng_court="Sans engagement",
  inclus="Gestion des RH (absences, temps, notes de frais, entretiens), expert paie dédié",
  bref="malibou convient aux PME d'au moins 5 salariés qui préfèrent confier la production des bulletins à un gestionnaire de paie : <strong>28 € HT par collaborateur et par mois</strong>, logiciel RH compris.",
  formules=[("Moins de 30 salariés", "28 € par collaborateur", "Tarification à partir de 5 salariés. 50 € de frais de mise en place par salarié le premier mois"), ("30 salariés et plus", "Prix sur mesure", "Tarif évolutif selon la taille de l'entreprise")],
  dsn="La paie et les déclarations sociales sont produites par un gestionnaire de paie dédié, avec la technologie Silae.",
  engagement="Sans engagement. 50 € de frais de mise en place par salarié le premier mois.",
  forts=["Bulletins produits par un expert paie dédié", "Logiciel RH inclus : absences, temps, notes de frais, entretiens", "Prix unique par collaborateur, sans option", "Sans engagement"],
  limites=["Accessible à partir de 5 salariés", "Frais de mise en place de 50 € par salarié", "Plus cher qu'un logiciel de paie utilisé en autonomie"],
  affiche="malibou indique que ses clients réalisent en moyenne 30 % d'économies à périmètre équivalent et que la production de la paie s'appuie sur Silae.",
  offre="Aucun code promo n'est affiché sur le site de malibou.", promo=False,
  pour="si vous avez au moins 5 salariés et préférez qu'un gestionnaire de paie produise les bulletins"),
]
# Grille non vérifiable le 21/12/2026 : affichée dans le simulateur avec sa date, non notée.
SAGE = dict(nom="Sage Business Cloud Paie", go="/go/sage", mini=1, grille="grille de juillet 2025",
            paliers=[(10, 9, 15, "9 € + 15 € par salarié"), (19, 39, 12, "39 € + 12 € par salarié"), (49, 59, 10, "59 € + 10 € par salarié")])
HISTORIQUES = [  # nom, cible, prix, repères (d'après le site de l'éditeur), source
 ("Sage Business Cloud Paie", "TPE et PME", "9 € par mois + 15 € par salarié de 1 à 10 salariés · 39 € + 12 € de 11 à 19 (guide des tarifs Sage du 18 juillet 2025)", "Solution de paie et de déclarations sociales en ligne", "https://www.sage.com/fr-fr/-/media/files/sagedotcom/france/documents/pdf/conditions-generales/2025/guide-produits-et-tarifs_2025_07_18_sans_spc.pdf"),
 ("EBP Paie Solution Autonome", "TPE et PME", "Sur devis", "Plus de 300 conventions collectives préparamétrées, dossier paramétré par EBP, assistance téléphonique", "https://ebp.com/Logiciels/paye/paie/solution-autonome-en-ligne"),
 ("Silae (My Silae)", "Experts-comptables, PME et ETI", "Sur devis", "900 conventions collectives modélisées ; se présente comme le logiciel social préféré des experts-comptables", "https://www.silae.fr/"),
 ("Cegid Payroll Ultimate", "ETI et grandes entreprises", "Sur devis (modèle tarifaire modulable)", "Paie en SaaS, plus de 2 000 clients ETI et grandes entreprises selon l'éditeur", "https://www.cegid.com/fr/produits/cegid-payroll-ultimate/"),
 ("ADP (PEGASE, DECIDIUM)", "PME de 11 salariés et plus", "Sur devis, facturation par salarié et par mois", "Externalisation de la paie : PEGASE de 11 à 80 collaborateurs, DECIDIUM de 11 à 499", "https://www.fr.adp.com/notre-offre/paie/petites-entreprises.aspx"),
]

def cout(m, n):
    """Coût mensuel HT pour n salariés, ou None si l'effectif n'est pas couvert par la grille publique."""
    if n < m["mini"]:
        return None
    for maxi, fixe, par, lib in m["paliers"]:
        if n <= maxi:
            return round(fixe + par * n, 2), lib
    return None

def eur(x):
    return ("{:,.2f}".format(x)).replace(",", "\u00a0").replace(".", ",") + " €"
