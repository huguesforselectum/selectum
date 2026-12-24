#!/usr/bin/env python3
"""Catégorie « expert-comptable en ligne » (22/12/2026, demande de Hugues). À lancer depuis la racine du repo ; idempotent.

    python3 tools/gen_expert_comptable.py

Génère : comparatifs/expert-comptable-en-ligne.html (page principale : classement noté, tarifs par statut, coût annuel
complet, qui fait quoi, engagement, paie, avis), un petit cocon (guide des prix, page SASU et EURL, page LMNP et SCI,
duel Dougs ou Keobiz, avis Dougs et avis Keobiz refaits), l'entrée « Expert-comptable en ligne » du menu Pro, les
entrées des hubs et les redirections /go/.

Données : pages de tarifs officielles lues en direct le 22/12/2026 (dougs.fr/tarifs, keobiz.fr/nos-tarifs,
clementine.fr/tarifs, l-expert-comptable.com/tarifs.html, cacomptepourmoi.fr/tarifs/comptabilite,
legalplace.fr/tarifs/comptabilite) ; notes Trustpilot lues le même jour.

NOTES : pondération de la méthodologie Selectum (tarifs 30 %, service rendu 30 %, service client 20 %, transparence et
conformité 20 %), appliquée à ce qui se lit sur les sites officiels. Barème fixe :
  Tarifs     : coût annuel HT d'une société de services à la TVA, sans salarié, avec bilan, TVA, approbation des comptes
               et dépôt au greffe (formule la moins chère, paiement mensuel, logiciel obligatoire compris).
               <= 1 100 € = 9,5 ; <= 1 200 = 9 ; <= 1 300 = 8,5 ; <= 1 400 = 8 ; <= 1 700 = 7 ; au-delà = 6 ;
               prix d'appel sans grille = 6. Moins 0,5 si le prix d'une des missions n'est pas publié.
  Service    : 5 + 0,5 par point documenté parmi dix (bilan et liasse inclus ; TVA incluse ; conseil illimité dès la
               première formule ; comptable dédié dès la première formule ; formalités annuelles incluses dans une
               formule à prix public ; paie à prix public ; logiciel inclus sans abonnement séparé ; facturation
               électronique incluse ; création d'entreprise proposée ; offre LMNP ou SCI à prix public).
  Client     : 6 + 1 téléphone + 1 tchat + 1 interlocuteur dédié dès la première formule + 1 si Trustpilot >= 4,5 avec
               au moins 300 avis (0,5 si >= 4,2).
  Conformité : grille publique (3 complète, 1,5 prix d'appel seul) + 3 inscription à l'Ordre affichée + engagement
               (2 sans engagement, 1 durée et préavis indiqués, 0 non indiqué) + 2 essai gratuit ou satisfait ou
               remboursé (1 pour un mois offert).
Le barème reste dans ce script ; la page affiche les notes (consigne de Hugues : pas de section « barème » ni de mention
ajoutée de la propre initiative de Claude).
"""
import glob, json, re, sys
sys.path.insert(0, "tools")
from gen_paie import faq_html, ld, faq_ld, bc_ld, swap_ld, head_meta, chips, table

DATE, ISO = "23 décembre 2026", "2026-12-23"      # tarifs relus en direct le 23/12 (inchangés) ; prix LegalPlace à 85 € HT relevé ce jour
DATE_AVIS = "22 décembre 2026"                     # notes Trustpilot lues le 22/12
BASE = "https://selectum.fr"
SLUG = "expert-comptable-en-ligne"
COMP = "/comparatifs/%s.html" % SLUG
P_PRIX, P_SASU, P_LMNP, P_DUEL = "/guides/prix-expert-comptable-en-ligne.html", "/comparatifs/expert-comptable-en-ligne-sasu.html", "/comparatifs/expert-comptable-lmnp.html", "/comparatifs/dougs-vs-keobiz.html"
POIDS = (("t", 30), ("p", 30), ("s", 20), ("c", 20))


def eur(x):
    s = ("%.2f" % x).replace(".", ",")
    s = s[:-3] if s.endswith(",00") else s
    e, _, d = s.partition(",")
    e = re.sub(r"(?<=\d)(?=(\d{3})+$)", "&nbsp;", e)
    return e + ("," + d if d else "") + " €"


