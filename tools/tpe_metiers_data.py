#!/usr/bin/env python3
"""Les 20 pages « meilleur TPE pour [métier] » conservées, et la redirection des autres.

Pour chaque métier :
  v, p   : profil type retenu pour la simulation (encaissements carte mensuels, ticket moyen). Ce sont des
           HYPOTHÈSES de calcul, présentées comme telles sur la page et modifiables par le lecteur.
  cols   : fonctions à comparer (tr = titres-restaurant, tip = pourboire, mob = connexion en déplacement)
  autres : part de cartes professionnelles ou hors UE à illustrer (None si sans objet)
  besoins: ce qui est propre au métier. Les jetons {…} sont remplacés par des valeurs calculées.
  faq    : questions propres au métier.
Ne rien écrire ici qui ne soit vérifié (pages officielles, texte de loi) ou calculé.
"""
M = {}

M["restaurant"] = dict(nom="restaurant", sujet="un restaurant", lieu="en restaurant", v=15000, p=40, cols=["tr", "tip", "mob"], autres=0.15, src=["tr", "tip", "mob"],
    cle="Regardez aussi les titres-restaurant et l'encaissement à table.",
    besoins=[
        ("Encaisser à table", "Un terminal autonome, connecté en 4G ou en Wi-Fi, évite au client de se lever et libère la table plus vite. Le SumUp Solo, le terminal Qonto Pocket et les terminaux myPOS ont leur propre connexion ; les lecteurs d'entrée de gamme passent par un téléphone."),
        ("Accepter les cartes titres-restaurant", "Les cartes titres-restaurant passent par le réseau Conecs. Il faut d'abord l'agrément de la Commission nationale des titres-restaurant (CNTR), puis faire activer l'option par le fournisseur du terminal. SumUp, Qonto, myPOS et Flatpay le proposent. Selon le fournisseur, ces fonds sont versés par l'émetteur du titre ou avec vos autres encaissements."),
        ("Proposer le pourboire", "Le pourboire peut s'afficher sur l'écran au moment du paiement chez SumUp, Qonto, myPOS et Square."),
        ("Volume élevé : la commission avant le matériel", "À {v} € encaissés par mois, un terminal à 99 € pèse peu : entre la solution la moins chère et la plus chère du tableau, l'écart atteint {ecart_an} € par an."),
    ],
    faq=[("Quel TPE accepte les titres-restaurant en restaurant ?", "SumUp, Qonto, myPOS et Flatpay acceptent les cartes titres-restaurant du réseau Conecs, une fois l'agrément CNTR obtenu. Square accepte certaines cartes, mais pas celles co-badgées Conecs et CB. PayPal n'indique pas le réseau Conecs pour PayPal POS.")])

M["bar"] = dict(nom="bar ou café", sujet="un bar ou un café", lieu="dans un bar", v=8000, p=12, cols=["tip", "mob"], autres=None, src=["tip", "mob"],
    cle="Avec environ {n} paiements par mois, la rapidité du sans-contact compte autant que le taux.",
    besoins=[
        ("Tenir le débit au comptoir", "Avec un ticket moyen de {p} €, {v} € encaissés représentent environ {n} paiements par mois. Le sans-contact et un terminal toujours prêt évitent la file aux heures de pointe."),
        ("Encaisser en terrasse", "Un terminal qui a sa propre connexion suit le serveur : 4G et Wi-Fi sur le SumUp Solo, 3G/4G sur le Qonto Pocket, carte SIM 4G gratuite chez myPOS."),
        ("Proposer le pourboire", "L'option pourboire s'affiche à l'écran chez SumUp, Qonto, myPOS et Square."),
        ("Recevoir la recette du week-end", "SumUp verse le lendemain, week-ends compris. myPOS crédite les fonds instantanément. Qonto verse le jour suivant, Flatpay chaque jour ouvré."),
    ],
    faq=[("Un bar a-t-il intérêt à prendre un abonnement TPE ?", "Oui à ce volume. À {v} € encaissés par mois, SumUp Plus ou myPOS Plus (0,89 % + 19 €) reviennent à {c_plus}, contre {c_sans} sans abonnement à 1,75 %. L'abonnement devient rentable à partir de 2 209 € encaissés par mois chez SumUp.")])

