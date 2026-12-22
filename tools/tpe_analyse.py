#!/usr/bin/env python3
"""Comparatif TPE principal : section « Ce que la grille ne dit pas » (analyse acteur par acteur). Idempotent.

    python3 tools/tpe_analyse.py      (depuis la racine du repo)

Contenu : les clauses qui changent le coût réel (tableau), trois calculs que les grilles ne montrent pas (virements
myPOS, cartes professionnelles chez Qonto, sortie d'un contrat Flatpay), puis pour chaque acteur les conditions à
connaître et ce qui revient dans les avis de commerçants, enfin le classement des autres comparateurs.
Sources relevées le 22/12/2026 : pages officielles (myPOS, Qonto, PayPal, SumUp), conditions générales Flatpay du
1er mars 2026 (lues à travers plusieurs comparateurs concordants : la page officielle ne s'est pas chargée),
avis Trustpilot et comparateurs cités. Reddit n'est pas accessible aux outils de Claude.
Le classement et les notes de la page ne sont pas modifiés par ce script.
"""
import json, re

PAGE = "comparatifs/terminaux-paiement.html"
DATE = "22 décembre 2026"
EXT = ' target="_blank" rel="nofollow noopener"'


def a(url, txt):
    return '<a href="%s"%s>%s</a>' % (url, EXT, txt)


def tbl(tetes, lignes):
    return ('<div class="comparison-table-wrap"><table class="comparison-table" style="font-size:.9rem;"><thead><tr>' + "".join("<th>%s</th>" % x for x in tetes) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join("<td>%s</td>" % c for c in l) + "</tr>" for l in lignes) + "</tbody></table></div>\n")


def fr(x, d=2):
    return ("%.*f" % (d, x + 1e-9)).replace(".", ",")


CLAUSES = [
 ["<strong>SumUp</strong>", "Aucun sans abonnement ; 12 ou 24 mois sur les formules Plus et Max", "Rien à payer sans vente", "Le lendemain, week-ends inclus", "Compris", "1,75 %, comme les autres cartes"],
 ["<strong>Qonto</strong>", "Aucun sur le terminal", "L'abonnement du compte Qonto, dès 9 € HT par mois", "Sur le compte Qonto, le jour ouvré suivant", "Sans objet : l'argent arrive sur le compte bancaire", "2,6 % au lieu de 0,7 %"],
 ["<strong>PayPal POS (ex-Zettle)</strong>", "Aucun", "Rien à payer sans vente", "Sur le solde PayPal, en quelques minutes", "Virement vers la banque selon le calendrier choisi", "1,75 %, taux unique"],
 ["<strong>myPOS</strong>", "Aucun, sans frais de résiliation", "20 € après 10 mois sans transaction, avec 2 mois de préavis", "Sur le compte myPOS, instantanément, 24 h/24", "1 € par virement SEPA (One) ; 15 gratuits puis 0,50 € (Plus) ; 30 gratuits puis 0,25 € (Pro)", "2,69 % (One) ou 2,49 % (Plus, Pro), American Express comprise"],
 ["<strong>Flatpay</strong>", "36 mois", "50 € HT par mois et par terminal sous 1 300 € TTC encaissés", "Sur votre compte bancaire, chaque jour ouvré", "Compris", "1,29 % au maximum, taux unique"],
]
QONTO_PARTS = [0, 5, 10, 25, 50, 55, 75]
AUTRES = ('Ailleurs, SumUp arrive aussi en tête : ' + a("https://www.detective-banque.fr/terminal-de-paiement/terminal-de-paiement-mobile/", "Détective Banque") + ' le classe premier devant Flatpay et myPOS, '
          + a("https://selectra.info/finance/guides/banque-pro/tpe-sans-frais", "Selectra") + ' retient le SumUp Solo Lite pour son équilibre global, et ' + a("https://hackceleration.com/fr/labs/meilleur/terminal-de-paiement", "Hackceleration")
          + ' le recommande à la plupart des indépendants. ' + a("https://qonto.com/fr/blog/methodes-de-paiement/terminal-tpe/tpe-comparatif", "Qonto, sur son propre blog") + ', se place premier devant SumUp et PayPal POS. '
          'Notre classement met SumUp devant pour les petits volumes et l\'absence de compte imposé, et Qonto deuxième parce qu\'il devient le moins cher dès que les encaissements sont réguliers (voir <a href="#seuils">les seuils</a>). '
          'Là où nous allons plus loin que ces classements : les frais de virement de myPOS, le poids des cartes professionnelles chez Qonto et le coût de sortie d\'un contrat Flatpay, calculés ci-dessus.')