# annuel : (formule retenue, prix mensuel HT, [(mission ou logiciel en plus, montant annuel HT)], précision)
CABINETS = [
    dict(nom="Dougs", slug="dougs", go="/go/dougs", url="https://www.dougs.fr/", logo="dougs.png", source="https://www.dougs.fr/tarifs/",
         accroche="Trois packs sans engagement, conseil illimité dès le premier, formalités annuelles comprises à partir de 99 € HT par mois.",
         pilule="Dès 79 € HT par mois", atouts=["Sans engagement", "Conseil illimité", "30 jours d'essai"],
         societe=[("Liberté", "dès 79 €", "Bilan attesté, TVA préparée, conseil illimité, facturation électronique. Formalités annuelles : 300 € HT, frais de greffe compris."),
                  ("Sérénité", "dès 99 €", "Liberté, plus la télédéclaration en un clic (IS, TVA), le procès-verbal d'assemblée annuelle et le dépôt des comptes, frais de greffe compris."),
                  ("Exclusivité", "dès 129 €", "Sérénité, plus un comptable dédié, l'accès à son agenda et un bilan traité en priorité.")],
         entree=79, ei="Essentiel dès 49 € HT (entrepreneur individuel en BNC) · Liberté dès 79 € HT (entrepreneur individuel à la TVA)", ei_prix=49,
         immo="Immo Liberté dès 39 € HT · Immo Sérénité dès 49 € HT (LMNP, SCI à l'IS)", immo_prix=39,
         annuel=("Sérénité", 99, [], "Assemblée annuelle et dépôt des comptes compris, frais de greffe inclus. Avec Liberté : 948 € + 300 € de formalités = 1 248 €."),
         tva="Préparée par Dougs ; télédéclaration en un clic à partir de Sérénité", conseil="Illimité (comptable, fiscal, juridique), tous les packs", dedie="À partir d'Exclusivité (dès 129 € HT)",
         juridique="300 € HT avec Liberté · compris dès Sérénité, frais de greffe inclus", paie="Dès 15 € HT par fiche de paie, plus un abonnement de gestion sociale ; gestion RH dès 19 € HT par mois",
         logiciel="Logiciel et application Dougs compris", efacture="Plateforme agréée comprise, sans supplément", creation="Proposée, avec un juriste",
         autres="Extension e-commerce 10 € HT par mois · extension caisse 30 € HT par mois",
         engagement="Sans engagement : l'abonnement s'arrête du jour au lendemain, seul le mois commencé est dû.", eng_court="Sans engagement",
         essai="30 jours d'essai, sans carte bancaire ; 1 mois offert affiché sur chaque pack", avis="Trustpilot : 4,7 sur 5 (environ 4 000 avis) · Google : 4,6 sur 5 (3 228 avis, affiché par Dougs)",
         clients="Plus de 50 000 entrepreneurs, selon Dougs", canaux="Tchat, e-mail et téléphone",
         pour="si vous voulez un prix fixe sans engagement, un conseil illimité et un logiciel maison, et que vous n'avez pas besoin d'un comptable attitré",
         forts=["Sans engagement, 30 jours d'essai sans carte bancaire.", "Conseil comptable, fiscal et juridique illimité dès le premier pack.", "Formalités annuelles et frais de greffe compris dès Sérénité (99 € HT).", "Plateforme agréée de facturation électronique comprise.", "Offres dédiées à la location meublée et aux SCI dès 39 € HT par mois."],
         limites=["Pas de comptable dédié avant le pack Exclusivité (dès 129 € HT).", "Avec Liberté, la télédéclaration en un clic n'est pas comprise et les formalités annuelles coûtent 300 € HT.", "Prix affichés « dès » : le tarif dépend de l'activité.", "Fiches de paie facturées en plus, avec un abonnement de gestion sociale."],
         t=(9, "1 188 € par an avec Sérénité, formalités et frais de greffe compris"), p=(9.5, "9 points sur 10 : il manque le comptable dédié dès la première formule"),
         s=(9, "téléphone, tchat, Trustpilot 4,7 ; pas d'interlocuteur dédié avant Exclusivité"), c=(10, "grille par statut, Ordre, sans engagement, 30 jours d'essai")),
    dict(nom="L-Expert-Comptable.com", slug="l-expert-comptable", go="/go/l-expert-comptable", url="https://www.l-expert-comptable.com/", logo="l-expert-comptable.png", source="https://www.l-expert-comptable.com/tarifs.html",
         accroche="Conseiller dédié et déclarations de TVA comprises dès 39 € HT par mois, sans engagement ; l'application Tiime est facturée à part.",
         pilule="Dès 39 € HT par mois", atouts=["Sans engagement", "Conseiller dédié", "Réponse sous 24 h"],
         societe=[("Professions médicales", "dès 39 €", "Conseiller dédié, tenue comptable, TVA, compte de résultat, bilan et liasse fiscale 2035. Tiime : 107,88 € par an après 6 mois offerts."),
                  ("Consultants, freelances", "dès 69 €", "Conseils comptables, fiscaux et administratifs, tenue comptable, TVA déclarée et télétransmise, IS, CFE, bilan, liasse fiscale. Tiime : 215,88 € par an après 6 mois offerts."),
                  ("Commerçants, BTP, restaurateurs", "dès 109 €", "Mêmes missions. En option : dossier juridique annuel à 149 € HT (hors frais de tiers), dépassement des seuils OSS à 50 € HT par mois.")],
         soc="Consultants, freelances dès 69 € · Commerçants, BTP, restaurateurs dès 109 € HT (offres par métier)",
         entree=69, ei="Professions médicales dès 39 € HT · consultants et freelances dès 69 € HT", ei_prix=39, immo="Pas d'offre affichée pour la location meublée ou les SCI", immo_prix=None,
         annuel=("Consultants, freelances", 69, [("Application Tiime (après 6 mois offerts)", 215.88)], "Dossier juridique annuel non compris : son prix (149 € HT) n'est affiché que pour l'offre Commerçants."), incomplet="hors dossier juridique annuel",
         tva="Déclarée, télétransmise et payée par le cabinet", conseil="Conseils comptables, fiscaux et administratifs compris ; études personnalisées en option", dedie="Oui, toutes les offres : réponse garantie sous 24 h",
         juridique="En option : 149 € HT par an, hors frais de tiers (prix affiché pour l'offre Commerçants)", paie="Sur demande, sans prix affiché",
         logiciel="Application Tiime à souscrire : 6 mois offerts, puis 107,88 ou 215,88 € par an", efacture="Via Tiime, plateforme agréée", creation="Gratuite, hors frais de tiers",
         autres="Dépassement des seuils OSS : 50 € HT par mois (offre Commerçants)",
         engagement="Sans engagement sur les trois offres mensuelles.", eng_court="Sans engagement",
         essai="6 mois de Tiime offerts", avis="Trustpilot : 4,8 sur 5 (733 avis) · Google : 4,8 sur 5 (plus de 1 400 avis, affiché par le cabinet)",
         clients="Plus de 50 000 entrepreneurs, selon le cabinet", canaux="E-mail, téléphone et visio",
         pour="si vous voulez un conseiller attitré et la TVA entièrement déléguée au prix d'entrée le plus bas, en acceptant de payer l'application Tiime à part",
         forts=["Conseiller dédié sur toutes les offres, réponse garantie sous 24 h.", "TVA déclarée, télétransmise et payée par le cabinet.", "Sans engagement.", "Prix d'entrée de 39 € HT pour les professions médicales, 69 € HT pour les consultants.", "Création d'entreprise gratuite, hors frais de tiers."],
         limites=["L'application Tiime est facturée à part : 215,88 € par an après 6 mois offerts (107,88 € pour les professions médicales).", "Dossier juridique annuel en option (149 € HT, prix affiché pour l'offre Commerçants).", "Paie sur demande, sans prix public.", "Pas d'offre affichée pour la location meublée ou les SCI."],
         t=(9, "828 € + 215,88 € de Tiime = 1 043,88 € par an ; dossier juridique annuel non chiffré pour cette offre"), p=(7.5, "5 points sur 10 : bilan, TVA, conseiller dédié, facturation électronique, création"),
         s=(9, "téléphone, conseiller dédié, Trustpilot 4,8 ; pas de tchat indiqué"), c=(9, "trois offres publiques, Ordre, sans engagement, 6 mois de Tiime offerts")),
    dict(nom="Ça Compte Pour Moi", slug="ca-compte-pour-moi", go="/go/ca-compte-pour-moi", url="https://www.cacomptepourmoi.fr/", logo="ca-compte-pour-moi.png", source="https://www.cacomptepourmoi.fr/tarifs/comptabilite/",
         accroche="Cabinet du Groupe CF : Pennylane compris, sans engagement, 3 mois satisfait ou remboursé ; formalités annuelles en option à 35 € HT par mois.",
         pilule="Dès 79 € HT par mois", atouts=["Sans engagement", "Satisfait ou remboursé 3 mois", "Pennylane compris"],
         societe=[("Basique", "dès 79 €", "Comptes annuels, déclarations fiscales (TVA trimestrielle comprise), Pennylane, conseil et accompagnement, édition et réception des factures électroniques."),
                  ("Business", "dès 99 €", "Basique, plus un comptable dédié, un rendez-vous de bilan, un compte rendu de mission annuel, l'analyse des aides publiques et des tableaux de bord."),
                  ("Premium", "dès 129 €", "Business, plus une situation intermédiaire, le traitement prioritaire des comptes annuels, le compte pro Pennylane et la plateforme agréée de facturation électronique.")],
         entree=79, ei="Profession libérale : dès 59 €, 79 € et 109 € HT selon la formule", ei_prix=59, immo="Propriétaire immobilier : dès 49 € HT", immo_prix=49,
         annuel=("Basique", 79, [("Formalités juridiques annuelles (35 € HT par mois)", 420)], "Assemblée annuelle et dépôt des comptes, frais de greffe inclus. TVA mensuelle : 25 € HT par mois en plus."),
         tva="Comprise (TVA trimestrielle) ; TVA mensuelle en option à 25 € HT par mois", conseil="Conseil et accompagnement compris", dedie="À partir de Business (dès 99 € HT)",
         juridique="En option : 35 € HT par mois, soit 420 € HT par exercice, frais de greffe compris", paie="29 € HT par mois et par collaborateur",
         logiciel="Pennylane compris dans toutes les offres", efacture="Édition et réception comprises ; plateforme agréée intégrée à 5 € HT par mois (comprise en Premium)", creation="Proposée",
         autres="Prestataires de service : prix valables jusqu'à 286 000 € de chiffre d'affaires · artisans et commerçants : Business dès 119 € HT, Premium sur devis",
         engagement="Sans engagement, avec 3 mois satisfait ou remboursé.", eng_court="Sans engagement",
         essai="3 mois satisfait ou remboursé", avis="Trustpilot : 4,6 sur 5 (500 avis)",
         clients="Plus de 8 000 entreprises créées et accompagnées, selon le cabinet", canaux="Téléphone, e-mail, rendez-vous",
         pour="si vous voulez travailler sur Pennylane avec un cabinet adossé à un groupe, et tester trois mois avec remboursement possible",
         forts=["Sans engagement, 3 mois satisfait ou remboursé.", "Pennylane compris dans toutes les offres.", "Grille publique par secteur : prestataires, artisans et commerçants, professions libérales, propriétaires immobiliers.", "Paie à prix public : 29 € HT par collaborateur."],
         limites=["Formalités juridiques annuelles en option : 420 € HT par exercice.", "Comptable dédié à partir de Business (dès 99 € HT).", "TVA mensuelle facturée 25 € HT par mois en plus.", "Plateforme agréée de facturation électronique à 5 € HT par mois avec Basique et Business."],
         t=(8, "948 € + 420 € de formalités = 1 368 € par an"), p=(8.5, "7 points sur 10 : bilan, TVA, paie, logiciel, facturation électronique, création, immobilier"),
         s=(8, "téléphone, Trustpilot 4,6 ; pas de tchat indiqué, comptable dédié à partir de Business"), c=(10, "grille par secteur, Ordre, sans engagement, satisfait ou remboursé 3 mois")),
    dict(nom="Keobiz", slug="keobiz", go="/go/keobiz", url="https://www.keobiz.fr/programme-affiliation-keobiz-2/?utm_campaign=affilie1058&utm_medium=lp&utm_source=affilie&ae=1058",   # lien d'affiliation de Hugues (24/12/2026)
         logo="keobiz.png", source="https://www.keobiz.fr/nos-tarifs/",
         accroche="Cabinet hybride sur Pennylane : chargé de mission dédié et TVA télédéclarée dès 89 € HT par mois, contrat conclu pour un exercice.",
         pilule="Dès 89 € HT par mois", atouts=["Chargé de mission dédié", "1 mois d'honoraires offert", "Création offerte", "Pennylane"],
         societe=[("Easy", "dès 89 €", "Bilan validé par un expert-comptable, télédéclaration de la TVA, de la CFE, de l'IS et des revenus de capitaux mobiliers, chargé de mission, portail Keobiz."),
                  ("Confort", "dès 109 €", "Easy, plus l'assemblée générale annuelle, le compte pro et le plan de trésorerie."),
                  ("Plus", "dès 139 €", "Confort, plus le dépôt des comptes annuels au greffe, frais de greffe compris."),
                  ("Premium", "dès 179 €", "Plus, avec FastTrack : bilan finalisé en moins de 60 jours après réception des éléments de clôture.")],
         entree=89, ei="Easy dès 79 € HT pour une entreprise individuelle", ei_prix=79, immo="Pack Immo dès 49 € HT, plus 10 € HT par bien immobilier (SCI, LMNP)", immo_prix=49,
         annuel=("Plus", 139, [], "Assemblée annuelle et dépôt des comptes compris, frais de greffe inclus. Avec Confort (assemblée comprise, dépôt non compris) : 1 308 € ; avec Easy : 1 068 €, formalités sur demande."),
         tva="Réalisée et télétransmise par le cabinet", conseil="Conseil comptable, fiscal et juridique de niveau 1 compris ; niveaux 2 et 3 sur demande", dedie="Oui : chargé de mission, par e-mail et téléphone, demande prise en compte sous 24 h",
         juridique="Assemblée annuelle comprise dès Confort ; dépôt des comptes, frais de greffe inclus, dès Plus", paie="20 € HT (mandataire, 0 à 1 fiche) · 40 € (0 à 2 fiches) · 65 € (3 à 5 fiches) · 90 € (6 à 8 fiches) par mois",
         logiciel="Portail Keobiz et application Pennylane compris", efacture="Facturation dématérialisée conforme à la réforme, comprise", creation="Offerte",
         autres="Comptabilité d'engagement · compte pro, cartes et avances de trésorerie en option",
         engagement="Contrat conclu pour la durée d'un exercice fiscal, avec tacite reconduction ; résiliable par écrit 3 mois avant la date de clôture.", eng_court="Un exercice fiscal, préavis de 3 mois",
         essai="1 mois d'honoraires comptables offert en passant par notre lien (page partenaire Keobiz) ; création d'entreprise offerte", avis="Trustpilot : 4,4 sur 5 (environ 5 000 avis)",
         clients="", canaux="E-mail et téléphone",
         pour="si vous voulez un interlocuteur attitré, spécialisé dans votre métier, et une paie à prix public, en acceptant un contrat à l'année",
         forts=["Chargé de mission dédié, spécialisé par métier, dès le premier pack.", "TVA, CFE et IS télédéclarées par le cabinet.", "Paie à prix public, DSN comprise.", "Création d'entreprise offerte.", "Pack Immo pour les SCI et la location meublée."],
         limites=["Contrat conclu pour un exercice fiscal, résiliable 3 mois avant la clôture.", "Assemblée annuelle à partir de Confort, dépôt des comptes à partir de Plus (dès 139 € HT).", "Conseil de niveaux 2 et 3 sur demande.", "Prix affichés « dès » : le tarif dépend du volume de pièces et du régime de TVA."],
         t=(7, "1 668 € par an avec Plus, assemblée, dépôt et frais de greffe compris"), p=(9.5, "9 points sur 10 : il manque le conseil illimité affiché"),
         s=(8.5, "téléphone, chargé de mission dédié, Trustpilot 4,4 ; pas de tchat indiqué"), c=(7, "grille par statut, Ordre, durée et préavis indiqués ; ni essai ni remboursement")),
    dict(nom="Clementine", slug="clementine", go="/go/clementine", url="https://www.clementine.fr/", logo="clementine.png", source="https://www.clementine.fr/tarifs/",
         accroche="Trois offres à prix fixe, 17 % de moins en paiement annuel ; conseils illimités et prise en charge de la TVA à partir de 139 € HT par mois.",
         pilule="Dès 89 € HT par mois", atouts=["Prix fixes", "Création offerte", "Équipe en France"],
         societe=[("Expertise", "89 €", "Logiciel, comptabilité de trésorerie, bilan avec attestation, liasse fiscale, TVA à télédéclarer en 3 clics depuis le logiciel, IS, un rendez-vous téléphonique annuel, assistance par tchat et e-mail. 890 € HT en un paiement annuel."),
                  ("Accompagnement", "139 €", "Expertise, plus les conseils illimités, la prise en charge des déclarations de TVA et le procès-verbal d'assemblée annuelle. 1 390 € HT en un paiement annuel."),
                  ("Premium", "199 €", "Accompagnement, plus un conseiller dédié, le dossier complet d'approbation des comptes, les conseils juridiques et un rendez-vous de pré-clôture. 1 990 € HT en un paiement annuel.")],
         entree=89, ei="Mêmes offres : 89 €, 139 € et 199 € HT par mois", ei_prix=89, immo="Mêmes offres affichées pour les SCI et la location meublée", immo_prix=None,
         annuel=("Expertise", 89, [("Dossier d'approbation des comptes (hors frais de formalités)", 249)], "En un paiement annuel : 890 € + 249 € = 1 139 €. Frais de greffe en plus."),
         tva="À télédéclarer soi-même en 3 clics avec Expertise ; prise en charge par le cabinet dès Accompagnement", conseil="Assistance illimitée par tchat et e-mail avec Expertise ; conseils illimités dès Accompagnement", dedie="À partir de Premium (199 € HT)",
         juridique="249 € HT par an, hors frais de formalités ; procès-verbal d'assemblée compris dès Accompagnement, dossier complet avec Premium", paie="33 € HT pour 1 salarié · 30 € HT par salarié jusqu'à 10 · 25 € HT au-delà",
         logiciel="Logiciel et application Clementine compris", efacture="Logiciel de devis et de facturation compris", creation="Offerte avec l'accompagnement comptable",
         autres="Rattrapage de comptabilité dès 890 € HT par exercice · conseil à l'heure 80 € HT · assistance contrôle fiscal 299 € HT par an",
         engagement="La page de tarifs n'indique pas de durée d'engagement ; le paiement annuel se règle en une fois.", eng_court="Non indiqué sur la page de tarifs",
         essai="Création d'entreprise offerte", avis="Pas de fiche Trustpilot au nom du cabinet",
         clients="Plus de 20 000 entrepreneurs, selon Clementine", canaux="Tchat, e-mail, téléphone sur rendez-vous",
         pour="si vous voulez un prix fixe et un logiciel maison, et que vous payez à l'année pour profiter de la remise de 17 %",
         forts=["Prix fixes, affichés sans « dès ».", "17 % de moins en paiement annuel : 890 € HT pour Expertise.", "Paie à prix public : 33 € HT pour un salarié.", "Création d'entreprise offerte avec l'accompagnement comptable.", "Équipe basée en France."],
         limites=["Avec Expertise, la TVA se télédéclare soi-même depuis le logiciel.", "Conseils illimités à partir d'Accompagnement (139 € HT), conseiller dédié à partir de Premium (199 € HT).", "Dossier d'approbation des comptes : 249 € HT par an, hors frais de formalités.", "Durée d'engagement non indiquée sur la page de tarifs."],
         t=(8, "1 068 € + 249 € de dossier juridique = 1 317 € par an, hors frais de greffe"), p=(8, "6 points sur 10 : bilan, TVA, formalités dans une formule, paie, logiciel, création"),
         s=(8, "téléphone et tchat ; conseiller dédié à partir de Premium, pas de note Trustpilot exploitable"), c=(6, "grille publique, Ordre ; engagement non indiqué, ni essai ni remboursement")),
    dict(nom="LegalPlace", slug="legalplace", go="/go/legalplace-compta", url="https://www.legalplace.fr/tarifs/comptabilite", logo="legalplace.png", source="https://www.legalplace.fr/tarifs/comptabilite",
         accroche="ComptaPlace, le cabinet de LegalPlace : comptable dédié et conseils illimités à partir de 85 € HT par mois, premier mois offert ; des prix d'appel, sans grille détaillée.",
         pilule="À partir de 85 € HT par mois", atouts=["Comptable dédié", "Premier mois offert", "Création gratuite"],
         societe=[("Comptabilité", "à partir de 85 €", "Premier mois offert. Comptable dédié, conseils illimités par téléphone, visio et tchat, TVA, bilan, liasse fiscale, logiciel de comptabilité. Prix affiché sur les pages freelances, commerçants et e-commerce."),
                  ("Prix d'appel de la page de tarifs", "à partir de 39 €", "La page de tarifs affiche « à partir de 39 € par mois », la page expertise comptable « à partir de 49 € par mois » : le prix exact sort d'un questionnaire (société, ou micro-entreprise et entreprise individuelle).")],
         soc="À partir de 85 € HT, premier mois offert (pages freelances, commerçants, e-commerce)",
         entree=85, ei="À partir de 39 € par mois (prix d'appel de la page de tarifs ; prix exact après questionnaire)", ei_prix=None, immo="SCI acceptées, sans prix affiché", immo_prix=None,
         annuel=("Comptabilité", 85, [], "Premier mois offert non déduit. Prix des formalités annuelles non affiché."), incomplet="hors formalités annuelles",
         tva="Calculée et déclarée par le cabinet", conseil="Illimité, par téléphone, visio et tchat", dedie="Oui",
         juridique="Prix non affiché", paie="Proposée, sans prix affiché",
         logiciel="Logiciel de comptabilité compris", efacture="Conforme à la réforme de la facturation électronique", creation="Offerte avec l'accompagnement comptable",
         autres="2 mois offerts avec le paiement annuel",
         engagement="La page de tarifs n'indique pas de durée d'engagement.", eng_court="Non indiqué sur la page de tarifs",
         essai="Premier mois offert", avis="Trustpilot : 4,4 sur 5 (environ 15 000 avis, tous services LegalPlace)",
         clients="", canaux="Téléphone, visio et tchat",
         pour="si vous créez votre société sur LegalPlace et voulez garder le même interlocuteur pour la comptabilité",
         forts=["Comptable dédié et conseils illimités.", "Premier mois offert.", "Création de société offerte avec la comptabilité.", "Logiciel de comptabilité compris."],
         limites=["Des prix d'appel qui varient selon la page (39, 49 ou 85 € HT par mois), sans grille détaillée.", "Prix des formalités annuelles et de la paie non affichés.", "Durée d'engagement non indiquée sur la page de tarifs."],
         t=(9, "1 020 € par an (85 € × 12), formalités annuelles non chiffrées"), p=(8.5, "7 points sur 10 : bilan, TVA, conseil illimité, comptable dédié, logiciel, facturation électronique, création"),
         s=(9.5, "téléphone, tchat, comptable dédié, Trustpilot 4,4"), c=(6.5, "prix d'appel par profil, Ordre, engagement non indiqué, premier mois offert")),
]
SANS_GRILLE = [("Numbr", "https://numbr.co/", "Aucun prix affiché sur le site.", "Trustpilot : 4,6 sur 5 (357 avis)")]
AUTRES_COMPARATEURS = ("Tool Advisor place Dougs en tête, devant Ça Compte Pour Moi, Keobiz et L-Expert-Comptable.com. Le site les-experts-comptables.fr a relevé en août 2026 un prix d'entrée médian de 59 € HT par mois sur 22 cabinets qui affichent leurs tarifs. "
                       "Indy et LegalPlace citent le même ordre de grandeur : environ 875 € HT par an pour un expert-comptable en ligne, contre 1 700 € HT pour un cabinet de proximité.")