M["boulangerie"] = dict(nom="boulangerie", sujet="une boulangerie", lieu="en boulangerie", v=9000, p=6, cols=["tr"], autres=None, src=["tr"],
    cle="Sur un panier de {p} €, tout se joue sur le taux : aucune de ces six solutions n'ajoute de part fixe par paiement.",
    besoins=[
        ("Petits paniers : vérifier la part fixe", "Sur un ticket de {p} €, la commission se compte en centimes : {t175} à 1,75 %, {t089} à 0,89 %, {t07} à 0,7 %. Aucune des six solutions simulées n'ajoute de part fixe par paiement en présentiel. Revolut Business en facture une de 0,02 € : sur {n} paiements par mois, cela représente {fixe_revolut} en plus de la commission."),
        ("Beaucoup de paiements, peu de temps", "{v} € encaissés avec un ticket moyen de {p} €, c'est environ {n} paiements par mois. Le sans-contact et un terminal posé côté client font gagner plus de temps qu'un modèle haut de gamme."),
        ("Titres-restaurant pour la vente à emporter", "Une boulangerie qui vend sandwichs, salades ou plats à emporter peut demander l'agrément de la CNTR pour accepter les cartes titres-restaurant. SumUp, Qonto, myPOS et Flatpay les encaissent via le réseau Conecs."),
        ("Volume régulier : l'abonnement est rentable", "À {v} € par mois, SumUp Plus ou myPOS Plus coûtent {c_plus}, contre {c_sans} sans abonnement à 1,75 %."),
    ],
    faq=[("Y a-t-il des frais fixes par paiement sur les petits montants ?", "Pas chez SumUp, Qonto, PayPal POS, myPOS, Flatpay ni Square en présentiel : seule la commission en pourcentage s'applique. Revolut Business ajoute 0,02 € par paiement.")])

M["boucherie"] = dict(nom="boucherie", sujet="une boucherie", lieu="en boucherie", v=12000, p=25, cols=["tr", "mob"], autres=None, src=["tr", "mob"],
    cle="À ce volume, l'écart entre deux commissions dépasse vite le prix du terminal.",
    besoins=[
        ("La commission pèse plus que le terminal", "À {v} € encaissés par mois, l'écart entre la solution la moins chère et la plus chère atteint {ecart_an} € par an, bien plus que le prix d'un terminal."),
        ("Titres-restaurant", "Les boucheries, charcuteries et traiteurs peuvent accepter les cartes titres-restaurant après agrément de la CNTR. SumUp, Qonto, myPOS et Flatpay les encaissent via le réseau Conecs."),
        ("Marchés et tournées", "Pour vendre hors de la boutique, il faut un terminal qui a sa propre connexion : 4G et Wi-Fi sur le SumUp Solo, 3G/4G sur le Qonto Pocket, carte SIM 4G gratuite chez myPOS."),
        ("Caisse et balance", "Les lecteurs mobiles fonctionnent d'abord avec leur propre application. Si votre balance ou votre caisse doit envoyer le montant au terminal, vérifiez la compatibilité avant d'acheter."),
    ],
    faq=[("Une boucherie peut-elle encaisser les titres-restaurant par carte ?", "Oui, après agrément de la CNTR. SumUp, Qonto, myPOS et Flatpay acceptent les cartes du réseau Conecs. Square accepte certaines cartes, mais pas celles co-badgées Conecs et CB.")])

M["tabac-presse"] = dict(nom="tabac-presse", sujet="un tabac-presse", lieu="dans un tabac-presse", v=10000, p=12, cols=[], autres=None, src=[],
    cle="Sur des produits à marge fixée, chaque dixième de point de commission compte.",
    besoins=[
        ("Une commission qui se prend sur votre remise", "Sur le tabac, les jeux et la presse, votre rémunération est une remise ou une commission fixée à l'avance : celle du terminal vient en déduction. À {v} € encaissés par mois, passer de 1,75 % à la solution la moins chère économise {eco_mois} par mois."),
        ("Beaucoup de petits paiements", "Avec un ticket moyen de {p} €, {v} € encaissés représentent environ {n} paiements par mois : privilégiez le sans-contact et un terminal fixe côté client."),
        ("Montant minimum pour la carte", "Vous pouvez fixer un montant minimum pour le paiement par carte, à condition de l'afficher clairement en caisse."),
        ("Recevoir les fonds rapidement", "Les réapprovisionnements se paient vite. myPOS crédite instantanément, SumUp verse le lendemain week-ends compris, Qonto le jour suivant, Flatpay chaque jour ouvré."),
    ],
    faq=[("Quel est le TPE le moins cher pour un bureau de tabac ?", "Pour {v} € encaissés par mois : {b1} à {c1} par mois{compte1}. Sans compte pro : {b2} à {c2}. Un lecteur à 1,75 % sans abonnement revient à {c_sans}.")])

