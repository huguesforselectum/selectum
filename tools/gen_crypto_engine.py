#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Moteur de contenu NICHE CRYPTO (liens d'affiliation). Banque de sujets long-tail.
Chaque passage publie jusqu'a WEEKLY_CAP (def 6) articles encore absents, maille vers
le comparatif crypto + pages affiliees (Coinbase/Kraken/Bitpanda/Coinhouse).
Conformite Coinbase : jamais 'plateforme Coinbase' ni 'exchange Coinbase' ('application crypto').
Usage : python3 tools/gen_crypto_engine.py [cap]
"""
import os, sys, html, json, datetime

CAP = int(sys.argv[1]) if len(sys.argv)>1 else int(os.environ.get("WEEKLY_CAP","6"))
D = datetime.date.today()
MOIS=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
DISP=f"{D.day} {MOIS[D.month-1]} {D.year}"
ISO=D.isoformat()

def P(*x): return "".join(f"<p>{p}</p>" for p in x)
def H2(i,t): return f'<h2 id="{i}">{t}</h2>'
def UL(x): return "<ul>"+"".join(f"<li>{i}</li>" for i in x)+"</ul>"
def OL(x): return "<ol>"+"".join(f"<li>{i}</li>" for i in x)+"</ol>"
def BOX(t): return f'<div class="highlight-box"><p>{t}</p></div>'
def RISK(): return '<div class="affiliate-notice" style="margin-top:14px;">⚠️ <strong>Risque :</strong> investir dans les cryptoactifs comporte un risque élevé de perte en capital. Les performances passées ne préjugent pas des performances futures. Cet article est informatif et ne constitue pas un conseil en investissement.</div>'

# pages affiliees disponibles (code-promo)
AFFLABEL={"coinbase":"Coinbase","kraken":"Kraken","bitpanda":"Bitpanda","coinhouse":"Coinhouse"}
def cta(affs):
    chips="".join(f'<a href="/code-promo/{a}.html" class="rel-chip">Offre {AFFLABEL[a]} →</a>' for a in affs)
    return (f'<div class="rel-links" style="background:#f5f8ff;border:1px solid #e2ecff;border-radius:14px;padding:18px 20px;margin:22px 0;">'
            f'<h2 style="margin-top:0;">👉 Passer à l\'action</h2>'
            f'<p>Comparez les applications dans notre <a href="/comparatifs/crypto.html">comparatif des applications crypto</a>, puis profitez des meilleures offres du moment :</p>'
            f'<div class="rel-list">{chips}</div></div>')

T=[]
def add(**k): T.append(k)

add(slug="comment-choisir-sa-plateforme-crypto",aff=["coinbase","kraken"],
 title="Comment choisir sa plateforme crypto en 2026 ?",
 desc="Comment choisir une plateforme crypto en 2026 : régulation, frais, sécurité, facilité, cryptos disponibles. Les critères clairs pour bien débuter sans se tromper.",
 h1="Comment choisir sa plateforme crypto ?",
 lead="Le choix de l'application où acheter ses cryptos conditionne vos frais, votre sécurité et votre tranquillité. Voici les critères qui comptent vraiment.",
 body=H2("criteres","Les critères qui comptent")
  +UL(["<strong>Régulation</strong> : privilégiez un acteur enregistré (PSAN en France) et transparent.",
       "<strong>Frais</strong> : frais d'achat/vente, spreads et frais de retrait.",
       "<strong>Sécurité</strong> : 2FA, conservation des fonds, historique de l'acteur.",
       "<strong>Facilité</strong> : interface claire pour débuter, support en français.",
       "<strong>Offre</strong> : cryptos disponibles, options (staking, carte)."])
  +H2("debutant","Pour un débutant")
  +P("Si vous débutez, une <strong>application simple et régulée</strong> prime sur le nombre de cryptos. Coinbase, par exemple, est une application crypto réputée pour sa prise en main ; Bitpanda cible aussi les débutants ; Kraken est apprécié pour son sérieux et ses frais via l'interface avancée.")
  +cta(["coinbase","kraken"])
  +H2("eviter","Les erreurs à éviter")
  +UL(["Choisir sur la seule promesse d'un bonus.","Ignorer les frais de retrait.","Négliger la sécurité du compte."])
  +RISK(),
 faq=[("Quelle plateforme crypto pour débuter ?","Une application régulée et simple à prendre en main prime. Comparez frais, sécurité et facilité dans notre comparatif crypto."),
      ("Comment comparer les frais crypto ?","Regardez les frais d'achat/vente, les spreads et les frais de retrait ; l'interface avancée réduit souvent les coûts."),
      ("Faut-il choisir selon le bonus de bienvenue ?","Non : le bonus est secondaire face à la régulation, aux frais réels et à la sécurité.")]),

add(slug="frais-crypto-comment-les-reduire",aff=["kraken","coinbase"],
 title="Frais crypto : comment les réduire en 2026 ?",
 desc="Réduire ses frais crypto en 2026 : ordre limite vs achat instantané, virement SEPA, frais de retrait, choix de l'application. Le guide concret pour payer moins.",
 h1="Frais crypto : comment les réduire ?",
 lead="Les frais grignotent la performance, surtout sur les petits montants. Quelques réflexes simples permettent de payer nettement moins.",
 body=H2("types","Les différents frais")
  +UL(["<strong>Frais d'achat/vente</strong> (souvent plus élevés en mode « instantané »).",
       "<strong>Spread</strong> (écart entre prix d'achat et de vente).",
       "<strong>Frais de dépôt/retrait</strong> (SEPA vs carte)."])
  +H2("reduire","Comment payer moins")
  +UL(["Utiliser l'<strong>interface avancée</strong> et les <strong>ordres limites</strong> plutôt que l'achat instantané.",
       "Déposer en <strong>virement SEPA</strong> (souvent gratuit) plutôt que par carte.",
       "Regrouper ses achats pour limiter les frais fixes.",
       "Comparer les applications selon leur grille réelle."])
  +cta(["kraken","coinbase"])
  +P("Voir aussi nos guides <a href=\"/guides/kraken-frais.html\">frais Kraken</a> et <a href=\"/guides/coinbase-frais.html\">frais Coinbase</a>, et le <a href=\"/comparatifs/crypto-frais-bas.html\">comparatif des applis à frais bas</a>.")
  +RISK(),
 faq=[("Comment réduire ses frais crypto ?","Préférer l'ordre limite à l'achat instantané, déposer en SEPA plutôt qu'en carte, et comparer les grilles de frais."),
      ("L'achat instantané coûte-t-il plus cher ?","Souvent oui : l'interface avancée avec ordre limite est généralement moins chère."),
      ("Le dépôt SEPA est-il gratuit ?","Il l'est chez beaucoup d'acteurs, contrairement au dépôt par carte, plus coûteux.")]),

add(slug="kyc-crypto-comment-ca-marche",aff=["coinbase","bitpanda"],
 title="La vérification d'identité (KYC) sur une application crypto en 2026",
 desc="Le KYC crypto en 2026 : pourquoi vérifier son identité, quels documents, combien de temps, est-ce sûr. Le guide clair sur la vérification d'identité des applis crypto.",
 h1="Le KYC crypto : comment ça marche ?",
 lead="Avant d'acheter des cryptos sur une application régulée, vous devez vérifier votre identité. Voici pourquoi et comment ça se passe.",
 body=H2("pourquoi","Pourquoi le KYC ?")
  +P("Le <strong>KYC</strong> (« Know Your Customer ») est une obligation légale de lutte contre la fraude et le blanchiment. Les applications régulées le demandent : c'est plutôt un gage de sérieux.")
  +H2("documents","Quels documents ?")
  +UL(["Une <strong>pièce d'identité</strong> (carte, passeport).","Parfois un <strong>selfie</strong> de vérification.","Parfois un justificatif de domicile."])
  +H2("duree","Combien de temps ?")
  +P("La vérification est souvent validée en <strong>quelques minutes</strong>, parfois quelques heures en cas d'affluence. Une fois faite, vous pouvez déposer et acheter.")
  +cta(["coinbase","bitpanda"])
  +RISK(),
 faq=[("Pourquoi vérifier son identité sur une appli crypto ?","C'est une obligation légale (lutte anti-fraude). Les applications régulées l'exigent, ce qui est un gage de sérieux."),
      ("Quels documents pour le KYC crypto ?","Une pièce d'identité, souvent un selfie, parfois un justificatif de domicile."),
      ("Le KYC est-il long ?","Souvent validé en quelques minutes ; cela peut prendre quelques heures en période d'affluence.")]),

add(slug="deposer-des-euros-sur-une-appli-crypto",aff=["coinbase","kraken"],
 title="Comment déposer des euros sur une application crypto en 2026 ?",
 desc="Déposer des euros sur une appli crypto en 2026 : virement SEPA, carte bancaire, délais, frais. Le guide clair pour approvisionner son compte au moindre coût.",
 h1="Comment déposer des euros sur une application crypto ?",
 lead="Avant d'acheter des cryptos, il faut approvisionner son compte en euros. Voici les méthodes, leurs délais et leurs coûts.",
 body=H2("methodes","Les méthodes de dépôt")
  +UL(["<strong>Virement SEPA</strong> : souvent gratuit, délai de quelques heures à 1-2 jours.",
       "<strong>Carte bancaire</strong> : instantané mais généralement plus cher.",
       "Parfois d'autres moyens selon l'application."])
  +H2("conseil","Le bon réflexe")
  +P("Pour limiter les frais, privilégiez le <strong>virement SEPA</strong> quand vous n'êtes pas pressé. Gardez la carte pour un petit achat immédiat si besoin.")
  +cta(["coinbase","kraken"])
  +P("Voir aussi <a href=\"/guides/comment-acheter-cryptomonnaies.html\">comment acheter des cryptos</a>.")
  +RISK(),
 faq=[("Comment mettre de l'argent sur un compte crypto ?","Par virement SEPA (souvent gratuit) ou par carte bancaire (instantané mais plus cher)."),
      ("Le virement SEPA crypto est-il gratuit ?","Chez beaucoup d'acteurs oui ; la carte bancaire est généralement payante."),
      ("Combien de temps pour un dépôt SEPA ?","De quelques heures à un ou deux jours ouvrés selon l'application.")]),

add(slug="staking-ethereum-comment-ca-marche",aff=["kraken","coinbase"],
 title="Le staking d'Ethereum : comment ça marche en 2026 ?",
 desc="Le staking d'Ethereum en 2026 : principe, rendement, risques, période de déblocage, fiscalité. Le guide clair pour comprendre le staking ETH avant de se lancer.",
 h1="Le staking d'Ethereum : comment ça marche ?",
 lead="Ethereum fonctionne en preuve d'enjeu, ce qui permet de staker ses ETH pour percevoir une récompense. Voici le principe et ses limites.",
 body=H2("principe","Le principe")
  +P("Le <strong>staking</strong> consiste à immobiliser des ETH pour participer à la sécurisation du réseau et recevoir une <strong>récompense</strong>. Certaines applications proposent un staking simplifié en quelques clics.")
  +H2("risques","Les risques et limites")
  +UL(["Rendement <strong>non garanti</strong> et variable.","Possible <strong>période de déblocage</strong>.","La valeur de l'ETH peut baisser.","Récompenses <strong>imposables</strong>."])
  +cta(["kraken","coinbase"])
  +P("Voir aussi <a href=\"/guides/staking-crypto-comment-ca-marche.html\">le staking crypto en général</a> et <a href=\"/guides/coinbase-staking.html\">le staking sur Coinbase</a>.")
  +RISK(),
 faq=[("Peut-on staker de l'Ethereum ?","Oui, Ethereum est en preuve d'enjeu : certaines applications proposent un staking simplifié des ETH."),
      ("Quel rendement pour le staking ETH ?","Il est variable et non garanti ; les taux affichés sont des estimations, jamais des promesses."),
      ("Le staking ETH est-il imposable ?","Les récompenses de staking sont imposables en France ; conservez votre historique.")]),

add(slug="dca-crypto-investir-regulierement",aff=["bitpanda","coinbase"],
 title="Le DCA en crypto : investir régulièrement en 2026",
 desc="Le DCA (investissement programmé) en crypto en 2026 : principe, avantages face à la volatilité, limites. Le guide pour investir régulièrement sans stresser du timing.",
 h1="Le DCA en crypto : investir régulièrement",
 lead="Le DCA consiste à investir une somme fixe à intervalle régulier, quel que soit le cours. Une approche prisée pour lisser la forte volatilité des cryptos.",
 body=H2("principe","Le principe du DCA")
  +P("Le <strong>DCA</strong> (« Dollar Cost Averaging ») revient à acheter régulièrement (ex. chaque mois) un montant fixe. On achète ainsi plus quand les prix sont bas, moins quand ils sont hauts, ce qui <strong>lisse le prix moyen</strong>.")
  +H2("avantages","Les avantages")
  +UL(["Évite de parier sur le <strong>bon moment</strong> (timing).","Réduit l'impact émotionnel.","Adapté aux <strong>petits budgets</strong> réguliers."])
  +H2("limites","Les limites")
  +P("Le DCA ne supprime pas le risque de perte : si l'actif baisse durablement, le portefeuille baisse aussi. Certaines applications permettent d'automatiser des <strong>achats programmés</strong>.")
  +cta(["bitpanda","coinbase"])
  +RISK(),
 faq=[("C'est quoi le DCA en crypto ?","Investir une somme fixe à intervalle régulier pour lisser le prix d'achat moyen malgré la volatilité."),
      ("Le DCA supprime-t-il le risque ?","Non : il lisse le prix d'entrée mais ne protège pas d'une baisse durable du marché."),
      ("Peut-on automatiser le DCA ?","Oui, certaines applications proposent des achats programmés récurrents.")]),

add(slug="stablecoin-comment-ca-marche",aff=["kraken","coinbase"],
 title="Les stablecoins : comment ça marche en 2026 ?",
 desc="Les stablecoins en 2026 : principe, utilité, types, risques. Le guide clair pour comprendre ces cryptos indexées sur l'euro ou le dollar et leur rôle.",
 h1="Les stablecoins : comment ça marche ?",
 lead="Les stablecoins visent à garder une valeur stable, indexée sur une monnaie comme le dollar ou l'euro. Voici leur rôle et leurs risques.",
 body=H2("principe","Le principe")
  +P("Un <strong>stablecoin</strong> est une cryptomonnaie conçue pour rester stable, généralement adossée à une devise. Il sert souvent de « monnaie de passage » entre deux opérations, sans repasser par l'euro.")
  +H2("utilite","À quoi ça sert ?")
  +UL(["Se mettre temporairement à l'abri de la <strong>volatilité</strong>.","Faciliter les <strong>échanges</strong> entre cryptos.","Servir de réserve entre deux investissements."])
  +H2("risques","Les risques")
  +P("La stabilité <strong>dépend de l'émetteur</strong> et de ses réserves. Tous les stablecoins ne se valent pas : certains ont connu des décrochages. La prudence reste de mise.")
  +cta(["kraken","coinbase"])
  +RISK(),
 faq=[("Qu'est-ce qu'un stablecoin ?","Une cryptomonnaie conçue pour garder une valeur stable, généralement indexée sur une devise comme le dollar ou l'euro."),
      ("À quoi servent les stablecoins ?","À se mettre à l'abri de la volatilité, faciliter les échanges entre cryptos et servir de réserve temporaire."),
      ("Les stablecoins sont-ils sans risque ?","Non : leur stabilité dépend de l'émetteur et de ses réserves ; certains ont déjà décroché.")]),

add(slug="acheter-crypto-en-france-est-ce-legal",aff=["coinbase","bitpanda"],
 title="Acheter des cryptos en France en 2026 : est-ce légal ?",
 desc="Acheter des cryptos en France en 2026 : cadre légal, enregistrement PSAN/AMF, fiscalité, précautions. Le guide clair pour investir en règle et en sécurité.",
 h1="Acheter des cryptos en France : est-ce légal ?",
 lead="Oui, acheter et détenir des cryptomonnaies est parfaitement légal en France. Voici le cadre à connaître pour le faire sereinement.",
 body=H2("legal","Un cadre clair")
  +P("Détenir et acheter des cryptos est <strong>légal</strong>. Les acteurs qui proposent ces services en France doivent être <strong>enregistrés</strong> (statut PSAN auprès de l'AMF) : privilégiez-les.")
  +H2("fiscalite","La fiscalité")
  +P("Les <strong>plus-values</strong> réalisées lors d'une conversion en euros sont imposables. Il faut les <strong>déclarer</strong> et conserver son historique. Voir notre guide <a href=\"/guides/declarer-cryptomonnaies-impots.html\">déclarer ses cryptos aux impôts</a>.")
  +H2("precautions","Les précautions")
  +UL(["Choisir un acteur <strong>enregistré et régulé</strong>.","Sécuriser son compte (2FA).","Se méfier des promesses de rendement garanti."])
  +cta(["coinbase","bitpanda"])
  +RISK(),
 faq=[("Est-il légal d'acheter des cryptos en France ?","Oui, c'est parfaitement légal. Privilégiez les acteurs enregistrés PSAN auprès de l'AMF."),
      ("Faut-il déclarer ses cryptos ?","Oui : les plus-values lors d'une conversion en euros sont imposables et doivent être déclarées."),
      ("Comment acheter en sécurité ?","Via une application régulée, avec un compte sécurisé par double authentification.")]),

add(slug="crypto-arnaques-comment-les-eviter",aff=["coinbase","kraken"],
 title="Arnaques crypto : comment les éviter en 2026 ?",
 desc="Arnaques crypto en 2026 : faux rendements, phishing, fausses applications, pump and dump. Le guide pour reconnaître les pièges et protéger son argent.",
 h1="Arnaques crypto : comment les éviter ?",
 lead="La crypto attire aussi les escrocs. Reconnaître les pièges les plus courants protège votre argent bien mieux que n'importe quel outil.",
 body=H2("pieges","Les arnaques les plus fréquentes")
  +UL(["<strong>Rendement garanti</strong> : promesse irréaliste, signal d'alerte numéro un.",
       "<strong>Phishing</strong> : faux sites/emails imitant une application connue.",
       "<strong>Fausses applications</strong> et faux supports clients.",
       "<strong>Pump and dump</strong> et faux « bons plans » sur les réseaux."])
  +H2("reflexes","Les bons réflexes")
  +UL(["Ne jamais communiquer ses <strong>clés privées</strong> ni ses codes.",
       "Vérifier l'<strong>URL exacte</strong> avant de se connecter.",
       "Passer par une <strong>application régulée</strong> et reconnue.",
       "Se méfier de toute <strong>urgence</strong> ou pression."])
  +cta(["coinbase","kraken"])
  +P("Voir aussi <a href=\"/guides/erreurs-debutant-crypto.html\">les erreurs du débutant</a> et <a href=\"/guides/comment-securiser-son-compte-en-ligne.html\">sécuriser ses comptes</a>.")
  +RISK(),
 faq=[("Comment reconnaître une arnaque crypto ?","Promesse de rendement garanti, pression à l'urgence, demande de clés privées : autant de signaux d'alerte."),
      ("Comment éviter le phishing crypto ?","Vérifier l'URL exacte, ne jamais cliquer sur les liens d'emails suspects, activer la 2FA."),
      ("Faut-il donner ses clés privées au support ?","Jamais : aucun support légitime ne demande vos clés privées ou vos codes.")]),

add(slug="cold-wallet-ledger-comment-ca-marche",aff=["coinbase","kraken"],
 title="Cold wallet (Ledger) : comment ça marche en 2026 ?",
 desc="Le cold wallet (Ledger, Trezor) en 2026 : principe, sécurité hors ligne, phrase de récupération, pour qui. Le guide pour sécuriser ses cryptos sur le long terme.",
 h1="Cold wallet (Ledger) : comment ça marche ?",
 lead="Pour conserver des cryptos en sécurité sur le long terme, le cold wallet est la référence. Voici son fonctionnement et ses règles d'or.",
 body=H2("principe","Le principe")
  +P("Un <strong>cold wallet</strong> (portefeuille matériel comme Ledger ou Trezor) conserve vos <strong>clés privées hors ligne</strong>, à l'abri des piratages en ligne. Vous validez chaque opération sur l'appareil.")
  +H2("seed","La phrase de récupération")
  +P("À la configuration, vous recevez une <strong>phrase de récupération</strong> (12/24 mots). Notez-la sur papier, hors ligne, et ne la partagez jamais : elle contrôle vos fonds.")
  +H2("pour-qui","Pour qui ?")
  +P("Le cold wallet est recommandé dès que vous détenez des <strong>montants importants</strong>. Pour débuter avec de petites sommes, la conservation sur une application régulée peut suffire.")
  +cta(["coinbase","kraken"])
  +P("Voir aussi <a href=\"/guides/hot-wallet-ou-cold-wallet.html\">hot wallet ou cold wallet</a> et <a href=\"/guides/comment-stocker-ses-cryptos.html\">comment stocker ses cryptos</a>.")
  +RISK(),
 faq=[("À quoi sert un cold wallet ?","À conserver ses clés privées hors ligne, à l'abri des piratages, pour sécuriser ses cryptos sur le long terme."),
      ("Faut-il un Ledger pour débuter ?","Pas indispensable avec de petites sommes ; recommandé dès que les montants deviennent importants."),
      ("Que faire de la phrase de récupération ?","La noter hors ligne, la garder secrète et ne jamais la partager : elle contrôle l'accès aux fonds.")]),

add(slug="transferer-ses-cryptos-entre-applis",aff=["kraken","coinbase"],
 title="Transférer ses cryptos entre applications en 2026",
 desc="Transférer ses cryptos entre applications en 2026 : adresse de dépôt, réseau, frais, précautions. Le guide pour envoyer ses cryptos sans erreur.",
 h1="Comment transférer ses cryptos entre applications ?",
 lead="Envoyer des cryptos d'une application à une autre est courant, mais une erreur d'adresse ou de réseau peut coûter cher. Voici la marche à suivre.",
 body=H2("etapes","Les étapes")
  +OL(["Copier l'<strong>adresse de dépôt</strong> de l'application destinataire (pour la bonne crypto).",
       "Vérifier le <strong>réseau</strong> (ex. réseau de la crypto) — il doit être identique des deux côtés.",
       "Lancer un <strong>petit transfert test</strong> d'abord si le montant est important.",
       "Confirmer et attendre la validation sur la blockchain."])
  +H2("precautions","Les précautions")
  +UL(["Une <strong>adresse erronée</strong> = fonds perdus, sans recours.","Un <strong>mauvais réseau</strong> peut faire perdre les fonds.","Prévoir les <strong>frais de réseau</strong>."])
  +cta(["kraken","coinbase"])
  +RISK(),
 faq=[("Comment envoyer des cryptos d'une appli à une autre ?","Copier l'adresse de dépôt de la destination, vérifier le réseau, faire un test, puis confirmer."),
      ("Que risque-t-on en se trompant d'adresse ?","Une perte définitive des fonds : les transactions crypto sont irréversibles."),
      ("Pourquoi vérifier le réseau ?","Envoyer sur le mauvais réseau peut entraîner la perte des fonds ; les réseaux doivent correspondre.")]),

add(slug="ordre-limite-crypto-comment-ca-marche",aff=["kraken","coinbase"],
 title="L'ordre limite en crypto : comment ça marche en 2026 ?",
 desc="L'ordre limite en crypto en 2026 : différence avec l'achat instantané, comment réduire les frais, exemple concret. Le guide pour acheter au bon prix.",
 h1="L'ordre limite en crypto : comment ça marche ?",
 lead="Acheter via l'interface avancée avec un ordre limite coûte souvent moins cher que l'achat instantané. Voici comment ça marche.",
 body=H2("principe","Ordre limite vs achat instantané")
  +P("L'<strong>achat instantané</strong> est simple mais inclut des frais plus élevés. L'<strong>ordre limite</strong>, sur l'interface avancée, vous laisse fixer le <strong>prix</strong> auquel vous souhaitez acheter (ou vendre), avec des frais généralement réduits.")
  +H2("exemple","Un exemple simple")
  +P("Vous voulez acheter si le cours atteint un certain niveau : vous placez un ordre limite à ce prix. L'ordre s'exécute seulement si le marché l'atteint — vous maîtrisez le coût, mais l'exécution n'est pas garantie.")
  +cta(["kraken","coinbase"])
  +P("Voir aussi <a href=\"/guides/frais-crypto-comment-les-reduire.html\">réduire ses frais crypto</a>.")
  +RISK(),
 faq=[("Ordre limite ou achat instantané ?","L'ordre limite (interface avancée) est souvent moins cher ; l'achat instantané est plus simple mais plus coûteux."),
      ("L'ordre limite est-il garanti ?","Non : il ne s'exécute que si le marché atteint votre prix, mais vous maîtrisez le coût."),
      ("Comment réduire ses frais à l'achat ?","Utiliser l'interface avancée et les ordres limites plutôt que l'achat instantané.")]),

add(slug="investir-crypto-petit-budget",aff=["bitpanda","coinbase"],
 title="Investir en crypto avec un petit budget en 2026",
 desc="Investir en crypto avec un petit budget en 2026 : fractions de crypto, DCA, frais, prudence. Le guide pour débuter avec peu sans se ruiner en frais.",
 h1="Investir en crypto avec un petit budget",
 lead="Pas besoin d'un gros capital pour débuter en crypto : on peut acheter des fractions. L'enjeu est surtout de limiter les frais et de rester prudent.",
 body=H2("fractions","On achète des fractions")
  +P("Inutile d'acheter un bitcoin entier : les applications permettent d'acheter des <strong>fractions</strong> pour quelques euros. Vous pouvez donc commencer petit.")
  +H2("frais","Attention aux frais")
  +P("Sur de petits montants, les <strong>frais fixes</strong> pèsent proportionnellement plus. Regroupez vos achats, privilégiez le SEPA et l'ordre limite. Le <strong>DCA</strong> (achats réguliers) est adapté aux petits budgets.")
  +H2("prudence","La règle d'or")
  +P("N'investissez que ce que vous pouvez vous permettre de <strong>perdre</strong>, et formez-vous avant d'acheter.")
  +cta(["bitpanda","coinbase"])
  +P("Voir aussi <a href=\"/guides/dca-crypto-investir-regulierement.html\">le DCA</a> et <a href=\"/guides/comment-acheter-cryptomonnaies.html\">comment acheter des cryptos</a>.")
  +RISK(),
 faq=[("Peut-on investir en crypto avec peu ?","Oui : on achète des fractions de crypto pour quelques euros. L'important est de limiter les frais."),
      ("Comment limiter les frais avec un petit budget ?","Regrouper les achats, déposer en SEPA, utiliser l'ordre limite et envisager le DCA."),
      ("Combien investir pour débuter ?","Seulement ce que vous pouvez vous permettre de perdre, compte tenu de la volatilité.")]),

add(slug="bitcoin-comment-ca-marche",aff=["coinbase","kraken"],
 title="Le Bitcoin : comment ça marche en 2026 ?",
 desc="Le Bitcoin en 2026 : principe, blockchain, rareté programmée, usages, volatilité. Le guide clair pour comprendre le Bitcoin avant d'investir.",
 h1="Le Bitcoin : comment ça marche ?",
 lead="Première et plus connue des cryptomonnaies, le Bitcoin repose sur une technologie qui mérite d'être comprise avant d'investir. Voici l'essentiel.",
 body=H2("principe","Le principe")
  +P("Le <strong>Bitcoin</strong> est une monnaie numérique décentralisée : aucune banque centrale ne la contrôle. Les transactions sont inscrites sur une <strong>blockchain</strong>, un registre public et infalsifiable.")
  +H2("rarete","Une rareté programmée")
  +P("L'offre de Bitcoin est <strong>limitée à 21 millions</strong> d'unités, et son émission diminue dans le temps (le « halving »). Cette rareté est un pilier de son récit.")
  +H2("volatilite","Volatilité et usages")
  +P("Le Bitcoin est très <strong>volatil</strong> : son cours peut varier fortement. Il est surtout utilisé comme actif d'investissement et réserve de valeur par ses partisans.")
  +cta(["coinbase","kraken"])
  +P("Voir aussi <a href=\"/guides/bitcoin-halving-comment-ca-marche.html\">le halving</a> et <a href=\"/guides/comment-acheter-cryptomonnaies.html\">comment acheter des cryptos</a>.")
  +RISK(),
 faq=[("C'est quoi le Bitcoin ?","Une monnaie numérique décentralisée dont les transactions sont inscrites sur une blockchain publique."),
      ("Pourquoi le Bitcoin est-il rare ?","Son offre est limitée à 21 millions d'unités et son émission diminue dans le temps via le halving."),
      ("Le Bitcoin est-il risqué ?","Oui, il est très volatil : investir comporte un risque de perte en capital.")]),

add(slug="ethereum-comment-ca-marche",aff=["kraken","coinbase"],
 title="Ethereum : comment ça marche en 2026 ?",
 desc="Ethereum en 2026 : principe, contrats intelligents, preuve d'enjeu, usages (DeFi, NFT). Le guide clair pour comprendre l'ETH avant d'investir.",
 h1="Ethereum : comment ça marche ?",
 lead="Deuxième cryptomonnaie par la taille, Ethereum est bien plus qu'une monnaie : c'est une plateforme de contrats intelligents. Voici l'essentiel.",
 body=H2("principe","Le principe")
  +P("<strong>Ethereum</strong> est un réseau qui permet d'exécuter des <strong>contrats intelligents</strong> : des programmes qui s'exécutent automatiquement. Sa cryptomonnaie, l'<strong>ETH</strong>, sert à payer ces opérations.")
  +H2("usages","Ses usages")
  +UL(["La <strong>finance décentralisée</strong> (DeFi).","Les <strong>NFT</strong> et applications Web3.","Le <strong>staking</strong> (preuve d'enjeu)."])
  +H2("retenir","À retenir")
  +P("Ethereum fonctionne en <strong>preuve d'enjeu</strong>, ce qui permet le staking des ETH. Comme toute crypto, l'ETH reste volatil.")
  +cta(["kraken","coinbase"])
  +P("Voir aussi <a href=\"/guides/bitcoin-vs-ethereum.html\">Bitcoin vs Ethereum</a> et <a href=\"/guides/staking-ethereum-comment-ca-marche.html\">le staking ETH</a>.")
  +RISK(),
 faq=[("C'est quoi Ethereum ?","Un réseau de contrats intelligents dont la cryptomonnaie, l'ETH, sert à payer les opérations."),
      ("À quoi sert Ethereum ?","À la finance décentralisée, aux NFT, aux applications Web3 et au staking."),
      ("Peut-on staker l'ETH ?","Oui, Ethereum fonctionne en preuve d'enjeu, ce qui permet le staking.")]),

add(slug="altcoins-comment-les-evaluer",aff=["kraken","bitpanda"],
 title="Les altcoins : comment les évaluer en 2026 ?",
 desc="Les altcoins en 2026 : définition, critères d'évaluation, risques accrus. Le guide prudent pour comprendre les cryptos autres que le Bitcoin.",
 h1="Les altcoins : comment les évaluer ?",
 lead="On appelle « altcoins » toutes les cryptos autres que le Bitcoin. Elles offrent des opportunités, mais souvent plus de risque. Voici comment les aborder.",
 body=H2("definition","Qu'est-ce qu'un altcoin ?")
  +P("Un <strong>altcoin</strong> est une cryptomonnaie alternative au Bitcoin (Ethereum, Solana, etc.). Il en existe des milliers, de qualité très variable.")
  +H2("criteres","Comment les évaluer ?")
  +UL(["<strong>Utilité réelle</strong> et projet derrière le jeton.","<strong>Équipe</strong> et transparence.","<strong>Liquidité</strong> et ancienneté.","Méfiance envers les projets promettant des gains rapides."])
  +H2("risque","Un risque accru")
  +P("Les altcoins sont souvent <strong>plus volatils</strong> et moins liquides que le Bitcoin. Beaucoup disparaissent. La diversification et la prudence sont essentielles.")
  +cta(["kraken","bitpanda"])
  +RISK(),
 faq=[("C'est quoi un altcoin ?","Toute cryptomonnaie autre que le Bitcoin, comme Ethereum ou Solana. Il en existe des milliers."),
      ("Comment évaluer un altcoin ?","Regarder l'utilité réelle du projet, l'équipe, la liquidité et l'ancienneté, en se méfiant des promesses de gains rapides."),
      ("Les altcoins sont-ils plus risqués ?","Souvent oui : plus volatils et moins liquides que le Bitcoin, avec un taux d'échec élevé.")]),

add(slug="carte-crypto-comment-ca-marche",aff=["coinbase","bitpanda"],
 title="La carte crypto : comment ça marche en 2026 ?",
 desc="La carte crypto en 2026 : principe, conversion au paiement, frais, fiscalité, précautions. Le guide clair pour comprendre les cartes adossées aux cryptos.",
 h1="La carte crypto : comment ça marche ?",
 lead="Les cartes crypto permettent de payer en magasin à partir de ses cryptos. Pratique, mais il y a des subtilités à connaître.",
 body=H2("principe","Le principe")
  +P("Une <strong>carte crypto</strong> fonctionne comme une carte classique, mais elle <strong>convertit</strong> vos cryptos (ou un solde crypto) en monnaie locale au moment du paiement.")
  +H2("attention","Les points d'attention")
  +UL(["<strong>Frais</strong> de conversion possibles.","Chaque dépense peut constituer une <strong>cession imposable</strong>.","Plafonds et conditions selon l'émetteur."])
  +H2("fiscalite","La fiscalité")
  +P("Payer avec ses cryptos revient souvent à les <strong>céder</strong>, ce qui peut générer une plus-value imposable. Conservez l'historique.")
  +cta(["coinbase","bitpanda"])
  +P("Voir aussi notre guide <a href=\"/guides/meilleure-carte-crypto.html\">meilleure carte crypto</a>.")
  +RISK(),
 faq=[("Comment marche une carte crypto ?","Elle convertit vos cryptos en monnaie locale au moment du paiement, comme une carte classique."),
      ("Payer en crypto est-il imposable ?","Souvent oui : chaque dépense peut constituer une cession générant une plus-value imposable."),
      ("Y a-t-il des frais sur les cartes crypto ?","Des frais de conversion peuvent s'appliquer ; vérifiez les conditions de l'émetteur.")]),

def page(d):
    url=f"https://selectum.fr/guides/{d['slug']}.html"
    title=f"{d['title']} | Selectum"
    art=json.dumps({"@context":"https://schema.org","@type":"Article","headline":d['title'],"description":d['desc'],"author":{"@type":"Organization","name":"Selectum"},"publisher":{"@type":"Organization","name":"Selectum","logo":{"@type":"ImageObject","url":"https://selectum.fr/assets/selectum-logo.png"}},"datePublished":ISO,"dateModified":ISO,"mainEntityOfPage":url},ensure_ascii=False)
    fld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in d['faq']]},ensure_ascii=False)
    bc=json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Accueil","item":"https://selectum.fr/"},{"@type":"ListItem","position":2,"name":"Guides","item":"https://selectum.fr/guides/"},{"@type":"ListItem","position":3,"name":d['title'],"item":url}]},ensure_ascii=False)
    org='{"@context":"https://schema.org","@type":"Organization","name":"Selectum","url":"https://selectum.fr/","logo":"https://selectum.fr/assets/selectum-logo.png"}'
    faqh="".join(f'<div class="faq-item"><div class="faq-question">{html.escape(q)} <span>+</span></div><div class="faq-answer">{html.escape(a)}</div></div>' for q,a in d['faq'])
    return f'''<!DOCTYPE html>
<html lang="fr"><head>
<meta charset="UTF-8"><meta name="theme-color" content="#1B5FD9"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(d['desc'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png"><link rel="icon" type="image/svg+xml" href="/assets/selectum-appicon.svg">
<link rel="stylesheet" href="/css/style.css">
<link rel="canonical" href="{url}"><meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="Selectum">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(d['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://selectum.fr/assets/selectum-logo.png">
<script type="application/ld+json">{art}</script>
<script type="application/ld+json">{fld}</script>
<script type="application/ld+json">{bc}</script>
<script type="application/ld+json">{org}</script>
</head><body>
<header class="header"><div class="container"><div class="header-inner">
<a href="/index.html" class="logo"><img src="/assets/selectum-logo.svg" alt="Selectum — Comparatifs indépendants" class="logo-img"></a>
<nav class="nav"></nav><div class="header-cta"><a href="/comparatifs/crypto.html" class="btn-primary">Comparatif crypto →</a></div>
</div></div></header>
<div class="article-header"><div class="container-article">
  <div class="article-breadcrumb"><a href="/index.html">Accueil</a><span>/</span><a href="/guides/">Guides</a><span>/</span>Crypto</div>
  <h1>{html.escape(d['h1'])}</h1>
  <p class="updated">🗓️ Mis à jour le {DISP} — par l'équipe Selectum</p>
</div></div>
<div class="container-article"><div class="article-body" style="max-width:880px;margin:0 auto;">
  <div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum peut percevoir une commission via les liens partenaires, sans surcoût pour vous. Voir notre <a href="/methodologie.html">méthodologie</a>.</div>
  <p class="intro" style="font-size:1.12rem;color:var(--gray-700);">{html.escape(d['lead'])}</p>
  {d['body']}
  <div class="faq"><h2>❓ Questions fréquentes</h2>{faqh}</div>
  <div class="rel-links"><h2>💡 À lire aussi en crypto</h2><div class="rel-list">
    <a href="/comparatifs/crypto.html" class="rel-chip">Comparatif des applications crypto →</a>
    <a href="/guides/comment-acheter-cryptomonnaies.html" class="rel-chip">Comment acheter des cryptos →</a>
    <a href="/guides/comment-stocker-ses-cryptos.html" class="rel-chip">Comment stocker ses cryptos →</a>
    <a href="/guides/erreurs-debutant-crypto.html" class="rel-chip">Les erreurs du débutant →</a>
  </div></div>
</div></div>
<footer class="footer"><div class="container"><div class="footer-bottom" style="border-top:none;padding:24px 0;">
<p>© 2026 Selectum — Un service de HALBC SAS. <a href="/mentions-legales.html" style="color:var(--gray-500)">Mentions légales</a> · <a href="/a-propos.html" style="color:var(--gray-500)">À propos</a> · <a href="/politique-confidentialite.html" style="color:var(--gray-500)">Confidentialité</a> · <a href="/code-promo.html" style="color:var(--gray-500)">Codes promo</a> · <a href="/guides.html" style="color:var(--gray-500)">Guides</a></p>
</div></div></footer></body></html>'''

# conformite Coinbase : verifier qu'aucun article n'accole Coinbase a 'plateforme'/'exchange'
os.makedirs("guides",exist_ok=True)
created=[]
for d in T:
    f=f"guides/{d['slug']}.html"
    if os.path.exists(f): continue
    htmlpage=page(d)
    low=htmlpage.lower()
    # garde-fou conformite : rejette si 'coinbase' proche de 'plateforme' ou 'exchange'
    bad=False
    for kw in ["plateforme coinbase","coinbase, la plateforme","exchange coinbase","coinbase exchange"]:
        if kw in low: bad=True
    if bad: print("SKIP (conformité Coinbase):",d['slug']); continue
    open(f,"w",encoding="utf-8").write(htmlpage); created.append(d['slug'])
    if len(created)>=CAP: break

print(f"articles crypto publiés ce passage : {len(created)} (cap {CAP})")
for s in created: print("  +",s)
restants=[d['slug'] for d in T if not os.path.exists(f"guides/{d['slug']}.html")]
print("sujets encore en réserve :", len(restants))