def note(c):
    total = sum(int(round(c[k][0] * 10)) * w for k, w in POIDS)
    q, r = divmod(total, 100)
    return (q + (1 if r >= 50 else 0)) / 10


def fr(x): return ("%.1f" % x).replace(".", ",")
def cout_annuel(c):
    if not c["annuel"]: return None
    f, p, plus, _ = c["annuel"]
    return round(p * 12 + sum(x[1] for x in plus), 2)


for c in CABINETS: c["note"] = note(c)
CABINETS.sort(key=lambda c: (-c["note"], -c["t"][0]))
PAR = {c["slug"]: c for c in CABINETS}


def logo(c, cls):
    if c["logo"]:
        return '<div class="%s"><img width="104" height="60" src="/assets/logos/%s" alt="%s" loading="lazy" style="object-fit:contain;"></div>' % (cls, c["logo"], c["nom"])
    return '<div class="%s"><span style="font-weight:800;font-size:%s;color:var(--gray-900);text-align:center;line-height:1.2;">%s</span></div>' % (cls, ".72rem" if len(c["nom"]) > 14 else ".9rem", c["nom"].replace("-Comptable.com", "-<wbr>Comptable<wbr>.com"))
AVIS_SLUG = {"legalplace": "legalplace-comptabilite"}      # /avis/legalplace.html existe déjà (création d'entreprise)
NOM_AVIS = {"legalplace": "LegalPlace Comptabilité"}
def lien_avis(c):
    return "/avis/%s.html" % AVIS_SLUG.get(c["slug"], c["slug"])
def nomlie(c):
    return '<a href="%s">%s</a>' % (lien_avis(c), c["nom"]) if lien_avis(c) else c["nom"]
def cta(c, txt=None):
    return '<p style="text-align:center;margin:22px 0;"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;">%s →</a></p>' % (c["go"], txt or "Voir le site " + c["nom"])
def plat(s): return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ")


# ------------------------------------------------------------------ tableaux communs
def t_statuts(cabs=None):
    return table(["Cabinet", "Société (SASU, SAS, EURL, SARL)", "Entreprise individuelle, profession libérale", "Location meublée, SCI"],
                 [["<strong>%s</strong>" % nomlie(c), c.get("soc") or " · ".join("%s %s" % (f[0], f[1]) for f in c["societe"]) + ("" if c["slug"] == "legalplace" else " HT"), c["ei"], c["immo"]] for c in (cabs or CABINETS)])
def t_annuel(cabs=None):
    rows = []
    for c in sorted((x for x in (cabs or CABINETS) if x["annuel"]), key=lambda x: (bool(x.get("incomplet")), cout_annuel(x))):
        f, p, plus, prec = c["annuel"]
        rows.append(["<strong>%s</strong>" % c["nom"], "%s : %s × 12 = %s" % (f, eur(p), eur(p * 12)), " ; ".join(["%s : %s" % (a, eur(b)) for a, b in plus] + (["Formalités annuelles : prix non affiché pour cette offre"] if c.get("incomplet") else [])) or "Rien à ajouter",
                     "<strong>%s</strong>%s" % (eur(cout_annuel(c)), ", " + c["incomplet"] if c.get("incomplet") else ""), prec])
    rows += [["<strong>%s</strong>" % c["nom"], "Prix d'appel : %s par mois" % c["societe"][0][1], "Formalités annuelles : prix non affiché", "Non calculable", "Pas de grille par statut sur la page de tarifs."] for c in (cabs or CABINETS) if not c["annuel"]]
    return table(["Cabinet", "Forfait sur 12 mois", "À ajouter", "Coût annuel HT", "Précision"], rows)
def t_quoi(cabs=None):
    return table(["Cabinet", "Déclarations de TVA", "Conseil", "Interlocuteur dédié", "Formalités annuelles", "Logiciel", "Facturation électronique"],
                 [["<strong>%s</strong>" % c["nom"], c["tva"], c["conseil"], c["dedie"], c["juridique"], c["logiciel"], c["efacture"]] for c in (cabs or CABINETS)])
def t_engagement(cabs=None):
    return table(["Cabinet", "Engagement", "Essai ou garantie", "Création d'entreprise"], [["<strong>%s</strong>" % c["nom"], c["engagement"], c["essai"], c["creation"]] for c in (cabs or CABINETS)])
def t_paie(cabs=None):
    return table(["Cabinet", "Prix de la paie (HT)"], [["<strong>%s</strong>" % c["nom"], c["paie"]] for c in (cabs or CABINETS)])
def t_avis(cabs=None):
    return table(["Cabinet", "Notes relevées le %s" % DATE_AVIS, "Canaux"], [["<strong>%s</strong>" % c["nom"], c["avis"], c["canaux"]] for c in (cabs or CABINETS)])
def sources(cabs=None):
    return ('<h2 id="sources">📑 Sources</h2>\n<p style="color:var(--gray-600);font-size:.9rem;">Tarifs relevés sur les <strong>pages de tarifs officielles</strong> des cabinets le <strong>%s</strong>, hors taxes et hors promotions. Les prix affichés « dès » dépendent de l\'activité et du volume : demandez un devis avant de signer la lettre de mission.</p>\n<ul style="color:var(--gray-600);font-size:.9rem;">%s</ul>'
            % (DATE, "".join('<li>%s — <a href="%s" target="_blank" rel="nofollow noopener">page de tarifs</a></li>' % (c["nom"], c["source"]) for c in (cabs or CABINETS))))
DUELS = [("dougs", "ca-compte-pour-moi"), ("dougs", "l-expert-comptable"), ("keobiz", "ca-compte-pour-moi")]
P_LIB = "/comparatifs/expert-comptable-profession-liberale.html"
def p_duel(a, b): return "/comparatifs/%s-vs-%s.html" % (a["slug"], b["slug"])
def cocon(sauf=None):
    l = [(COMP, "Comparatif des experts-comptables en ligne"), (P_PRIX, "Prix d'un expert-comptable en ligne"), (P_SASU, "Expert-comptable pour SASU et EURL"), (P_LMNP, "Expert-comptable pour LMNP et SCI"), (P_LIB, "Expert-comptable pour profession libérale"),
         (P_DUEL, "Dougs ou Keobiz")] + [(p_duel(PAR[a], PAR[b]), "%s ou %s" % (PAR[a]["nom"], PAR[b]["nom"])) for a, b in DUELS] + [(lien_avis(c), "Avis " + c["nom"]) for c in CABINETS] + [("/comparatifs/logiciels-comptabilite.html", "Logiciels de comptabilité"), ("/comparatifs/logiciel-paie.html", "Logiciels de paie"), ("/comparatifs/comptes-pro.html", "Comptes pro")]
    return '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list">%s</div></div>' % chips([x for x in l if x[0] != sauf])