M["food-truck"] = dict(nom="food truck", sujet="un food truck", lieu="dans un food truck", v=5000, p=12, cols=["tr", "tip", "mob"], autres=None, src=["tr", "tip", "mob"],
    cle="Il faut surtout un terminal qui a sa propre connexion et qui tient la journée.",
    besoins=[
        ("Encaisser sans Wi-Fi", "Sur un emplacement ou un festival, le terminal doit avoir sa propre connexion. Le SumUp Solo intègre la 4G, le Wi-Fi et un mode hors ligne en cas de coupure ; le Qonto Pocket la 3G/4G ; les terminaux myPOS une carte SIM 4G gratuite. Les lecteurs d'entrée de gamme dépendent du téléphone."),
        ("Activité saisonnière : attention à l'engagement", "Un abonnement court toute l'année. Les formules SumUp Plus et Max engagent 12 ou 24 mois : un mois creux à 1 000 € encaissés coûte {creux_plus} avec Plus, contre {creux_sans} sans abonnement. Flatpay engage pour 36 mois et demande 1 300 € encaissés par mois, faute de quoi une redevance de 50 € HT s'applique."),
        ("Titres-restaurant", "Un food truck relève de la restauration : après agrément de la CNTR, SumUp, Qonto, myPOS et Flatpay encaissent les cartes titres-restaurant via Conecs."),
        ("Reçu sans imprimante", "Le reçu peut partir par SMS ou par e-mail : c'est le fonctionnement du Qonto Pocket, et SumUp propose aussi le code QR."),
    ],
    faq=[("Quel TPE fonctionne sans Wi-Fi dans un food truck ?", "Le SumUp Solo (4G intégrée et mode hors ligne), le Qonto Pocket (3G/4G) et les terminaux myPOS (carte SIM 4G gratuite) ont leur propre connexion. Les lecteurs PayPal POS et Square Reader passent par le téléphone.")])

M["marche"] = dict(nom="marché", sujet="un commerçant de marché", lieu="sur un marché", v=3000, p=15, cols=["mob"], autres=None, src=["mob"],
    cle="Sur un marché, il faut une connexion autonome et aucun frais les semaines sans vente.",
    besoins=[
        ("Une connexion qui ne dépend pas du lieu", "Le SumUp Solo intègre la 4G, le Wi-Fi et un mode hors ligne ; le Qonto Pocket la 3G/4G ; les terminaux myPOS une carte SIM 4G gratuite. Avec un lecteur relié au téléphone, c'est le réseau de votre mobile qui compte."),
        ("Démarrer sans acheter de terminal", "Avec Tap to Pay, le téléphone sert de terminal sans contact : 0 € de matériel chez SumUp, et la fonction est comprise dans les comptes Qonto, sur iPhone et Android."),
        ("Ventes irrégulières", "Sans abonnement, vous ne payez rien les semaines sans marché. Flatpay engage pour 36 mois et demande au moins 1 300 € encaissés par mois (sinon 50 € HT de redevance), et les formules SumUp Plus et Max engagent 12 ou 24 mois."),
        ("Petits montants", "Sur un ticket de {p} €, la commission est de {t175} à 1,75 % et de {t07} à 0,7 %."),
    ],
    faq=[("Peut-on encaisser la carte sur un marché sans terminal ?", "Oui, avec Tap to Pay : le téléphone sert de terminal sans contact. SumUp le propose sans achat de matériel, Qonto sur iPhone et Android.")])