FAQ = [
 ("Flatpay est-il sans engagement ?", "Non. Le contrat Flatpay engage pour 36 mois. Un mois où vous encaissez moins de 1 300 € TTC est facturé 50 € HT par terminal, et une sortie anticipée peut coûter 50 € HT par mois restant et par terminal, soit 1 200 € HT s'il reste 24 mois."),
 ("Combien coûte un virement myPOS vers sa banque ?", "Avec la formule One, chaque virement SEPA du compte myPOS vers votre banque coûte 1 €. La formule Plus en inclut 15 par mois, puis 0,50 € ; la formule Pro en inclut 30, puis 0,25 €. Un virement par semaine revient à environ 4 € par mois avec One, un virement par jour ouvré à environ 22 €."),
 ("Le terminal Qonto est-il toujours à 0,7 % ?", "Non. Le taux de 0,7 % vaut pour les cartes de particuliers européennes. Les cartes professionnelles et les cartes hors Union européenne sont facturées 2,6 %. Avec 25 % de ces cartes, le taux moyen est de 1,18 % ; à partir d'environ 55 %, il dépasse les 1,75 % de SumUp. Qonto annonce aussi 0,5 % à partir de 20 000 € encaissés par mois."),
 ("Zettle existe-t-il encore ?", "Oui, sous un autre nom : PayPal a renommé Zettle en PayPal POS. Le lecteur s'appelle PayPal Reader (29 € HT le premier, 79 € HT les suivants) et le terminal PayPal Terminal (199 € HT). La commission reste de 1,75 % par paiement par carte, et l'argent arrive sur le solde PayPal en quelques minutes."),
]