# ------------------------------------------------------------------ page principale
D, L, M, K, CL, LP = PAR["dougs"], PAR["l-expert-comptable"], PAR["ca-compte-pour-moi"], PAR["keobiz"], PAR["clementine"], PAR["legalplace"]
TITLE = "Meilleur expert-comptable en ligne 2027 : comparatif de 6 cabinets"
DESC = "Comparatif 2027 des experts-comptables en ligne : Dougs, L-Expert-Comptable.com, Ça Compte Pour Moi, Keobiz, Clementine, LegalPlace. Tarifs par statut, coût annuel complet, engagement, paie."
FAQ = [
    ("Quel est le meilleur expert-comptable en ligne ?", "%s arrive en tête de notre classement avec %s/10 : sans engagement, conseil illimité dès le premier pack, formalités annuelles et frais de greffe compris à partir de 99 € HT par mois. Suivent %s (%s/10), %s (%s/10) et %s (%s/10)."
     % (CABINETS[0]["nom"], fr(CABINETS[0]["note"]), CABINETS[1]["nom"], fr(CABINETS[1]["note"]), CABINETS[2]["nom"], fr(CABINETS[2]["note"]), CABINETS[3]["nom"], fr(CABINETS[3]["note"]))),
    ("Combien coûte un expert-comptable en ligne ?", "Pour une société, les prix d'entrée vont de 69 € HT par mois (L-Expert-Comptable.com, offre Consultants, application Tiime en plus) à 89 € HT (Keobiz, Clementine), en passant par 79 € HT (Dougs, Ça Compte Pour Moi). "
     "Sur un an, avec le bilan, la TVA, l'approbation des comptes et le dépôt au greffe, une société de services sans salarié paie %s HT chez Dougs, %s chez Clementine, %s chez Ça Compte Pour Moi et %s chez Keobiz." % (plat(eur(cout_annuel(D))), plat(eur(cout_annuel(CL))), plat(eur(cout_annuel(M))), plat(eur(cout_annuel(K))))),
    ("Quel est l'expert-comptable en ligne le moins cher ?", "Cela dépend du statut. Profession médicale : L-Expert-Comptable.com dès 39 € HT par mois. Entrepreneur individuel en BNC : Dougs dès 49 € HT. Location meublée ou SCI : Dougs dès 39 € HT, Keobiz et Ça Compte Pour Moi dès 49 € HT. "
     "Société : L-Expert-Comptable.com dès 69 € HT, plus 215,88 € par an pour l'application Tiime après 6 mois offerts."),
    ("Un expert-comptable en ligne est-il un vrai expert-comptable ?", "Oui. Un cabinet en ligne doit être inscrit à l'Ordre des experts-comptables, comme un cabinet de proximité, et il engage sa responsabilité sur les comptes qu'il établit. Les six cabinets du classement affichent cette inscription. Seule la relation change : elle passe par un logiciel, le téléphone, le tchat ou la visio."),
    ("Y a-t-il un engagement ?", "Dougs, L-Expert-Comptable.com et Ça Compte Pour Moi affichent leurs offres sans engagement. Keobiz conclut le contrat pour la durée d'un exercice fiscal, avec tacite reconduction et un préavis de 3 mois avant la clôture. Clementine et LegalPlace n'indiquent pas de durée d'engagement sur leur page de tarifs."),
    ("Les formalités juridiques annuelles sont-elles comprises ?", "Pas toujours. Chez Dougs, elles coûtent 300 € HT avec Liberté et sont comprises, frais de greffe inclus, dès Sérénité (99 € HT par mois). Chez Keobiz, l'assemblée annuelle est comprise dès Confort (109 € HT) et le dépôt des comptes dès Plus (139 € HT). "
     "Ça Compte Pour Moi les vend 35 € HT par mois, soit 420 € par exercice. Clementine facture 249 € HT par an, hors frais de formalités. L-Expert-Comptable.com affiche 149 € HT par an pour son offre Commerçants."),
    ("Qui déclare la TVA : le cabinet ou moi ?", "L-Expert-Comptable.com et Keobiz déclarent et télétransmettent la TVA. Dougs la prépare et propose la télédéclaration en un clic à partir de Sérénité. Chez Clementine, vous la télédéclarez en 3 clics depuis le logiciel avec l'offre Expertise ; le cabinet la prend en charge dès Accompagnement. "
     "Ça Compte Pour Moi comprend la TVA trimestrielle et facture la TVA mensuelle 25 € HT par mois."),
    ("Combien coûte la paie avec un expert-comptable en ligne ?", "Ça Compte Pour Moi facture 29 € HT par mois et par collaborateur, Clementine 33 € HT pour un salarié (30 € par salarié jusqu'à 10). Keobiz facture 40 € HT par mois de 0 à 2 fiches, 65 € de 3 à 5 fiches, 90 € de 6 à 8 fiches. "
     "Dougs démarre à 15 € HT par fiche, avec un abonnement de gestion sociale en plus. Pour comparer avec un outil sans cabinet, voir notre comparatif des logiciels de paie."),
    ("Expert-comptable en ligne ou logiciel de comptabilité ?", "Un logiciel vous laisse tenir vos comptes et produire vos déclarations : il coûte moins cher mais personne n'atteste votre bilan. Un cabinet en ligne établit les comptes annuels, la liasse fiscale et vous conseille, sous la responsabilité d'un expert-comptable inscrit à l'Ordre. "
     "Une société soumise à l'impôt sur les sociétés a rarement intérêt à s'en passer ; un micro-entrepreneur n'en a généralement pas besoin."),
    ("Peut-on changer d'expert-comptable en cours d'année ?", "Oui, en respectant les conditions de résiliation de votre lettre de mission. Dougs, L-Expert-Comptable.com et Ça Compte Pour Moi sont sans engagement ; chez Keobiz, la résiliation se fait par écrit 3 mois avant la clôture de l'exercice. Le nouveau cabinet reprend ensuite le dossier auprès de l'ancien."),
]
PROFILS = [
    ("Société de services, sans salarié", "%s (Sérénité, %s HT par an, formalités et frais de greffe compris)" % (D["nom"], eur(cout_annuel(D)))),
    ("Freelance ou consultant qui veut un conseiller attitré", "L-Expert-Comptable.com (dès 69 € HT par mois, conseiller dédié, TVA déclarée par le cabinet ; Tiime en plus)"),
    ("Profession médicale ou libérale", "L-Expert-Comptable.com (dès 39 € HT par mois) ou Dougs Essentiel (dès 49 € HT)"),
    ("Location meublée (LMNP) ou SCI", "Dougs (Immo Liberté dès 39 € HT par mois) ; Keobiz ou Ça Compte Pour Moi dès 49 € HT"),
    ("Entreprise avec salariés", "Ça Compte Pour Moi (paie à 29 € HT par collaborateur) ou Keobiz (40 € HT par mois jusqu'à 2 fiches, 65 € de 3 à 5)"),
    ("Tester avant de s'engager", "Ça Compte Pour Moi (3 mois satisfait ou remboursé) ou Dougs (30 jours d'essai, sans carte bancaire)"),
    ("Interlocuteur spécialisé dans votre métier", "Keobiz (chargé de mission dédié dès Easy, contrat d'un exercice)"),
    ("Création de société et comptabilité au même endroit", "LegalPlace (création offerte, premier mois offert, puis à partir de 85 € HT par mois) ; Keobiz et Clementine offrent aussi la création"),
]


def carte(i, c):
    avis = lien_avis(c)
    if i == 1:
        return ('<div class="offer-card top-pick">\n          <div class="tp-rank">1</div>\n          %s\n          <div class="tp-main">\n            <div class="tp-name">%s</div>\n'
                '            <div class="tp-tagline">%s</div><div class="tp-pills"><span class="price-pill">💶 %s</span></div>\n            <ul class="tp-checklist">%s</ul>\n'
                '            %s\n          </div>\n          <div class="tp-side">\n            <div class="tp-score"><b>%s</b><span>/10</span><small>Note Selectum</small></div>\n'
                '            <a class="btn-green tp-cta" href="%s" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a>\n'
                '            <a class="tp-gosite" href="%s" target="_blank" rel="sponsored nofollow noopener">Aller sur le site →</a>\n          </div>\n        </div>'
                ) % (logo(c, "tp-logo"), c["nom"], c["accroche"], c["pilule"], "".join("<li>%s</li>" % a for a in c["atouts"]), '<a class="tp-more" href="%s">En savoir plus →</a>' % avis if avis else "", fr(c["note"]), c["go"], c["go"])
    return ('<div class="offer-card">\n          <div class="offer-rank">%d</div>\n          %s\n          <div class="offer-info">\n            <div class="offer-name">%s</div>\n'
            '            <div class="offer-desc">%s%s</div>\n            <div class="offer-tags">%s<span class="offer-tag price-tag">💶 %s</span></div>\n          </div>\n'
            '          <div class="offer-score-mini"><b>%s</b><span>/10</span></div><div class="offer-buy"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a></div>\n        </div>'
            ) % (i, logo(c, "offer-logo brand"), c["nom"], c["accroche"], ' <a href="%s">Lire l\'avis</a>' % avis if avis else "", "".join('<span class="offer-tag">%s</span>' % a for a in c["atouts"][:2]), c["pilule"], fr(c["note"]), c["go"])


def comparatif(notice):
    top = CABINETS[0]
    bref = "".join('<tr><td><strong>%d</strong></td><td><strong>%s</strong></td><td>%s/10</td><td>%s</td></tr>' % (i, c["nom"], fr(c["note"]), c["accroche"]) for i, c in enumerate(CABINETS, 1))
    cartes = "".join(carte(i, c) for i, c in enumerate(CABINETS, 1))
    profils = "".join("<li><strong>%s</strong> → %s</li>" % p for p in PROFILS)
    itemlist = ld({"@context": "https://schema.org", "@type": "ItemList", "name": TITLE, "itemListElement": [{"@type": "ListItem", "position": i, "name": c["nom"]} for i, c in enumerate(CABINETS, 1)]})
    sans = table(["Cabinet", "Tarifs", "Avis"], [['<strong><a href="%s" target="_blank" rel="nofollow noopener">%s</a></strong>' % (u, n), a, b] for n, u, a, b in SANS_GRILLE])
    ordre = " ".join("<strong>%s (%s/10)</strong> : %s." % (c["nom"], fr(c["note"]), {"dougs": "sans engagement, conseil illimité, formalités et frais de greffe compris dès 99 € HT par mois, 30 jours d'essai",
            "l-expert-comptable": "conseiller dédié et TVA déclarée par le cabinet au prix d'entrée le plus bas, mais l'application Tiime, le dossier juridique annuel et la paie sont en plus",
            "ca-compte-pour-moi": "sans engagement, 3 mois satisfait ou remboursé et Pennylane compris ; les formalités annuelles ajoutent 420 € HT par exercice",
            "keobiz": "le service le plus complet dès le premier pack (chargé de mission dédié, TVA télédéclarée), mais un contrat d'un exercice et un coût annuel complet plus élevé",
            "clementine": "prix fixes et remise en paiement annuel ; conseils illimités, prise en charge de la TVA et conseiller dédié demandent les offres supérieures",
            "legalplace": "comptable dédié et conseils illimités à partir de 85 € HT par mois, premier mois offert ; ses prix restent des prix d'appel et celui des formalités annuelles n'est pas affiché"}[c["slug"]]) for c in CABINETS)
    return f'''</header>
<div class="article-header">
  <div class="container-article">
    <div class="article-breadcrumb"><a href="../index.html">Accueil</a><span>/</span><a href="/autres-comparatifs.html">Comparatifs</a><span>/</span><span>Expert-comptable en ligne</span></div>
    <h1>Meilleur expert-comptable en ligne 2027 : comparatif</h1>
    <p class="trust-line" data-confiance="1" style="margin:14px 0 0;color:rgba(255,255,255,.75);font-size:.875rem;">✔ {len(CABINETS)} cabinets notés · Tarifs relevés sur les sites officiels le {DATE} · <a href="/methodologie.html" style="color:#fff;text-decoration:underline;">Notre méthode de notation</a></p>
    <p class="updated">🗓️ Mis à jour le {DATE}</p>
  </div>
</div>
<div class="container-article">
  <div class="article-solo">
    <main class="article-body">
      {notice}
      <div class="intro-box"><p>Un expert-comptable en ligne tient les comptes, établit le bilan et la liasse fiscale et déclare la TVA à distance, pour 39 à 199 € HT par mois selon le statut et le niveau d'accompagnement. Le prix affiché ne dit pas tout : les formalités annuelles, le logiciel, la paie ou la TVA mensuelle sont parfois facturés en plus.</p><p>Nous avons comparé six cabinets sur leurs tarifs officiels, ce que chaque formule comprend, l'engagement et les avis clients. <strong>{top["nom"]} est notre n°1</strong> : pour une société de services sans salarié, il revient à {eur(cout_annuel(D))} HT par an, approbation des comptes, dépôt au greffe et frais de greffe compris.</p></div>
      <p data-sommaire="1" style="font-size:.9rem;color:var(--gray-600);"><strong>Sur cette page :</strong> <a href="#classement">classement</a> · <a href="#tarifs">tarifs par statut</a> · <a href="#cout-annuel">coût annuel complet</a> · <a href="#inclus">qui fait quoi</a> · <a href="#engagement">engagement</a> · <a href="#paie">paie</a> · <a href="#avis-clients">avis clients</a> · <a href="#sources">sources</a></p>
      <div id="en-bref" class="intro-box" style="background:#f0f6ff;border:1px solid #d6e4ff;border-radius:14px;padding:18px 20px;margin:18px 0;"><h2 style="margin-top:0;">⚡ En bref</h2><p style="margin:0 0 12px;"><strong>Notre choix global : {top["nom"]} ({fr(top["note"])}/10)</strong> — {top["accroche"]}</p><div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>#</th><th>Cabinet</th><th>Note</th><th>À retenir</th></tr></thead><tbody>{bref}</tbody></table></div><div style="margin-top:12px;"><strong>🎯 Le meilleur selon votre profil</strong><ul style="margin:6px 0 0;">{profils}</ul></div></div>
      <h2 id="classement">🏆 Notre classement 2027</h2>
      <div class="offers-list">{cartes}</div>
      <p style="color:var(--gray-600);font-size:.9rem;margin-top:14px;"><strong>Pourquoi cet ordre :</strong> {ordre}</p>
      <h2 id="tarifs">Tarifs par statut (vérifiés le {DATE})</h2>
      <p style="color:var(--gray-600);font-size:.95rem;">Prix <strong>hors taxes par mois</strong>, tels qu'affichés par les cabinets, hors promotions. « Dès » : le prix dépend de l'activité et du volume.</p>
      {t_statuts()}
      <h2 id="cout-annuel">💶 Coût annuel complet pour une société de services</h2>
      <p>Le prix mensuel d'entrée ne couvre pas toujours l'approbation des comptes et le dépôt au greffe, obligatoires chaque année pour une société. Ce tableau additionne, pour une <strong>SASU ou une EURL de prestation de services soumise à la TVA, sans salarié</strong>, le forfait le moins cher qui comprend le bilan et la TVA, les formalités annuelles et le logiciel quand il est facturé à part. Paiement mensuel, hors promotions.</p>
      {t_annuel()}
      <p style="color:var(--gray-600);font-size:.9rem;"><strong>Lecture :</strong> L-Expert-Comptable.com et LegalPlace ont des prix d'entrée bas, mais le prix de leurs formalités annuelles n'est pas affiché pour ces offres : ils figurent en fin de tableau. Dougs est le moins cher quand on compte l'approbation des comptes et le dépôt au greffe : son pack Sérénité à 99 € HT par mois revient moins cher sur l'année que Liberté à 79 € HT avec 300 € de formalités. Chez Keobiz, il faut le pack Plus pour que le dépôt des comptes soit compris. Détail et autres statuts : <a href="{P_PRIX}">prix d'un expert-comptable en ligne</a>.</p>
      <h2 id="inclus">🧩 Qui fait quoi : ce que comprend chaque cabinet</h2>
      <p>Deux forfaits au même prix ne couvrent pas le même travail. Les écarts portent sur la TVA (déclarée par le cabinet ou par vous), le conseil, l'interlocuteur dédié, les formalités annuelles et le logiciel.</p>
      {t_quoi()}
      <h2 id="engagement">🔓 Engagement, essai et création d'entreprise</h2>
      {t_engagement()}
      <h2 id="paie">👥 Le prix de la paie</h2>
      <p>La paie est toujours facturée en plus du forfait comptable.</p>
      {t_paie()}
      <p style="color:var(--gray-600);font-size:.9rem;">Sans cabinet, un logiciel de paie démarre à 16,90 € HT par mois pour un salarié : voir le <a href="/comparatifs/logiciel-paie.html">comparatif des logiciels de paie</a>.</p>
      <h2 id="avis-clients">⭐ Avis clients et canaux de contact</h2>
      {t_avis()}
      <p style="color:var(--gray-600);font-size:.9rem;">Notes Trustpilot lues sur trustpilot.com le {DATE_AVIS}. La note de LegalPlace porte sur l'ensemble de ses services, pas sur la seule comptabilité.</p>
      <h2 id="autres">Ce que disent les autres comparateurs</h2>
      <p>{AUTRES_COMPARATEURS}</p>
      <h2 id="sans-grille">Cabinets sans grille publique</h2>
      <p>Un cabinet qui ne publie pas ses prix ne peut pas être comparé sur le coût : nous le présentons sans note.</p>
      {sans}
      <h2 id="choisir">Comment choisir ?</h2>
      <p><strong>Vous créez une société de services :</strong> Dougs Sérénité, ou L-Expert-Comptable.com si vous tenez à un conseiller attitré.</p><p><strong>Vous avez des salariés :</strong> comparez le prix de la paie, puis Ça Compte Pour Moi ou Keobiz.</p><p><strong>Vous louez en meublé ou gérez une SCI :</strong> Dougs dès 39 € HT par mois, voir <a href="{P_LMNP}">expert-comptable pour LMNP et SCI</a>.</p><p><strong>Vous voulez pouvoir partir à tout moment :</strong> Dougs, L-Expert-Comptable.com ou Ça Compte Pour Moi, sans engagement.</p><p><strong>Vous hésitez entre les deux plus connus :</strong> <a href="{P_DUEL}">Dougs ou Keobiz</a>.</p>
      {sources()}
      {faq_html(FAQ)}
      {cocon(COMP)}
      {itemlist}
    </main>
  </div>
</div>
'''