M["coiffeur"] = dict(nom="coiffeur", sujet="un salon de coiffure", lieu="dans un salon de coiffure", v=6000, p=35, cols=["tip"], autres=None, src=["tip"],
    cle="Le volume est régulier : une formule à commission réduite est rentable, et le pourboire doit pouvoir s'ajouter à l'écran.",
    besoins=[
        ("Le pourboire à l'écran", "Le client peut ajouter un pourboire au moment de payer chez SumUp, Qonto, myPOS et Square."),
        ("Un volume régulier, donc une formule adaptée", "Un salon encaisse à peu près la même somme chaque mois. À {v} €, SumUp Plus ou myPOS Plus (0,89 % + 19 €) coûtent {c_plus}, contre {c_sans} sans abonnement à 1,75 % : {eco_plus_an} € d'écart par an."),
        ("Sur une prestation à {p} €", "La commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %."),
        ("Caisse et prise de rendez-vous", "Si vous utilisez un logiciel de rendez-vous avec caisse, vérifiez quel terminal il pilote avant d'acheter : les lecteurs mobiles fonctionnent d'abord avec leur propre application."),
    ],
    faq=[("Peut-on laisser un pourboire par carte chez le coiffeur ?", "Oui, si le terminal propose l'option : c'est le cas chez SumUp, Qonto, myPOS et Square, où le pourboire s'ajoute à l'écran au moment du paiement.")])

M["institut-beaute"] = dict(nom="institut de beauté", sujet="un institut de beauté", lieu="dans un institut de beauté", v=5000, p=50, cols=["tip"], autres=None, src=["tip"],
    cle="Sur des prestations à {p} €, l'écart de commission se voit sur chaque ticket.",
    besoins=[
        ("Un ticket élevé", "Sur une prestation à {p} €, la commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %."),
        ("Acomptes et rendez-vous non honorés", "Demander un acompte suppose un paiement à distance (lien de paiement ou saisie de la carte). Ce type de paiement est facturé plus cher que le présentiel : vérifiez ce taux sur la grille, il n'entre pas dans la simulation ci-dessous."),
        ("Le pourboire à l'écran", "L'option existe chez SumUp, Qonto, myPOS et Square."),
        ("Volume régulier", "À {v} € par mois, SumUp Plus ou myPOS Plus coûtent {c_plus}, contre {c_sans} sans abonnement."),
    ],
    faq=[("Quel TPE pour une esthéticienne à domicile ?", "Un terminal qui a sa propre connexion (SumUp Solo, Qonto Pocket, myPOS) ou Tap to Pay sur le téléphone, sans achat de matériel chez SumUp. Sous 2 209 € encaissés par mois, restez sans abonnement.")])

M["taxi-vtc"] = dict(nom="taxi ou VTC", sujet="un taxi", lieu="dans un taxi", v=4000, p=25, cols=["mob"], autres=0.2, src=["mob", "taxi"],
    cle="Pour un taxi, le terminal est une obligation légale, et il doit fonctionner partout.",
    besoins=[
        ("Une obligation légale pour les taxis", "Le code des transports (article L3121-1) impose aux taxis d'être équipés d'un terminal de paiement électronique. La DGCCRF précise qu'il doit être visible du passager et permettre de régler la course par carte quel que soit son montant."),
        ("Une connexion dans le véhicule", "Le SumUp Solo intègre la 4G et un mode hors ligne, le Qonto Pocket la 3G/4G, les terminaux myPOS une carte SIM 4G gratuite. Un lecteur relié au téléphone dépend du réseau de votre mobile."),
        ("Le reçu", "Le reçu peut partir par SMS ou e-mail ; c'est le fonctionnement du Qonto Pocket, et SumUp propose aussi le code QR."),
        ("Gares et aéroports : les cartes étrangères", "Une clientèle de voyageurs paie plus souvent avec une carte professionnelle ou étrangère, facturée plus cher par certains acteurs : voir le calcul sous la simulation."),
    ],
    faq=[("Le TPE est-il obligatoire pour un taxi ?", "Oui. L'article L3121-1 du code des transports impose aux taxis un terminal de paiement électronique, et le passager peut payer par carte quel que soit le montant de la course."),
         ("Et pour un VTC ?", "L'obligation du code des transports vise les taxis. Un VTC qui encaisse ses clients en direct a les mêmes critères de choix : connexion autonome, reçu dématérialisé, pas d'abonnement si l'activité est irrégulière.")])