def section():
    q = tbl(["Part de cartes professionnelles ou hors UE"] + ["%d %%" % p for p in QONTO_PARTS], [["<strong>Taux moyen chez Qonto</strong>"] + ["%s %%" % fr(0.7 * (1 - p / 100) + 2.6 * p / 100) for p in QONTO_PARTS]])
    h = ('<!--tpe-analyse-->\n      <h2 id="analyse">🔍 Ce que la grille ne dit pas : notre analyse acteur par acteur</h2>\n'
         '      <p>Le taux affiché ne fait pas tout le coût. Cinq clauses le changent : l\'engagement, ce que vous payez un mois sans vente, l\'endroit où arrive l\'argent, le prix pour le rapatrier sur votre banque et le taux appliqué aux cartes professionnelles ou étrangères. Relevé du ' + DATE + '.</p>\n'
         '      <h3>Les clauses qui changent le coût réel</h3>\n      '
         + tbl(["Terminal", "Engagement", "Un mois sans vente", "Où et quand arrive l'argent", "Le virer vers votre banque", "Cartes professionnelles et hors UE"], CLAUSES)
         + '      <h3>Trois calculs que les grilles ne montrent pas</h3>\n'
         '      <p><strong>1. myPOS : l\'argent arrive tout de suite, mais sur le compte myPOS.</strong> Avec la formule One, chaque virement vers votre banque coûte 1 €. Un virement par semaine ajoute environ 4 € par mois, un virement par jour ouvré environ 22 €. '
         'Pour 2 000 € encaissés par mois, la commission est de ' + fr(2000 * 0.0169) + ' € : avec un virement par jour ouvré, le coût réel passe à environ ' + fr(2000 * 0.0169 + 22, 0) + ' €, soit ' + fr((2000 * 0.0169 + 22) / 20, 1) + ' % au lieu de 1,69 %. '
         'La parade : payer vos fournisseurs avec la carte myPOS, ou regrouper les virements.</p>\n'
         '      <p><strong>2. Qonto : 0,7 % pour les cartes de particuliers européennes, 2,6 % pour les cartes professionnelles et hors Union européenne.</strong> Le taux moyen dépend donc de votre clientèle :</p>\n      ' + q
         + '      <p>Qonto calcule ses propres simulations avec 5 % de cartes hors UE. Si vos clients paient surtout avec une carte d\'entreprise (grossiste, traiteur d\'entreprise, hôtel d\'affaires), le taux moyen dépasse les 1,75 % de SumUp à partir d\'environ 55 % de ces cartes. À l\'inverse, Qonto annonce 0,5 % à partir de 20 000 € encaissés par mois.</p>\n'
         '      <p><strong>3. Flatpay : 1,29 % au maximum, mais un contrat de 36 mois.</strong> Un mois sous 1 300 € TTC est facturé 50 € HT par terminal : pour 1 000 € encaissés, vous payez 12,90 € de commission et 50 € HT de redevance, soit plus de 6 % du montant. '
         'Une activité fermée quatre mois par an paie 200 € HT de redevance par terminal. Sortir avant le terme peut coûter 50 € HT par mois restant et par terminal : 1 200 € HT s\'il reste 24 mois, 1 800 € HT au plus. Le terminal se restitue dans les dix jours ouvrés, sinon 495 € HT.</p>\n'
         '      <h3>SumUp : simple et sans frais fixes, à condition d\'avoir un compte vérifié</h3>\n'
         '      <ul><li><strong>À savoir</strong> : le taux de 1,75 % est le même pour toutes les cartes, y compris professionnelles et étrangères. Les formules Plus et Max engagent 12 ou 24 mois. Le SumUp Solo a une carte SIM intégrée, le Solo Lite passe par le Bluetooth du téléphone.</li>'
         '<li><strong>Ce qui revient dans les avis de commerçants</strong> : le reproche le plus fréquent sur Trustpilot est le compte suspendu et les fonds retenus pendant une vérification, parfois plusieurs semaines, avec un service client difficile à joindre à ce moment-là.</li>'
         '<li><strong>Notre lecture</strong> : terminez la vérification d\'identité et d\'activité avant votre première grosse journée d\'encaissement, et virez régulièrement le solde vers votre banque.</li>'
         '<li><strong>Pour qui</strong> : petits volumes, activité irrégulière ou saisonnière. <strong>Moins adapté</strong> au-delà d\'environ 2 200 € encaissés par mois sans passer à la formule Plus.</li></ul>\n'
         '      <h3>Qonto : le taux le plus bas, pour une clientèle de particuliers</h3>\n'
         '      <ul><li><strong>À savoir</strong> : le compte Qonto est obligatoire (dès 9 € HT par mois). Les cinq premières transactions sont gratuites. Le terminal accepte Visa, Mastercard et les titres-restaurant Swile et Conecs. Le Pocket (99 € HT) envoie le reçu par SMS, seul le Pro (199 € HT) l\'imprime. Les fonds arrivent le jour ouvré suivant.</li>'
         '<li><strong>Ce qui revient dans les avis</strong> : le terminal date de mai 2025, peu d\'avis portent encore sur lui ; les avis publiés sur Qonto concernent surtout le compte.</li>'
         '<li><strong>Pour qui</strong> : commerce régulier dont les clients paient avec une carte personnelle. <strong>Moins adapté</strong> si vous ne voulez pas changer de banque ou si vos clients paient avec des cartes d\'entreprise.</li></ul>\n'
         '      <h3>PayPal POS (ex-Zettle) : le même produit sous un nouveau nom</h3>\n'
         '      <ul><li><strong>À savoir</strong> : PayPal a renommé Zettle en PayPal POS. Le premier lecteur coûte 29 € HT, les suivants 79 € HT, le terminal 199 € HT. La commission est de 1,75 % par carte, mais de 2,9 % + 0,35 € si vous saisissez le numéro de carte à la main. L\'argent arrive sur le solde PayPal en quelques minutes, puis part vers votre banque selon le calendrier que vous choisissez.</li>'
         '<li><strong>Ce qui revient dans les avis</strong> : la dépendance au compte PayPal. PayPal peut rendre des fonds indisponibles le temps de traiter des litiges ou une vérification, et l\'explique lui-même dans son aide.</li>'
         '<li><strong>Pour qui</strong> : vendeurs qui encaissent déjà avec PayPal en ligne, marchés et petites boutiques. <strong>Moins adapté</strong> à la restauration (pas de plan de salle) et aux gros volumes, le taux restant à 1,75 %.</li></ul>\n'
         '      <h3>myPOS : versement instantané, frais annexes à surveiller</h3>\n'
         '      <ul><li><strong>À savoir</strong> : les fonds arrivent en quelques secondes, mais sur le compte myPOS. S\'y ajoutent 1 € par virement vers votre banque (formule One), 20 € après dix mois sans transaction et 30 € au total par contestation de paiement (15 € d\'ouverture, 15 € de gestion). Les cartes hors particuliers européens sont à 2,69 % ou 2,49 %.</li>'
         '<li><strong>Ce qui revient dans les avis</strong> : des fonds retenus ou des comptes clos quand myPOS juge une activité contraire à ses conditions, et des frais annexes découverts après coup.</li>'
         '<li><strong>Pour qui</strong> : ceux qui ont besoin de l\'argent tout de suite et peuvent le dépenser avec la carte myPOS. <strong>Moins adapté</strong> aux activités saisonnières (frais d\'inactivité) et à ceux qui rapatrient tout chaque jour.</li></ul>\n'
         '      <h3>Flatpay : le meilleur taux fixe, le contrat le plus rigide</h3>\n'
         '      <ul><li><strong>À savoir</strong> : terminal fourni et installé, taux unique de 1,29 % au maximum jusqu\'à 200 000 € de chiffre d\'affaires annuel, versement chaque jour ouvré. En contrepartie : 36 mois d\'engagement, 1 300 € TTC d\'encaissements minimum par mois et un préavis d\'un mois.</li>'
         '<li><strong>Ce qui revient dans les avis</strong> : sur Trustpilot, les avis négatifs portent sur l\'écart entre le discours du commercial et le contrat signé, l\'engagement de 36 mois découvert après coup et les frais de résiliation. Flatpay répond à ces avis et accorde parfois une résiliation sans frais.</li>'
         '<li><strong>Notre lecture</strong> : demandez le contrat écrit avant le rendez-vous et vérifiez trois lignes : la durée, le seuil mensuel et le montant dû en cas de sortie.</li>'
         '<li><strong>Pour qui</strong> : commerce ouvert toute l\'année, au-dessus de 1 300 € par mois, qui veut un seul taux. <strong>Moins adapté</strong> à une activité qui démarre, saisonnière ou susceptible de s\'arrêter dans les trois ans.</li></ul>\n'
         '      <h3>Ce que classent les autres comparateurs</h3>\n      <p>' + AUTRES + '</p>\n'
         '      <p style="color:var(--gray-600);font-size:.9rem;">Sources de cette analyse, consultées le ' + DATE + ' : ' + a("https://www.mypos.com/fr-fr/pricing-and-fees", "tarifs myPOS") + ' · ' + a("https://qonto.com/fr/get-paid/retail", "encaissement Qonto") + ' · '
         + a("https://www.paypal.com/fr/business/pos-system/pricing", "tarifs PayPal POS") + ' · ' + a("https://www.flatpay.com/fr/legal/termes-et-conditions", "conditions générales Flatpay") + ' (en vigueur depuis le 1er mars 2026) · avis publiés sur '
         + a("https://fr.trustpilot.com/review/sumup.com", "Trustpilot (SumUp)") + ' et ' + a("https://fr.trustpilot.com/review/flatpay.com", "Trustpilot (Flatpay)") + '.</p>\n      <!--/tpe-analyse-->\n')
    return h