def build_comparatif():
    t = open("comparatifs/facturation.html", encoding="utf-8").read()
    head, body = t[:t.index("<body")], t[t.index("<body"):]
    notice = re.search(r'<div class="affiliate-notice">.*?</div>', body, re.S).group(0)
    head = head_meta(head, BASE + "/comparatifs/facturation.html", BASE + COMP, TITLE, DESC)
    head = swap_ld(swap_ld(head, "FAQPage", faq_ld(FAQ)), "BreadcrumbList", bc_ld([("Accueil", "/"), ("Comparatifs", "/autres-comparatifs.html"), (TITLE, COMP)]))
    open("comparatifs/%s.html" % SLUG, "w", encoding="utf-8").write(head + body[:body.index("</header>")] + comparatif(notice) + body[body.index("<footer"):])


# ------------------------------------------------------------------ pages du cocon
def annexe(path, crumbs, h1, title, desc, corps, faq):
    t = open("avis/digidom.html", encoding="utf-8").read()
    head, body = t[:t.index("<body")], t[t.index("<body"):]
    notice = re.search(r'<div class="affiliate-notice">.*?</div>', body, re.S).group(0)
    head = head_meta(head, BASE + "/avis/digidom.html", BASE + path, title, desc)
    art = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "author": {"@type": "Organization", "name": "Selectum"},
           "publisher": {"@type": "Organization", "name": "Selectum", "logo": {"@type": "ImageObject", "url": BASE + "/assets/selectum-logo.png"}},
           "datePublished": ISO, "dateModified": ISO, "mainEntityOfPage": BASE + path}
    head = swap_ld(swap_ld(swap_ld(head, "Article", art), "FAQPage", faq_ld(faq)), "BreadcrumbList", bc_ld(list(crumbs) + [(h1, path)]))
    fil = "<span>/</span>".join('<a href="%s">%s</a>' % (u if u != "/" else "/index.html", n) for n, u in crumbs)
    main = ('</header>\n<div class="article-header"><div class="container-article">\n<div class="article-breadcrumb">%s<span>/</span>%s</div>\n<h1>%s</h1>\n'
            '<p class="updated">🗓️ Mis à jour le %s — tarifs relevés sur les sites officiels</p>\n</div></div>\n'
            '<div class="container-article"><div class="article-body" style="max-width:880px;margin:0 auto;">\n%s\n%s\n%s\n</div></div>\n'
            ) % (fil, h1.split(" : ")[0], h1, DATE, notice, corps, faq_html(faq))
    open(path.lstrip("/"), "w", encoding="utf-8").write(head + body[:body.index("</header>")] + main + body[body.index("<footer"):])


FIL = [("Accueil", "/"), ("Comparatifs", "/autres-comparatifs.html"), ("Expert-comptable en ligne", COMP)]
def intro(s): return '<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>En bref :</strong> %s</p>\n' % s


def page_prix():
    entree = table(["Statut", "Prix d'entrée le plus bas", "Les autres prix d'entrée"], [
        ["<strong>Société (SASU, SAS, EURL, SARL)</strong>", "L-Expert-Comptable.com : dès 69 € HT par mois, plus Tiime (215,88 € par an après 6 mois offerts)", "Dougs et Ça Compte Pour Moi dès 79 € · LegalPlace à partir de 85 € · Keobiz dès 89 € · Clementine 89 €"],
        ["<strong>Entrepreneur individuel, profession libérale</strong>", "L-Expert-Comptable.com : dès 39 € HT (professions médicales)", "Dougs Essentiel dès 49 € (BNC) · Ça Compte Pour Moi dès 59 € (profession libérale) · Keobiz dès 79 € · Clementine 89 €"],
        ["<strong>Location meublée (LMNP), SCI</strong>", "Dougs : Immo Liberté dès 39 € HT", "Keobiz dès 49 €, plus 10 € par bien · Ça Compte Pour Moi dès 49 € · Dougs Immo Sérénité dès 49 €"],
    ])
    plus = table(["Poste", "Ce que facturent les cabinets"], [
        ["<strong>Formalités annuelles</strong> (approbation des comptes, dépôt au greffe)", "Dougs : 300 € HT avec Liberté, comprises dès Sérénité · Keobiz : assemblée dès Confort, dépôt dès Plus · Ça Compte Pour Moi : 420 € HT par exercice · Clementine : 249 € HT par an, hors frais de formalités · L-Expert-Comptable.com : 149 € HT par an (offre Commerçants)"],
        ["<strong>Logiciel</strong>", "Compris chez Dougs, Keobiz, Ça Compte Pour Moi (Pennylane), Clementine et LegalPlace · L-Expert-Comptable.com : Tiime à 215,88 € par an après 6 mois offerts (107,88 € pour les professions médicales)"],
        ["<strong>TVA mensuelle</strong>", "Ça Compte Pour Moi : 25 € HT par mois en plus de la TVA trimestrielle comprise"],
        ["<strong>Paie</strong>", "Ça Compte Pour Moi : 29 € HT par collaborateur · Clementine : 33 € HT pour 1 salarié · Keobiz : 40 € HT de 0 à 2 fiches · Dougs : dès 15 € HT par fiche, plus un abonnement"],
        ["<strong>Activités particulières</strong>", "Dougs : e-commerce 10 € HT par mois, caisse 30 € HT par mois · L-Expert-Comptable.com : dépassement des seuils OSS 50 € HT par mois"],
        ["<strong>Rattrapage de comptabilité</strong>", "Clementine : dès 890 € HT par exercice à reprendre"],
    ])
    faq = [("Quel est le prix moyen d'un expert-comptable en ligne ?", "Les prix d'entrée des six cabinets que nous comparons vont de 39 à 89 € HT par mois selon le statut. Le site les-experts-comptables.fr a relevé en août 2026 un prix d'entrée médian de 59 € HT par mois sur 22 cabinets qui affichent leurs tarifs."),
           ("Combien coûte un expert-comptable en ligne pour une SASU ?", "Sur un an, avec le bilan, la TVA, l'approbation des comptes et le dépôt au greffe : %s HT chez Dougs (Sérénité), %s chez Clementine (Expertise et dossier juridique, hors frais de greffe), %s chez Ça Compte Pour Moi (Basique et formalités), %s chez Keobiz (Plus). L-Expert-Comptable.com revient à %s hors dossier juridique annuel."
            % tuple(plat(eur(cout_annuel(x))) for x in (D, CL, M, K, L))),
           ("Pourquoi les prix sont-ils affichés « dès » ?", "Parce que le tarif dépend de l'activité, du chiffre d'affaires, du nombre de pièces et du régime de TVA. Ça Compte Pour Moi indique par exemple que ses prix pour les prestataires de service valent jusqu'à 286 000 € de chiffre d'affaires. Clementine affiche au contraire des prix fixes : 89, 139 et 199 € HT par mois."),
           ("Les honoraires d'expert-comptable sont-ils déductibles ?", "Oui : ce sont des charges déductibles du résultat de l'entreprise, et la TVA sur ces honoraires est récupérable si l'entreprise y est assujettie."),
           ("Payer à l'année coûte-t-il moins cher ?", "Chez Clementine, oui : 17 % de moins, soit 890 € HT au lieu de 1 068 € pour l'offre Expertise. LegalPlace affiche 2 mois offerts avec le paiement annuel. Dougs, L-Expert-Comptable.com et Ça Compte Pour Moi facturent au mois, sans engagement.")]
    corps = (intro("un expert-comptable en ligne coûte de 39 à 199 € HT par mois. Pour une société de services sans salarié, comptez de %s à %s HT par an une fois ajoutés l'approbation des comptes et le dépôt au greffe. Le moins cher à l'entrée n'est pas le moins cher sur l'année." % (eur(cout_annuel(D)), eur(cout_annuel(K))))
             + '<h2 id="entree">Les prix d\'entrée par statut</h2>\n' + entree
             + '\n<h2 id="grilles">Les grilles complètes</h2>\n' + t_statuts()
             + '\n<h2 id="cout-annuel">Le coût réel sur un an pour une société</h2>\n<p>Forfait le moins cher qui comprend le bilan et la TVA, plus l\'approbation des comptes, le dépôt au greffe et le logiciel quand il est facturé à part. SASU ou EURL de prestation de services à la TVA, sans salarié, paiement mensuel.</p>\n' + t_annuel()
             + '\n<h2 id="en-plus">Ce qui s\'ajoute au forfait</h2>\n' + plus
             + '\n<h2 id="varier">Ce qui fait varier le prix</h2>\n<ul><li><strong>Le statut</strong> : une société coûte plus cher qu\'une entreprise individuelle, parce qu\'elle ajoute l\'impôt sur les sociétés et les formalités annuelles.</li><li><strong>L\'activité</strong> : le commerce, le BTP et la restauration coûtent plus cher que le conseil (109 € contre 69 € HT chez L-Expert-Comptable.com, 119 € contre 99 € chez Ça Compte Pour Moi en formule Business).</li><li><strong>Le chiffre d\'affaires et le nombre de pièces</strong> : c\'est ce que recouvre le mot « dès ».</li><li><strong>Le niveau d\'accompagnement</strong> : un comptable dédié demande le pack Exclusivité chez Dougs (dès 129 € HT), Business chez Ça Compte Pour Moi (dès 99 € HT), Premium chez Clementine (199 € HT) ; il est compris dès le premier prix chez L-Expert-Comptable.com et Keobiz.</li><li><strong>Les salariés</strong> : la paie se paie à part, par fiche ou par collaborateur.</li></ul>'
             + '\n<h2 id="marche">Les repères du marché</h2>\n<p>%s</p>\n' % AUTRES_COMPARATEURS + cta(D, "Voir les tarifs Dougs") + sources() + "\n" + cocon(P_PRIX))
    annexe(P_PRIX, FIL, "Prix d'un expert-comptable en ligne : les vrais tarifs 2027", "Prix d'un expert-comptable en ligne en 2027 : tarifs par statut et coût annuel",
           "Combien coûte un expert-comptable en ligne ? Prix d'entrée par statut, grilles de 6 cabinets, coût annuel complet d'une société et frais en plus. Relevé le %s." % DATE, corps, faq)