M["artisan"] = dict(nom="artisan", sujet="un artisan", lieu="sur un chantier", v=6000, p=300, cols=["mob"], autres=0.3, src=["mob"],
    cle="Sur des factures à {p} €, la commission par paiement et les cartes professionnelles font la différence.",
    besoins=[
        ("Des montants élevés", "Sur une facture de {p} €, la commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %. Vérifiez aussi le plafond par transaction de votre terminal et celui de la carte du client."),
        ("Encaisser chez le client", "Sur un chantier, il faut un terminal qui a sa propre connexion (SumUp Solo, Qonto Pocket, myPOS) ou Tap to Pay sur le téléphone, sans achat de matériel chez SumUp."),
        ("Clients professionnels", "Un client qui règle avec une carte d'entreprise ne paie pas la même commission partout : Qonto passe de 0,7 % à 2,6 % sur les cartes professionnelles. Le calcul figure sous la simulation."),
        ("Acomptes", "Un acompte demandé à distance (lien de paiement) est facturé plus cher que le présentiel et n'entre pas dans la simulation."),
    ],
    faq=[("Un artisan a-t-il besoin d'un abonnement TPE ?", "Cela dépend du volume. Sous 2 209 € encaissés par carte chaque mois, le sans-abonnement à 1,75 % est moins cher chez SumUp. À {v} €, SumUp Plus ou myPOS Plus coûtent {c_plus}, contre {c_sans} sans abonnement.")])

M["garage"] = dict(nom="garage", sujet="un garage", lieu="dans un garage", v=15000, p=250, cols=[], autres=0.3, src=[],
    cle="Factures élevées et cartes d'entreprise : c'est le taux réellement appliqué qui compte.",
    besoins=[
        ("Des factures élevées", "Sur une facture de {p} €, la commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %. Vérifiez le plafond par transaction avant de choisir."),
        ("Véhicules de société et flottes", "Une partie de la clientèle règle avec une carte professionnelle. Qonto passe alors de 0,7 % à 2,6 % ; Flatpay applique le même taux à toutes les cartes, 1,29 % au maximum. Le calcul figure sous la simulation."),
        ("Volume élevé : l'abonnement s'impose", "À {v} € par mois, un lecteur sans abonnement à 1,75 % coûte {c_sans}. SumUp Plus ou myPOS Plus reviennent à {c_plus}."),
        ("Payer les pièces", "myPOS crédite les fonds instantanément, SumUp verse le lendemain week-ends compris, Qonto le jour suivant, Flatpay chaque jour ouvré."),
    ],
    faq=[("Quel TPE pour un garage qui a beaucoup de clients professionnels ?", "Comparez le taux sur les cartes professionnelles, pas seulement le taux affiché. Qonto facture 2,6 % sur ces cartes au lieu de 0,7 %, Flatpay applique un taux unique de 1,29 % au maximum.")])

M["fleuriste"] = dict(nom="fleuriste", sujet="un fleuriste", lieu="chez un fleuriste", v=5000, p=30, cols=["mob"], autres=None, src=["mob"],
    cle="L'activité est faite de pics : l'abonnement ne vaut que si les mois creux restent au-dessus du seuil.",
    besoins=[
        ("Des pics, puis des mois calmes", "Saint-Valentin, fête des Mères, Toussaint : l'encaissement varie fortement. Chez SumUp, la formule Plus n'est gagnante que les mois où vous dépassez 2 209 € encaissés ; elle engage 12 ou 24 mois. Un mois à 1 000 € coûte {creux_plus} avec Plus, contre {creux_sans} sans abonnement."),
        ("Livraisons et marchés", "Pour encaisser hors de la boutique : SumUp Solo (4G intégrée), Qonto Pocket (3G/4G), myPOS (carte SIM 4G gratuite), ou Tap to Pay sur le téléphone."),
        ("Commandes par téléphone", "Un paiement à distance (lien de paiement) est facturé plus cher que le présentiel et n'entre pas dans la simulation."),
        ("Sur un bouquet à {p} €", "La commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %."),
    ],
    faq=[("Faut-il un abonnement TPE quand l'activité est saisonnière ?", "Seulement si les mois creux restent au-dessus du seuil de rentabilité : 2 209 € encaissés par mois chez SumUp, 2 375 € chez myPOS (hors virements vers votre banque, 1 € l'un en formule One). En dessous, le sans-abonnement coûte moins cher.")])