if __name__ == "__main__":
    t = open(PAGE, encoding="utf-8").read()
    t = re.sub(r"<!--tpe-analyse-->.*?<!--/tpe-analyse-->\n", "", t, flags=re.S)
    rep = '      <h2 id="sources">'
    assert t.count(rep) == 1
    t = t.replace(rep, section() + rep, 1)
    if 'href="#analyse"' not in t:
        s = '<a href="#metiers">par métier</a> · '
        assert s in t; t = t.replace(s, s + '<a href="#analyse">ce que la grille ne dit pas</a> · ', 1)

    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if not isinstance(d, dict) or d.get("@type") != "FAQPage": return x.group(0)
        r = dict(FAQ); vus = set()
        for q in d["mainEntity"]:
            if q["name"] in r: q["acceptedAnswer"]["text"] = r[q["name"]]; vus.add(q["name"])
        d["mainEntity"] += [{"@type": "Question", "name": k, "acceptedAnswer": {"@type": "Answer", "text": v}} for k, v in FAQ if k not in vus]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t, n = re.subn(r'<script type="application/ld\+json">(.*?)</script>', ld, t, count=0, flags=re.S)
    # questions visibles : ajoutées en tête du premier bloc de questions fréquentes
    t = re.sub(r'<div class="faq-item" data-analyse="1">.*?</div></div>', "", t, flags=re.S)
    tete = '<div class="faq"><h2>❓ Questions fréquentes</h2>'
    assert tete in t
    t = t.replace(tete, tete + "".join('<div class="faq-item" data-analyse="1"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % (k, v) for k, v in FAQ), 1)
    # réponse existante sur l'engagement : complétée avec les 36 mois de Flatpay
    t = t.replace("Flatpay prévoit un chiffre d'affaires minimum de 1 300 € par mois, faute de quoi une redevance de 50 € s'applique.",
                  "Flatpay engage pour 36 mois, avec un minimum de 1 300 € encaissés par mois, faute de quoi une redevance de 50 € HT s'applique.")
    open(PAGE, "w", encoding="utf-8").write(t)
    print("comparatif TPE : section d'analyse posée (%d questions ajoutées aux données FAQ)" % len(FAQ))