def page_sasu():
    cabs = [c for c in CABINETS if c["annuel"]]
    ordre = sorted(cabs, key=lambda x: (bool(x.get("incomplet")), cout_annuel(x)))
    faq = [("Quel expert-comptable en ligne pour une SASU ?", "Pour une SASU de prestation de services sans salarié, Dougs Sérénité revient à %s HT par an, approbation des comptes, dépôt au greffe et frais de greffe compris. L-Expert-Comptable.com coûte %s par an hors dossier juridique annuel, avec un conseiller dédié et la TVA déclarée par le cabinet." % (plat(eur(cout_annuel(D))), plat(eur(cout_annuel(L))))),
           ("Un expert-comptable est-il obligatoire pour une SASU ?", "Non, aucune loi ne l'impose. Mais une SASU doit tenir une comptabilité complète, établir des comptes annuels, déposer une liasse fiscale et approuver ses comptes chaque année : la plupart des dirigeants confient ce travail à un cabinet."),
           ("Le président de SASU a-t-il besoin de fiches de paie ?", "Oui, s'il se verse une rémunération. Keobiz affiche un pack mandataire à 20 € HT par mois pour 0 à 1 fiche ; Clementine facture 33 € HT pour un salarié, Ça Compte Pour Moi 29 € HT par collaborateur, Dougs à partir de 15 € HT par fiche avec un abonnement de gestion sociale."),
           ("Qui s'occupe de l'approbation des comptes ?", "Dougs la comprend dès Sérénité (99 € HT par mois), avec le dépôt des comptes et les frais de greffe. Keobiz comprend l'assemblée dès Confort et le dépôt dès Plus. Ça Compte Pour Moi facture 420 € HT par exercice, Clementine 249 € HT par an hors frais de formalités."),
           ("Peut-on créer sa SASU avec le même cabinet ?", "Oui. Keobiz offre la création, Clementine et LegalPlace l'offrent avec l'accompagnement comptable, L-Expert-Comptable.com la propose gratuitement hors frais de tiers, Dougs la propose avec un juriste, Ça Compte Pour Moi parmi ses missions juridiques.")]
    corps = (intro("pour une SASU ou une EURL de services sans salarié, <strong>Dougs Sérénité</strong> est le moins cher sur l'année (%s HT, formalités et frais de greffe compris). <strong>L-Expert-Comptable.com</strong> a le prix d'entrée le plus bas (69 € HT par mois) avec un conseiller dédié, dossier juridique annuel en plus." % eur(cout_annuel(D)))
             + '<h2 id="cout">Le coût sur un an</h2>\n<p>Une société doit, chaque année, établir ses comptes, déposer sa liasse fiscale, approuver ses comptes en assemblée et les déposer au greffe. Le tableau additionne le forfait, ces formalités et le logiciel quand il est facturé à part.</p>\n' + t_annuel()
             + '\n<h2 id="classement">Le classement par coût annuel</h2>\n<ol>%s</ol>' % "".join("<li><strong>%s</strong> : %s HT par an%s. %s</li>" % (c["nom"], eur(cout_annuel(c)), ", " + c["incomplet"] if c.get("incomplet") else "", c["annuel"][3]) for c in ordre)
             + '\n<h2 id="formules">Les formules pour une société</h2>\n' + "".join("<h3>%s</h3>\n%s\n" % (c["nom"], table(["Formule", "Prix / mois HT", "Ce qu'elle comprend"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in c["societe"]])) for c in CABINETS)
             + '\n<h2 id="inclus">Qui fait quoi</h2>\n' + t_quoi()
             + '\n<h2 id="dirigeant">La paie du dirigeant et des salariés</h2>\n' + t_paie()
             + '\n<h2 id="engagement">Engagement et création</h2>\n' + t_engagement()
             + '\n<h2 id="choisir">Lequel choisir ?</h2>\n<p><strong>Le coût annuel le plus bas, tout compris :</strong> Dougs Sérénité.</p><p><strong>Un conseiller attitré dès le premier prix :</strong> L-Expert-Comptable.com ou Keobiz.</p><p><strong>Tester sans risque :</strong> Ça Compte Pour Moi, 3 mois satisfait ou remboursé.</p><p><strong>Un compte pro pour le dépôt de capital :</strong> voir <a href="/comparatifs/compte-pro-sasu.html">compte pro pour SASU</a>.</p>\n'
             + cta(D, "Voir les tarifs Dougs") + sources() + "\n" + cocon(P_SASU))
    annexe(P_SASU, FIL, "Expert-comptable en ligne pour SASU et EURL : le comparatif 2027", "Expert-comptable en ligne pour SASU et EURL 2027 : coût annuel et comparatif",
           "Quel expert-comptable en ligne pour une SASU ou une EURL ? Coût annuel de 6 cabinets, formules, formalités annuelles, paie du dirigeant. Relevé le %s." % DATE, corps, faq)


def page_lmnp():
    immo = [c for c in CABINETS if c["immo_prix"]]
    rows = [["<strong>Dougs</strong>", "Immo Liberté dès 39 € HT · Immo Sérénité dès 49 € HT", "Bilan et liasse fiscale attestés, conseil illimité, application. Sérénité ajoute la télédéclaration en un clic et le procès-verbal d'assemblée annuelle.", "Sans engagement, 30 jours d'essai"],
            ["<strong>Keobiz</strong>", "Pack Immo dès 49 € HT, plus 10 € HT par bien immobilier", "Bilan validé par un expert-comptable, télédéclarations, chargé de mission, portail Keobiz.", "Contrat d'un exercice fiscal, préavis de 3 mois"],
            ["<strong>Ça Compte Pour Moi</strong>", "Propriétaire immobilier : dès 49 € HT", "Comptes annuels, déclarations fiscales, Pennylane.", "Sans engagement, 3 mois satisfait ou remboursé"]]
    faq = [("Quel expert-comptable en ligne pour un LMNP ?", "Dougs affiche le prix le plus bas : Immo Liberté dès 39 € HT par mois, sans engagement, avec bilan et liasse fiscale attestés. Keobiz démarre à 49 € HT par mois plus 10 € par bien, Ça Compte Pour Moi à 49 € HT par mois."),
           ("Un expert-comptable est-il obligatoire en LMNP ?", "Non. Au régime micro-BIC, il suffit de déclarer ses recettes. Au régime réel, il faut tenir une comptabilité, calculer les amortissements et déposer une liasse fiscale : c'est ce travail que la plupart des loueurs confient à un cabinet."),
           ("Comment est compté un bien immobilier ?", "Chez Dougs, un bien se définit par son adresse : plusieurs appartements, garages ou parkings situés à la même adresse comptent pour un seul bien. Chez Keobiz, le pack Immo ajoute 10 € HT par mois et par bien."),
           ("Et pour une SCI ?", "Les packs Immo de Dougs couvrent les SCI à l'impôt sur les sociétés, le pack Immo de Keobiz les SCI et la location meublée. Dougs Immo Sérénité (dès 49 € HT) comprend le procès-verbal d'assemblée annuelle."),
           ("Les honoraires sont-ils déductibles des loyers ?", "Au régime réel, les honoraires de comptabilité sont une charge déductible des recettes locatives.")]
    corps = (intro("pour une location meublée ou une SCI, <strong>Dougs</strong> affiche le prix le plus bas (Immo Liberté dès 39 € HT par mois, sans engagement). <strong>Keobiz</strong> et <strong>Ça Compte Pour Moi</strong> démarrent à 49 € HT par mois ; Keobiz ajoute 10 € par bien.")
             + '<h2 id="tarifs">Les offres pour la location meublée et les SCI</h2>\n' + table(["Cabinet", "Prix / mois HT", "Ce que comprend l'offre", "Engagement"], rows)
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">Clementine affiche les mêmes offres pour les SCI et la location meublée que pour les sociétés (89, 139 et 199 € HT par mois). LegalPlace accepte les SCI, sans prix affiché. L-Expert-Comptable.com n\'affiche pas d\'offre dédiée.</p>'
             + '\n<h2 id="annee">Le coût sur un an</h2>\n' + table(["Cabinet", "Formule", "Coût annuel HT"], [["<strong>Dougs</strong>", "Immo Liberté, dès 39 € × 12", eur(39 * 12)], ["<strong>Dougs</strong>", "Immo Sérénité, dès 49 € × 12", eur(49 * 12)], ["<strong>Ça Compte Pour Moi</strong>", "Propriétaire immobilier, dès 49 € × 12", eur(49 * 12)], ["<strong>Keobiz</strong>", "Pack Immo, dès 49 € × 12, plus 10 € par mois et par bien", "%s, plus %s par bien" % (eur(49 * 12), eur(120))]])
             + '\n<h2 id="reel">Micro-BIC ou régime réel : quand le cabinet se justifie</h2>\n<p>Au micro-BIC, les recettes se déclarent sans comptabilité : un cabinet n\'est pas nécessaire. Au régime réel, les charges et l\'amortissement du bien et du mobilier se déduisent des loyers, ce qui demande une comptabilité et une liasse fiscale chaque année. Le coût du cabinet est lui-même déductible.</p>'
             + '\n<h2 id="choisir">Lequel choisir ?</h2>\n<p><strong>Un ou plusieurs biens, sans engagement :</strong> Dougs Immo Liberté.</p><p><strong>Une SCI à l\'IS avec assemblée annuelle :</strong> Dougs Immo Sérénité.</p><p><strong>Un interlocuteur attitré :</strong> Keobiz, avec un contrat d\'un exercice.</p><p><strong>Pennylane et trois mois de garantie :</strong> Ça Compte Pour Moi.</p>\n'
             + cta(D, "Voir les offres Immo de Dougs") + sources(immo) + "\n" + cocon(P_LMNP))
    annexe(P_LMNP, FIL, "Expert-comptable en ligne pour LMNP et SCI : le comparatif 2027", "Expert-comptable en ligne LMNP et SCI 2027 : tarifs et comparatif",
           "Quel expert-comptable en ligne pour une location meublée (LMNP) ou une SCI ? Dougs dès 39 € HT, Keobiz et Ça Compte Pour Moi dès 49 € HT. Relevé le %s." % DATE, corps, faq)