M["boutique"] = dict(nom="boutique", sujet="une boutique", lieu="en boutique", v=8000, p=45, cols=[], autres=0.1, src=[],
    cle="En boutique, comparez la commission à votre volume réel, puis le lien avec la caisse.",
    besoins=[
        ("Le lien avec la caisse", "PayPal POS et Square fournissent leur propre logiciel de caisse. Si vous avez déjà une caisse, vérifiez quels terminaux elle pilote avant d'acheter."),
        ("Volume régulier : choisir la bonne formule", "À {v} € par mois, SumUp Plus ou myPOS Plus coûtent {c_plus}, contre {c_sans} sans abonnement à 1,75 %."),
        ("Clientèle de passage et cartes étrangères", "En zone touristique, une part des paiements vient de cartes étrangères, facturées plus cher par certains acteurs : Square ajoute 1,5 % sur les cartes hors France, Qonto passe à 2,6 % hors Union européenne. Le calcul figure sous la simulation."),
        ("Sur un panier de {p} €", "La commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %."),
    ],
    faq=[("Quel TPE pour une petite boutique qui démarre ?", "Sous 2 209 € encaissés par mois, un lecteur sans abonnement suffit : Square à 1,65 %, SumUp ou PayPal POS à 1,75 %, myPOS à 1,69 % plus 1 € par virement vers votre banque. Avec un compte pro Qonto, le terminal Qonto devient moins cher dès 950 € encaissés par mois environ.")])

M["hotel"] = dict(nom="hôtel", sujet="un hôtel", lieu="dans un hôtel", v=20000, p=150, cols=[], autres=0.3, src=[],
    cle="Avec une clientèle étrangère, le taux sur les cartes hors Union européenne change le classement des coûts.",
    besoins=[
        ("Les cartes étrangères", "C'est le point qui change le plus la facture d'un hôtel. Qonto passe de 0,7 % à 2,6 % sur les cartes hors Union européenne et professionnelles, Square ajoute 1,5 % sur les cartes hors France, Flatpay applique le même taux à toutes les cartes (1,29 % au maximum). Le calcul figure sous la simulation."),
        ("La pré-autorisation", "L'empreinte de carte à l'arrivée (pré-autorisation) n'est pas proposée par tous les lecteurs mobiles : faites-vous confirmer la fonction avant de choisir."),
        ("Des montants élevés", "Sur une nuitée à {p} €, la commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %. Vérifiez le plafond par transaction."),
        ("Au-delà de 20 000 € par mois", "Qonto annonce 0,5 % à partir de 20 000 € encaissés par mois sur les cartes de l'Union européenne : la simulation applique ce taux dès ce montant."),
    ],
    faq=[("Quel TPE pour un hôtel avec beaucoup de clients étrangers ?", "Regardez le taux sur les cartes hors Union européenne. Flatpay applique un taux unique (1,29 % au maximum) quelle que soit la carte ; Qonto passe de 0,7 % à 2,6 % ; Square ajoute 1,5 % hors France.")])

M["profession-liberale"] = dict(nom="profession libérale", sujet="un professionnel libéral", lieu="en cabinet", v=3000, p=60, cols=[], autres=None, src=[],
    cle="Peu de paiements, des montants moyens : inutile de payer un abonnement élevé.",
    besoins=[
        ("Carte bancaire et carte Vitale : deux appareils", "Ces terminaux encaissent la carte bancaire. Ils ne lisent pas la carte Vitale et ne télétransmettent pas les feuilles de soins : pour cela, il faut un lecteur agréé SESAM-Vitale."),
        ("Peu de paiements par jour", "Avec un ticket moyen de {p} €, {v} € encaissés représentent environ {n} paiements par mois. Un lecteur simple suffit, ou Tap to Pay sur le téléphone, sans achat de matériel chez SumUp."),
        ("Un reçu sans imprimante", "Le reçu peut partir par e-mail ou SMS, ce qui évite l'imprimante sur le bureau."),
        ("Si vous avez déjà un compte pro", "Le terminal Qonto est réservé aux titulaires d'un compte Qonto (dès 9 € HT par mois). Si ce compte vous sert déjà, seule la commission de 0,7 % s'ajoute."),
    ],
    faq=[("Un TPE mobile peut-il lire la carte Vitale ?", "Non. SumUp, Qonto, PayPal POS, myPOS, Flatpay et Square encaissent la carte bancaire uniquement. La carte Vitale demande un lecteur agréé SESAM-Vitale.")])