def page_liberal():
    """Entreprise individuelle et profession libérale : uniquement les offres relevées sur les pages de tarifs (champ « ei »)."""
    # (cabinet, offre retenue, prix mensuel « dès », supplément annuel, précision)
    an = [(L, "Professions médicales", 39, 107.88, "Application Tiime : 107,88 € par an après 6 mois offerts"), (D, "Essentiel (entrepreneur individuel en BNC)", 49, 0, "Rien à ajouter"),
          (M, "Profession libérale, première formule", 59, 0, "Rien à ajouter"), (L, "Consultants, freelances", 69, 215.88, "Application Tiime : 215,88 € par an après 6 mois offerts"),
          (D, "Liberté (entrepreneur individuel à la TVA)", 79, 0, "Rien à ajouter"), (K, "Easy (entreprise individuelle)", 79, 0, "Rien à ajouter"), (CL, "Expertise", 89, 0, "Rien à ajouter")]
    an.sort(key=lambda x: x[2] * 12 + x[3])
    faq = [("Quel expert-comptable en ligne pour une profession libérale ?", "Pour une profession médicale, L-Expert-Comptable.com affiche le prix le plus bas : dès 39 € HT par mois, avec un conseiller dédié et la liasse fiscale 2035, application Tiime en plus. Pour un entrepreneur individuel en BNC, Dougs Essentiel démarre à 49 € HT par mois, sans engagement. Ça Compte Pour Moi démarre à 59 € HT par mois."),
           ("Combien coûte un expert-comptable en ligne pour une entreprise individuelle ?", "Sur un an, à partir de %s HT chez %s (%s) et de %s chez %s (%s). Keobiz Easy démarre à 79 € HT par mois, Clementine à 89 € HT par mois." % (plat(eur(an[0][2] * 12 + an[0][3])), an[0][0]["nom"], an[0][1], plat(eur(an[1][2] * 12 + an[1][3])), an[1][0]["nom"], an[1][1])),
           ("Un expert-comptable est-il obligatoire pour une profession libérale ?", "Non. Au régime micro-BNC, un livre des recettes suffit. Au régime de la déclaration contrôlée, il faut tenir une comptabilité et déposer une déclaration 2035 chaque année : c'est ce travail que beaucoup de professionnels confient à un cabinet."),
           ("Y a-t-il des formalités annuelles à payer en plus ?", "Non pour une entreprise individuelle : elle n'a ni assemblée générale ni comptes à déposer au greffe. Ces formalités ne concernent que les sociétés."),
           ("Et pour un micro-entrepreneur ?", "Un micro-entrepreneur n'établit pas de bilan : il tient un livre des recettes, et un registre des achats s'il vend des marchandises. Un cabinet n'est donc généralement pas nécessaire. LegalPlace prévoit ce cas dans son questionnaire de tarifs (micro-entreprise et entreprise individuelle), sans prix affiché.")]
    corps = (intro("pour une profession libérale ou une entreprise individuelle, les prix d'entrée vont de <strong>39 € HT par mois</strong> (L-Expert-Comptable.com, professions médicales) à 89 € HT (Clementine). <strong>Dougs Essentiel</strong> démarre à 49 € HT par mois pour un entrepreneur individuel en BNC, sans engagement.")
             + '<h2 id="tarifs">Les offres pour les entreprises individuelles et les professions libérales</h2>\n'
             + table(["Cabinet", "Offre et prix par mois", "Engagement", "Essai ou garantie"], [["<strong>%s</strong>" % nomlie(c), c["ei"], c["engagement"], c["essai"]] for c in CABINETS])
             + '\n<h2 id="annee">Le coût sur un an</h2>\n<p>Prix d\'entrée de chaque offre sur douze mois, hors taxes. Une entreprise individuelle n\'a ni assemblée ni dépôt des comptes au greffe : il n\'y a pas de formalités annuelles à ajouter.</p>\n'
             + table(["Cabinet", "Offre", "Forfait sur 12 mois", "À ajouter", "Coût annuel HT, à partir de"], [["<strong>%s</strong>" % c["nom"], o, "%s × 12 = %s" % (eur(p), eur(p * 12)), prec, "<strong>%s</strong>" % eur(p * 12 + plus)] for c, o, p, plus, prec in an])
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">LegalPlace affiche un prix d\'appel à partir de 39 € par mois ; le prix exact sort d\'un questionnaire, il n\'est donc pas calculé ici.</p>'
             + '\n<h2 id="regime">Micro-BNC ou déclaration contrôlée : quand le cabinet se justifie</h2>\n<p>Au micro-BNC, les recettes se déclarent sans comptabilité complète : un livre des recettes suffit, et un cabinet n\'est pas nécessaire. Au régime de la déclaration contrôlée, les dépenses réelles se déduisent des recettes, ce qui demande une comptabilité et une déclaration 2035 chaque année. Les honoraires du cabinet sont eux-mêmes une dépense déductible.</p>'
             + '\n<h2 id="micro">Et en micro-entreprise ?</h2>\n<p>Un micro-entrepreneur n\'établit pas de bilan : il tient un livre des recettes, et un registre des achats s\'il vend des marchandises. Un cabinet n\'est donc généralement pas nécessaire. LegalPlace prévoit ce cas dans son questionnaire de tarifs (micro-entreprise et entreprise individuelle), sans prix affiché.</p>'
             + '\n<h2 id="choisir">Lequel choisir ?</h2>\n<p><strong>Profession médicale :</strong> L-Expert-Comptable.com (dès 39 € HT par mois, conseiller dédié, liasse 2035 ; Tiime en plus).</p><p><strong>Entrepreneur individuel en BNC, sans engagement :</strong> Dougs Essentiel (dès 49 € HT par mois).</p>'
               '<p><strong>Pennylane et trois mois de garantie :</strong> Ça Compte Pour Moi (dès 59 € HT par mois).</p><p><strong>Un interlocuteur attitré :</strong> Keobiz Easy (dès 79 € HT par mois, contrat d\'un exercice).</p>\n'
             + cta(L, "Voir les offres de L-Expert-Comptable.com") + sources() + "\n" + cocon(P_LIB))
    annexe(P_LIB, FIL, "Expert-comptable en ligne pour profession libérale et entreprise individuelle : le comparatif 2027", "Expert-comptable en ligne profession libérale 2027 : tarifs et comparatif",
           "Quel expert-comptable en ligne pour une profession libérale ou une entreprise individuelle ? L-Expert-Comptable.com dès 39 € HT, Dougs dès 49 € HT, Ça Compte Pour Moi dès 59 € HT. Relevé le %s." % DATE, corps, faq)


def page_duel():
    crit = [("Note Selectum", fr(D["note"]) + "/10", fr(K["note"]) + "/10"), ("Prix d'entrée pour une société", "Liberté dès 79 € HT par mois", "Easy dès 89 € HT par mois"),
            ("Entreprise individuelle", D["ei"], K["ei"]), ("Location meublée, SCI", D["immo"], K["immo"]),
            ("Coût annuel complet d'une société de services", "%s (Sérénité)" % eur(cout_annuel(D)), "%s (Plus)" % eur(cout_annuel(K))),
            ("Déclarations de TVA", D["tva"], K["tva"]), ("Conseil", D["conseil"], K["conseil"]), ("Interlocuteur dédié", D["dedie"], K["dedie"]),
            ("Formalités annuelles", D["juridique"], K["juridique"]), ("Paie", D["paie"], K["paie"]), ("Logiciel", D["logiciel"], K["logiciel"]),
            ("Engagement", D["engagement"], K["engagement"]), ("Essai", D["essai"], K["essai"]), ("Avis clients", D["avis"], K["avis"])]
    faq = [("Dougs ou Keobiz : lequel est le moins cher ?", "Dougs. Pour une société de services sans salarié, avec l'approbation des comptes et le dépôt au greffe, Dougs Sérénité revient à %s HT par an et Keobiz Plus à %s. À l'entrée, Dougs Liberté démarre à 79 € HT par mois, Keobiz Easy à 89 € HT." % (plat(eur(cout_annuel(D))), plat(eur(cout_annuel(K))))),
           ("Quelle différence entre Dougs et Keobiz ?", "Dougs est sans engagement, avec un conseil illimité et son propre logiciel, mais sans comptable dédié avant le pack Exclusivité (dès 129 € HT). Keobiz attribue un chargé de mission dédié dès le premier pack et travaille sur Pennylane, avec un contrat conclu pour un exercice fiscal."),
           ("Peut-on quitter Keobiz en cours d'année ?", "Le contrat Keobiz est conclu pour la durée d'un exercice fiscal, avec tacite reconduction ; il se résilie par écrit 3 mois avant la date de clôture. Dougs s'arrête du jour au lendemain : seul le mois commencé est dû."),
           ("Lequel choisir avec des salariés ?", "Keobiz affiche des forfaits de paie : 40 € HT par mois de 0 à 2 fiches, 65 € de 3 à 5, 90 € de 6 à 8, DSN comprise. Dougs facture à partir de 15 € HT par fiche, avec un abonnement de gestion sociale en plus.")]
    corps = (intro("<strong>Dougs</strong> (%s/10) est moins cher et sans engagement : %s HT par an pour une société de services, formalités comprises, contre %s chez Keobiz. <strong>Keobiz</strong> (%s/10) attribue un chargé de mission dédié dès le premier pack et télédéclare la TVA, avec un contrat d'un exercice." % (fr(D["note"]), eur(cout_annuel(D)), eur(cout_annuel(K)), fr(K["note"])))
             + '<h2 id="tableau">Dougs et Keobiz en un tableau</h2>\n' + table(["Critère", "Dougs", "Keobiz"], [["<strong>%s</strong>" % a, b, c] for a, b, c in crit])
             + '\n<h2 id="formules">Les formules pour une société</h2>\n<h3>Dougs</h3>\n' + table(["Pack", "Prix / mois HT", "Ce qu'il comprend"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in D["societe"]])
             + '\n<h3>Keobiz</h3>\n' + table(["Pack", "Prix / mois HT", "Ce qu'il comprend"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in K["societe"]])
             + '\n<h2 id="cout">Le coût sur un an</h2>\n' + t_annuel([D, K])
             + '\n<h2 id="choisir">Lequel choisir ?</h2>\n<p><strong>Choisissez Dougs</strong> %s.</p><p><strong>Choisissez Keobiz</strong> %s.</p>' % (D["pour"], K["pour"])
             + '\n<p style="text-align:center;margin:22px 0;"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir Dougs →</a> <a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir Keobiz →</a></p>\n' % (D["go"], K["go"])
             + sources([D, K]) + "\n" + cocon(P_DUEL))
    annexe(P_DUEL, [("Accueil", "/"), ("Comparatifs", "/comparaisons.html"), ("Expert-comptable en ligne", COMP)], "Dougs vs Keobiz : quel expert-comptable en ligne choisir ?", "Dougs vs Keobiz 2027 : quel expert-comptable en ligne choisir ?",
           "Dougs ou Keobiz : prix, coût annuel complet, TVA, interlocuteur dédié, engagement, paie. Tarifs officiels relevés le %s." % DATE, corps, faq)


def entree(c): return c.get("soc") or "%s %s HT par mois" % (c["societe"][0][0], c["societe"][0][1])
def annuel_txt(c):
    return "%s (%s)%s" % (eur(cout_annuel(c)), c["annuel"][0], ", " + c["incomplet"] if c.get("incomplet") else "")
def duel(a, b):
    """Duel généré à partir des seules données relevées ; aucun écart de prix n'est affirmé si un coût annuel est incomplet."""
    A, B = a["nom"], b["nom"]
    crit = [("Note Selectum", fr(a["note"]) + "/10", fr(b["note"]) + "/10"), ("Prix d'entrée pour une société", entree(a), entree(b)),
            ("Entreprise individuelle", a["ei"], b["ei"]), ("Location meublée, SCI", a["immo"], b["immo"]),
            ("Coût annuel d'une société de services", annuel_txt(a), annuel_txt(b)),
            ("Déclarations de TVA", a["tva"], b["tva"]), ("Conseil", a["conseil"], b["conseil"]), ("Interlocuteur dédié", a["dedie"], b["dedie"]),
            ("Formalités annuelles", a["juridique"], b["juridique"]), ("Paie", a["paie"], b["paie"]), ("Logiciel", a["logiciel"], b["logiciel"]),
            ("Engagement", a["engagement"], b["engagement"]), ("Essai", a["essai"], b["essai"]), ("Avis clients", a["avis"], b["avis"])]
    ca, cb = plat(eur(cout_annuel(a))), plat(eur(cout_annuel(b)))
    if a.get("incomplet") or b.get("incomplet"):
        inc, comp = (a, b) if a.get("incomplet") else (b, a)
        cher = ("Le forfait %s de %s revient à %s HT par an, %s ; %s de %s revient à %s HT, formalités annuelles comprises. "
                "La comparaison n'est complète qu'une fois connu le prix des formalités annuelles chez %s : il n'est pas affiché pour cette offre."
                % (inc["annuel"][0], inc["nom"], plat(eur(cout_annuel(inc))), inc["incomplet"], comp["annuel"][0], comp["nom"], plat(eur(cout_annuel(comp))), inc["nom"]))
        bref = ("<strong>%s</strong> (%s/10) : %s <strong>%s</strong> (%s/10) : %s Sur un an, %s revient à %s HT formalités comprises ; %s à %s, %s."
                % (A, fr(a["note"]), a["accroche"], B, fr(b["note"]), b["accroche"], comp["nom"], eur(cout_annuel(comp)), inc["nom"], eur(cout_annuel(inc)), inc["incomplet"]))
    else:
        moins, plus = (a, b) if cout_annuel(a) <= cout_annuel(b) else (b, a)
        cher = ("%s. Pour une société de services sans salarié, avec l'approbation des comptes et le dépôt au greffe, %s %s revient à %s HT par an et %s %s à %s."
                % (moins["nom"], moins["nom"], moins["annuel"][0], plat(eur(cout_annuel(moins))), plus["nom"], plus["annuel"][0], plat(eur(cout_annuel(plus)))))
        bref = ("<strong>%s</strong> (%s/10) : %s <strong>%s</strong> (%s/10) : %s Sur un an, pour une société de services, formalités comprises : %s chez %s, %s chez %s."
                % (A, fr(a["note"]), a["accroche"], B, fr(b["note"]), b["accroche"], eur(cout_annuel(a)), A, eur(cout_annuel(b)), B))
    faq = [("%s ou %s : lequel est le moins cher ?" % (A, B), cher),
           ("Y a-t-il un engagement chez %s et chez %s ?" % (A, B), "%s : %s %s : %s" % (A, a["engagement"], B, b["engagement"])),
           ("Qui déclare la TVA chez %s et chez %s ?" % (A, B), "%s : %s. %s : %s." % (A, a["tva"][0].lower() + a["tva"][1:], B, b["tva"][0].lower() + b["tva"][1:])),
           ("%s ou %s avec des salariés ?" % (A, B), "%s : %s. %s : %s." % (A, a["paie"][0].lower() + a["paie"][1:], B, b["paie"][0].lower() + b["paie"][1:]))]
    path = p_duel(a, b)
    corps = (intro(bref)
             + '<h2 id="tableau">%s et %s en un tableau</h2>\n' % (A, B) + table(["Critère", A, B], [["<strong>%s</strong>" % x, y, z] for x, y, z in crit])
             + '\n<h2 id="formules">Les formules</h2>\n<h3>%s</h3>\n' % A + table(["Formule", "Prix / mois HT", "Ce qu'elle comprend"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in a["societe"]])
             + '\n<h3>%s</h3>\n' % B + table(["Formule", "Prix / mois HT", "Ce qu'elle comprend"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in b["societe"]])
             + '\n<h2 id="cout">Le coût sur un an</h2>\n' + t_annuel([a, b])
             + '\n<h2 id="choisir">Lequel choisir ?</h2>\n<p><strong>Choisissez %s</strong> %s.</p><p><strong>Choisissez %s</strong> %s.</p>' % (A, a["pour"], B, b["pour"])
             + '\n<p style="text-align:center;margin:22px 0;"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir %s →</a> <a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir %s →</a></p>\n' % (a["go"], A, b["go"], B)
             + sources([a, b]) + "\n" + cocon(path))
    annexe(path, [("Accueil", "/"), ("Comparatifs", "/comparaisons.html"), ("Expert-comptable en ligne", COMP)], "%s vs %s : quel expert-comptable en ligne choisir ?" % (A, B), "%s vs %s 2027 : quel expert-comptable en ligne choisir ?" % (A, B),
           "%s ou %s : prix, coût annuel, TVA, interlocuteur dédié, engagement, paie. Tarifs officiels relevés le %s." % (A, B, DATE), corps, faq)