M["kine-osteo"] = dict(nom="kiné ou ostéopathe", sujet="un kinésithérapeute ou un ostéopathe", lieu="en cabinet de kinésithérapie ou d'ostéopathie", v=2500, p=55, cols=["mob"], autres=None, src=["mob"],
    cle="À ce volume, l'abonnement et le sans-abonnement se valent : c'est la régularité des encaissements qui tranche.",
    besoins=[
        ("Kiné et ostéopathe n'encaissent pas la même chose", "Un kinésithérapeute qui pratique le tiers payant n'encaisse que la part restant à la charge du patient ; un ostéopathe, dont les séances ne sont pas remboursées par l'Assurance maladie, encaisse la séance entière. Le volume par carte n'est donc pas le même : ajustez le montant dans la simulation."),
        ("Carte bancaire et carte Vitale : deux appareils", "Ces terminaux ne lisent pas la carte Vitale. La télétransmission demande un lecteur agréé SESAM-Vitale."),
        ("Autour du seuil de l'abonnement", "Chez SumUp, la formule Plus devient moins chère à partir de 2 209 € encaissés par mois. À {v} €, elle coûte {c_plus}, contre {c_sans} sans abonnement : l'écart est faible, et Plus engage 12 ou 24 mois."),
        ("Soins à domicile", "SumUp Solo (4G intégrée), Qonto Pocket (3G/4G) et myPOS (carte SIM 4G gratuite) fonctionnent sans Wi-Fi ; Tap to Pay transforme le téléphone en terminal."),
    ],
    faq=[("Quel TPE pour un ostéopathe ?", "Pour {v} € encaissés par mois : {b1} à {c1}{compte1}. Sans compte pro : {b2} à {c2}. Sous 2 209 € par mois, restez sans abonnement.")])

M["veterinaire"] = dict(nom="vétérinaire", sujet="une clinique vétérinaire", lieu="en clinique vétérinaire", v=12000, p=80, cols=["mob"], autres=None, src=["mob"],
    cle="Factures élevées et visites à l'extérieur : il faut un taux bas et un terminal autonome.",
    besoins=[
        ("Des factures élevées", "Sur une consultation à {p} €, la commission est de {t175} à 1,75 %, {t089} à 0,89 % et {t07} à 0,7 %. Pour une chirurgie, vérifiez le plafond par transaction du terminal."),
        ("Visites à domicile et en élevage", "Hors de la clinique, le réseau est incertain. Le SumUp Solo intègre la 4G et un mode hors ligne en cas de coupure ; le Qonto Pocket la 3G/4G ; les terminaux myPOS une carte SIM 4G gratuite."),
        ("Urgences de nuit et de week-end", "SumUp verse le lendemain, week-ends compris ; myPOS crédite instantanément ; Qonto verse le jour suivant, Flatpay chaque jour ouvré."),
        ("Volume élevé", "À {v} € par mois, l'écart entre la solution la moins chère et la plus chère atteint {ecart_an} € par an."),
    ],
    faq=[("Quel TPE pour un vétérinaire qui se déplace ?", "Un terminal qui a sa propre connexion : SumUp Solo (4G et mode hors ligne), Qonto Pocket (3G/4G) ou myPOS (carte SIM 4G gratuite).")])

M["auto-entrepreneur"] = dict(nom="auto-entrepreneur", sujet="un auto-entrepreneur", lieu="en micro-entreprise", v=1500, p=40, cols=["mob"], autres=None, src=["mob"],
    cle="En micro-entreprise, la commission ne se déduit pas : elle se compare au centime.",
    besoins=[
        ("Des frais qui ne se déduisent pas", "En micro-entreprise, les cotisations se calculent sur le chiffre d'affaires encaissé, commission comprise. Les frais de terminal ne se déduisent pas : sur {v} € encaissés, vous cotisez sur {v} €, même si {c_sans} sont partis en commission à 1,75 %."),
        ("Démarrer à 0 €", "Avec Tap to Pay, le téléphone sert de terminal : aucun achat de matériel chez SumUp. Sinon, le lecteur Square coûte 19 €, le PayPal Reader 29 €, le SumUp Solo Lite 34 €."),
        ("Compte pro : obligatoire ou non ?", "Un compte bancaire dédié à l'activité devient obligatoire lorsque le chiffre d'affaires dépasse 10 000 € deux années civiles de suite (article L613-10 du code de la sécurité sociale). Si vous ouvrez de toute façon un compte Qonto, son terminal à 0,7 % devient moins cher qu'un lecteur à 1,75 % dès 857 € encaissés par mois."),
        ("Pas d'engagement", "Les formules sans abonnement de SumUp, PayPal POS, myPOS et Square ne coûtent rien les mois sans vente (myPOS facture 20 € après dix mois sans transaction). Flatpay engage pour 36 mois et demande 1 300 € encaissés par mois au minimum."),
    ],
    faq=[("Quel TPE sans abonnement pour un auto-entrepreneur ?", "Square à 1,65 %, SumUp et PayPal POS à 1,75 %, myPOS à 1,69 % plus 1 € par virement vers votre banque : aucun abonnement, aucun engagement. Pour 1 000 € encaissés, comptez 16,50 € à 17,50 € de commission.")])

M["association"] = dict(nom="association", sujet="une association", lieu="dans une association", v=800, p=10, cols=["mob"], autres=None, src=["mob", "asso"],
    cle="Pour des encaissements ponctuels, il ne faut ni abonnement ni minimum mensuel.",
    besoins=[
        ("Aucun frais les mois sans événement", "Une association encaisse par à-coups : buvette, kermesse, cotisations de rentrée. Les formules sans abonnement de SumUp, PayPal POS, myPOS et Square ne coûtent rien entre deux événements (myPOS facture 20 € après dix mois sans transaction). Flatpay engage pour 36 mois et demande 1 300 € encaissés par mois, faute de quoi une redevance de 50 € HT s'applique."),
        ("Ouvrir un compte au nom de l'association", "SumUp a une offre dédiée aux organisations associatives. Le terminal Qonto suppose un compte pro Qonto (dès 9 € HT par mois), facturé aussi les mois sans encaissement."),
        ("Encaisser à plusieurs", "Avec Tap to Pay, le téléphone d'un bénévole sert de terminal sans contact, sans achat de matériel chez SumUp."),
        ("Petits montants", "Sur une consommation à {p} €, la commission est de {t175} à 1,75 % et de {t165} à 1,65 %."),
    ],
    faq=[("Une association peut-elle avoir un TPE ?", "Oui. SumUp propose une offre pour les organisations associatives, sans abonnement. Il faut un compte au nom de l'association pour recevoir les versements.")])

# ---- Pages supprimées : redirection 301 vers la page conservée la plus proche (sinon le comparatif principal) ----
PRINCIPAL = "terminaux-paiement"
VERS = {
    "restaurant": ["brasserie", "cafe-restaurant", "creperie", "pizzeria", "restaurant-japonais", "kebab", "snack-fast-food", "dark-kitchen", "food-court", "traiteur", "salon-de-the", "glacier"],
    "bar": ["bar-a-chicha", "bar-a-vin", "discotheque"],
    "boulangerie": ["patisserie"],
    "boucherie": ["fromagerie", "poissonnerie"],
    "food-truck": ["camion-pizza", "vendeur-glaces"],
    "marche": ["producteur-vente-directe", "brocante-antiquaire"],
    "coiffeur": ["barbier", "coiffeur-domicile"],
    "institut-beaute": ["onglerie", "spa", "salon-de-massage", "estheticienne-domicile", "tatoueur"],
    "artisan": ["serrurier", "paysagiste", "demenageur"],
    "garage": ["station-service"],
    "fleuriste": ["jardinerie"],
    "boutique": ["animalerie", "bijouterie", "librairie", "magasin-bio", "magasin-chaussures", "magasin-decoration", "magasin-informatique", "magasin-jouets", "magasin-meubles",
                 "magasin-musique", "magasin-puericulture", "magasin-sport", "magasin-vape", "maroquinerie", "pret-a-porter", "quincaillerie", "opticien", "galerie-art", "pressing",
                 "laverie", "cordonnerie", "reparateur-telephone", "velociste", "epicerie", "caviste", "primeur", "pharmacie"],
    "hotel": ["camping", "gite-chambre-hotes"],
    "profession-liberale": ["dentiste", "psychologue", "sophrologue", "naturopathe", "opticien-domicile"],
    "veterinaire": ["toiletteur"],
    "auto-entrepreneur": ["photographe", "dj-musicien", "coach-sportif"],
    "association": ["ecole-de-danse", "studio-yoga"],
    PRINCIPAL: ["salle-de-sport", "escape-game", "auto-ecole"],
}
# Pages « meilleur-tpe-* » qui ne sont pas des métiers : conservées telles quelles
HORS_METIER = ["mobile", "pas-cher", "francais", "pme"]