def page_avis(c):
    n = c["nom"]
    rang = CABINETS.index(c) + 1
    faq = [("Combien coûte %s ?" % n, "%s : %s par mois, hors taxes. %s. %s. Prix relevés le %s." % ("Offres" if c.get("soc") else "Pour une société", " · ".join("%s %s" % (f[0], f[1]) for f in c["societe"]), c["ei"], c["immo"], DATE)),
           ("Y a-t-il un engagement chez %s ?" % n, c["engagement"]),
           ("Les formalités annuelles sont-elles comprises chez %s ?" % n, c["juridique"] + "."),
           ("%s fait-il les fiches de paie ?" % n, "Oui, en plus du forfait comptable : %s." % (c["paie"][0].lower() + c["paie"][1:])),
           ("Pour qui %s est-il adapté ?" % n, "%s convient %s." % (n, c["pour"]))]
    corps = (intro("%s Note Selectum : <strong>%s/10</strong>, %d<sup>e</sup> sur %d dans notre <a href=\"%s\">comparatif des experts-comptables en ligne</a>." % (c["accroche"], fr(c["note"]), rang, len(CABINETS), COMP) if rang > 1
                   else "%s Note Selectum : <strong>%s/10</strong>, premier de notre <a href=\"%s\">comparatif des experts-comptables en ligne</a>." % (c["accroche"], fr(c["note"]), COMP))
             + '<h2 id="tarifs">Tarifs %s%s (vérifiés le %s)</h2>\n' % (n, "" if c.get("soc") else " pour une société", DATE) + table(["Formule", "Prix / mois HT", "Ce qu'elle comprend"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in c["societe"]])
             + '\n<h2 id="statuts">Les autres statuts</h2>\n' + table(["Statut", "Tarif"], [["<strong>Entreprise individuelle, profession libérale</strong>", c["ei"]], ["<strong>Location meublée, SCI</strong>", c["immo"]]])
             + '\n<h2 id="cout">Ce que coûte vraiment %s sur un an</h2>\n<p>Pour une SASU ou une EURL de prestation de services à la TVA, sans salarié, avec le bilan, la TVA, l\'approbation des comptes et le dépôt au greffe :</p>\n' % n + t_annuel([c])
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">Comparaison avec les autres cabinets : <a href="%s#cout-annuel">coût annuel complet</a>.</p>' % COMP
             + '\n<h2 id="inclus">Ce qui est compris, ce qui ne l\'est pas</h2>\n' + table(["Poste", n], [["<strong>Déclarations de TVA</strong>", c["tva"]], ["<strong>Conseil</strong>", c["conseil"]], ["<strong>Interlocuteur dédié</strong>", c["dedie"]], ["<strong>Formalités annuelles</strong>", c["juridique"]],
                                                                                                        ["<strong>Paie</strong>", c["paie"]], ["<strong>Logiciel</strong>", c["logiciel"]], ["<strong>Facturation électronique</strong>", c["efacture"]], ["<strong>Création d'entreprise</strong>", c["creation"]], ["<strong>Autres options</strong>", c["autres"]]])
             + '\n<h2 id="engagement">Engagement et essai</h2><p>%s %s.</p>' % (c["engagement"], c["essai"][0].upper() + c["essai"][1:])
             + '\n<h2 id="avis">Points forts et limites</h2>\n<p><strong>Points forts</strong></p><ul>%s</ul><p><strong>Limites</strong></p><ul>%s</ul>' % ("".join("<li>%s</li>" % x for x in c["forts"]), "".join("<li>%s</li>" % x for x in c["limites"]))
             + '\n<h2 id="clients">Avis clients</h2><p>%s. Notes relevées le %s.%s Contact : %s.</p>\n' % (c["avis"], DATE_AVIS, " %s." % c["clients"] if c["clients"] else "", c["canaux"].lower()) + cta(c)
             + '\n<h2 id="alternatives">Les alternatives</h2>\n' + table(["Cabinet", "Note", "À retenir"], [["<strong>%s</strong>" % nomlie(x), fr(x["note"]) + "/10", x["accroche"]] for x in CABINETS if x is not c])
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">Source : <a href="%s" target="_blank" rel="nofollow noopener">page de tarifs %s</a>, relevée le %s. Prix HT.</p>\n' % (c["source"], n, DATE) + cocon(lien_avis(c)))
    na = NOM_AVIS.get(c["slug"], n)
    annexe(lien_avis(c), [("Accueil", "/"), ("Avis", "/avis.html"), ("Expert-comptable en ligne", COMP)], "Avis %s : tarifs réels, engagement et formalités" % na, "Avis %s 2027 : tarifs réels, coût annuel et engagement" % na,
           "Avis %s : %s Note %s/10. Tarifs relevés le %s." % (na, plat(c["accroche"]), fr(c["note"]), DATE), corps, faq)


# ------------------------------------------------------------------ menu, hubs, redirections
NAV_OLD = '            <a href="/comparatifs/logiciels-comptabilite.html">Comptabilité</a>\n'
NAV_NEW = NAV_OLD + '            <a href="%s">Expert-comptable en ligne</a>\n' % COMP
def maillage():
    n = 0
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "node_modules/", "youtube/")) or f.startswith("google"): continue
        t = open(f, encoding="utf-8").read()
        if '%s">Expert-comptable en ligne</a>' % COMP in t or NAV_OLD not in t: continue
        open(f, "w", encoding="utf-8").write(t.replace(NAV_OLD, NAV_NEW)); n += 1
    f = "autres-comparatifs.html"; t = open(f, encoding="utf-8").read()
    m = re.search(r'<a class="ac-card" href="/comparatifs/logiciel-paie\.html">.*?</a>', t, re.S)
    if m and 'class="ac-card" href="%s"' % COMP not in t:
        open(f, "w", encoding="utf-8").write(t[:m.end()] + '\n      <a class="ac-card" href="%s"><span class="ac-name">Expert-comptable en ligne</span><span class="ac-badge ac-live">En ligne</span></a>' % COMP + t[m.end():])
    f = "comparaisons.html"; t = open(f, encoding="utf-8").read()
    m = re.search(r'<a href="/comparatifs/payfit-vs-macompta-paie\.html" class="hub-item">.*?</a>\n?', t, re.S)
    if m and 'href="%s"' % P_DUEL not in t:
        open(f, "w", encoding="utf-8").write(t[:m.end()] + '<a href="%s" class="hub-item">Dougs <span>vs</span> Keobiz</a>\n' % P_DUEL + t[m.end():])
    t = open(f, encoding="utf-8").read()
    for x, y in DUELS:
        p = p_duel(PAR[x], PAR[y])
        if 'href="%s"' % p not in t:
            ancre = '<a href="%s" class="hub-item">Dougs <span>vs</span> Keobiz</a>\n' % P_DUEL
            t = t.replace(ancre, ancre + '<a href="%s" class="hub-item">%s <span>vs</span> %s</a>\n' % (p, PAR[x]["nom"], PAR[y]["nom"]), 1)
    open(f, "w", encoding="utf-8").write(t)
    f = "avis.html"; t = open(f, encoding="utf-8").read()
    ancre = '<a href="/avis/malibou.html" class="hub-item">Avis malibou</a>\n'
    ajout = "".join('<a href="%s" class="hub-item">Avis %s</a>\n' % (lien_avis(c), NOM_AVIS.get(c["slug"], c["nom"])) for c in CABINETS if 'href="%s"' % lien_avis(c) not in t)
    if ajout and ancre in t: open(f, "w", encoding="utf-8").write(t.replace(ancre, ancre + ajout, 1))
    # liens depuis les comparatifs voisins
    for f, ancre in (("comparatifs/logiciels-comptabilite.html", "logiciels de comptabilité"), ("comparatifs/logiciel-paie.html", "logiciels de paie")):
        t = open(f, encoding="utf-8").read()
        if COMP in t[t.index("</header>"):]: continue
        bloc = '<div class="highlight-box" data-ec="1"><p>👉 Vous préférez déléguer à un cabinet ? Voir notre <a href="%s">comparatif des experts-comptables en ligne</a> : 6 cabinets, tarifs par statut et coût annuel complet.</p></div>\n      ' % COMP
        i = t.find('<h2 id="sources">')
        if i < 0: i = t.find('<div class="faq">')
        if i > 0: open(f, "w", encoding="utf-8").write(t[:i] + bloc + t[i:])
    f = "_redirects"; t = open(f, encoding="utf-8").read()
    for c in CABINETS:
        if not re.search(r"^%s\s" % re.escape(c["go"]), t, re.M): t = t.rstrip("\n") + "\n%-22s %s 302\n" % (c["go"], c["url"])
    open(f, "w", encoding="utf-8").write(t)
    f = "sitemap.xml"; t = open(f, encoding="utf-8").read()
    for p in [COMP, P_PRIX, P_SASU, P_LMNP, P_LIB, P_DUEL] + [p_duel(PAR[x], PAR[y]) for x, y in DUELS] + [lien_avis(c) for c in CABINETS]:
        if "<loc>%s%s</loc>" % (BASE, p) not in t and "<loc>%s%s</loc>" % (BASE, p[:-5]) not in t:
            modele = re.search(r"<url>\s*<loc>%s/comparatifs/logiciel-paie(\.html)?</loc>.*?</url>" % re.escape(BASE), t, re.S)
            ext = modele.group(1) or ""
            t = t.replace(modele.group(0), modele.group(0) + "\n" + re.sub(r"<loc>.*?</loc>", "<loc>%s%s</loc>" % (BASE, p[:-5] + ext), modele.group(0)), 1)
    open(f, "w", encoding="utf-8").write(t)
    return n


if __name__ == "__main__":
    for _ in range(2):          # deux passes : le menu ajouté par maillage() est repris dans les pages générées
        build_comparatif(); page_prix(); page_sasu(); page_lmnp(); page_duel(); page_liberal()
        for c in CABINETS: page_avis(c)
        for x, y in DUELS: duel(PAR[x], PAR[y])
        n = maillage()
    print("expert-comptable en ligne : " + " · ".join("%s %s" % (c["nom"], fr(c["note"])) for c in CABINETS))
