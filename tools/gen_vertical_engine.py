#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Moteur de contenu GENERIQUE multi-verticales pour selectum.fr.
Chaque verticale = un classement (comparatif P1/P2/P3) + une grappe de guides long-tail
maillés vers lui et vers les pages d'affiliation réelles. Même patron editorial que les
moteurs crypto/TPE. Ne jamais inventer de taux/prix/primes/rendements/codes.

Usage : python3 tools/gen_vertical_engine.py <verticale> [cap]
        python3 tools/gen_vertical_engine.py all [cap]      # toutes les verticales
Verticales : hebergement, vpn, banque-pro, bourse
"""
import os, sys, html, json, datetime

D = datetime.date.today()
MOIS=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
DISP=f"{D.day} {MOIS[D.month-1]} {D.year}"; ISO=D.isoformat()

def P(*x): return "".join(f"<p>{p}</p>" for p in x)
def H2(i,t): return f'<h2 id="{i}">{t}</h2>'
def UL(x): return "<ul>"+"".join(f"<li>{i}</li>" for i in x)+"</ul>"
def OL(x): return "<ol>"+"".join(f"<li>{i}</li>" for i in x)+"</ol>"
def BOX(t): return f'<div class="highlight-box"><p>{t}</p></div>'

# -------- Config par verticale (toutes les ancres vérifiées comme existantes) --------
VERTICALS = {
 "hebergement": {
   "cat":"Hébergement web",
   "comp_url":"/comparatifs/meilleur-hebergement-web.html","comp_label":"comparatif des hébergeurs web",
   "cta_title":"👉 Trouver le bon hébergeur",
   "afflabel":{"hostinger":"Hostinger","ionos":"IONOS","o2switch":"o2switch","ovhcloud":"OVHcloud","infomaniak":"Infomaniak"},
   "also":[("/comparatifs/meilleur-hebergement-web.html","Comparatif hébergeurs web →"),
           ("/comparatifs/hebergement-wordpress.html","Hébergement WordPress →"),
           ("/comparatifs/hebergement-pas-cher.html","Hébergement pas cher →")],
   "risk":"",
 },
 "vpn": {
   "cat":"VPN",
   "comp_url":"/comparatifs/meilleur-vpn.html","comp_label":"comparatif des VPN",
   "cta_title":"👉 Choisir le bon VPN",
   "afflabel":{"nordvpn":"NordVPN","surfshark":"Surfshark","expressvpn":"ExpressVPN","cyberghost":"CyberGhost","protonvpn":"Proton VPN"},
   "also":[("/comparatifs/meilleur-vpn.html","Comparatif des VPN →"),
           ("/comparatifs/vpn-streaming.html","VPN pour le streaming →"),
           ("/comparatifs/vpn-pas-cher.html","VPN pas cher →")],
   "risk":"",
 },
 "banque-pro": {
   "cat":"Banque pro",
   "comp_url":"/comparatifs/banque-pro-en-ligne.html","comp_label":"comparatif des banques pro en ligne",
   "cta_title":"👉 Trouver le bon compte pro",
   "afflabel":{"qonto":"Qonto","shine":"Shine","finom":"Finom","revolut":"Revolut","blank":"Blank"},
   "also":[("/comparatifs/banque-pro-en-ligne.html","Comparatif banques pro →"),
           ("/comparatifs/meilleure-banque-en-ligne.html","Meilleure banque en ligne →"),
           ("/comparatifs/banque-sans-condition-de-revenus.html","Banque sans condition de revenus →")],
   "risk":"",
 },
 "bourse": {
   "cat":"Bourse & investissement",
   "comp_url":"/comparatifs/meilleur-courtier-bourse.html","comp_label":"comparatif des courtiers en bourse",
   "cta_title":"👉 Choisir le bon courtier",
   "afflabel":{"trade-republic":"Trade Republic","etoro":"eToro","xtb":"XTB","trading-212":"Trading 212","degiro":"DEGIRO"},
   "also":[("/comparatifs/meilleur-courtier-bourse.html","Comparatif des courtiers →"),
           ("/comparatifs/courtier-bourse-debutant.html","Courtier pour débutant →"),
           ("/comparatifs/assurance-vie-etf.html","Assurance-vie ETF →")],
   "risk":"⚠️ Investir comporte un risque de perte en capital. Cet article est informatif et ne constitue pas un conseil en investissement.",
 },
}

def cta(V, affs):
    chips="".join(f'<a href="/code-promo/{a}.html" class="rel-chip">Offre {V["afflabel"][a]} →</a>' for a in affs)
    return (f'<div class="rel-links" style="background:#f5f8ff;border:1px solid #e2ecff;border-radius:14px;padding:18px 20px;margin:22px 0;">'
            f'<h2 style="margin-top:0;">{V["cta_title"]}</h2>'
            f'<p>Comparez les solutions dans notre <a href="{V["comp_url"]}">{V["comp_label"]}</a>, puis voyez les offres :</p>'
            f'<div class="rel-list">{chips}</div></div>')

# -------- Banques de sujets (6 par verticale) --------
TOPICS = {"hebergement":[], "vpn":[], "banque-pro":[], "bourse":[]}
def add(v,**k): TOPICS[v].append(k)

# ===== HÉBERGEMENT =====
add("hebergement",slug="comment-choisir-son-hebergement-web",aff=["hostinger","o2switch"],
 title="Comment choisir son hébergement web en 2027 ?",
 desc="Comment choisir un hébergement web en 2027 : mutualisé ou VPS, performance, support, nom de domaine, SSL. Les critères clairs pour héberger son site.",
 h1="Comment choisir son hébergement web ?",
 lead="Le bon hébergement dépend de votre type de site, de votre trafic et de vos compétences techniques. Voici les critères qui comptent vraiment.",
 body=H2("criteres","Les critères qui comptent")
  +UL(["<strong>Type d'hébergement</strong> : mutualisé (simple), VPS ou dédié (plus de contrôle).",
       "<strong>Performance</strong> : vitesse, stockage SSD, ressources garanties.",
       "<strong>Support</strong> réactif et en français.",
       "<strong>Nom de domaine</strong> et certificat SSL inclus ou non.",
       "<strong>Sauvegardes</strong> et facilité de migration."])
  +H2("profils","Selon votre projet")
  +P("Pour un <strong>site vitrine ou un blog</strong>, un hébergement mutualisé suffit. Pour une <strong>boutique en ligne</strong> ou un trafic élevé, un VPS ou une offre optimisée est plus sûr.")
  +cta(VERTICALS["hebergement"],["hostinger","o2switch"])
  +H2("eviter","Les pièges à éviter")
  +UL(["Choisir sur le seul prix d'appel (renouvellement souvent plus cher).","Négliger le support et les sauvegardes.","Sous-dimensionner les ressources."]),
 faq=[("Quel hébergement web choisir pour débuter ?","Un hébergement mutualisé avec nom de domaine et SSL inclus suffit pour un site vitrine ou un blog."),
      ("Mutualisé ou VPS ?","Mutualisé pour un petit site simple ; VPS dès que vous avez besoin de plus de ressources ou de contrôle."),
      ("Le prix d'appel est-il fiable ?","Attention au tarif de renouvellement, souvent plus élevé que la première période promotionnelle.")])

add("hebergement",slug="hebergement-mutualise-vs-vps",aff=["hostinger","ovhcloud"],
 title="Hébergement mutualisé ou VPS : que choisir en 2027 ?",
 desc="Hébergement mutualisé vs VPS en 2027 : différences, performance, coût, pour qui. Le guide pour choisir le bon type d'hébergement selon votre site.",
 h1="Hébergement mutualisé ou VPS : que choisir ?",
 lead="C'est la décision structurante de tout hébergement. Elle dépend de votre trafic, de vos besoins et de votre aisance technique.",
 body=H2("mutualise","L'hébergement mutualisé")
  +UL(["Vous partagez un serveur avec d'autres sites : <strong>coût réduit</strong>.",
       "Simple à gérer, idéal pour <strong>blogs et sites vitrines</strong>.",
       "Moins de contrôle et de ressources garanties."])
  +H2("vps","Le VPS")
  +UL(["Des <strong>ressources dédiées</strong> dans un environnement virtualisé.",
       "Plus de contrôle et de puissance pour <strong>trafic élevé</strong> ou applications.",
       "Demande un minimum de compétences techniques."])
  +cta(VERTICALS["hebergement"],["hostinger","ovhcloud"])
  +P("Voir aussi le <a href=\"/comparatifs/meilleur-hebergement-web.html\">comparatif des hébergeurs</a>."),
 faq=[("Mutualisé ou VPS pour un blog ?","Le mutualisé suffit largement pour un blog ou un site vitrine à trafic modéré."),
      ("Quand passer au VPS ?","Dès que le trafic augmente ou que vous avez besoin de ressources garanties et de plus de contrôle."),
      ("Le VPS est-il plus cher ?","Oui, mais il offre des ressources dédiées ; le surcoût se justifie au-delà d'un certain trafic.")])

add("hebergement",slug="hebergement-wordpress-comment-choisir",aff=["hostinger","o2switch"],
 title="Quel hébergement pour WordPress en 2027 ?",
 desc="Hébergement WordPress en 2027 : critères, hébergement optimisé, performance, sauvegardes. Le guide pour choisir où héberger son site WordPress.",
 h1="Quel hébergement pour WordPress ?",
 lead="WordPress fonctionne sur presque tous les hébergements, mais certains sont optimisés pour lui. Voici comment choisir.",
 body=H2("optimise","Hébergement WordPress optimisé")
  +P("Un hébergement <strong>optimisé WordPress</strong> propose souvent l'installation en un clic, un cache serveur, des mises à jour facilitées et un support spécialisé.")
  +H2("criteres","Les critères à regarder")
  +UL(["<strong>Vitesse</strong> et cache serveur.","<strong>Sauvegardes</strong> automatiques.","<strong>SSL</strong> inclus.","Facilité de <strong>migration</strong>."])
  +cta(VERTICALS["hebergement"],["hostinger","o2switch"])
  +P("Voir le <a href=\"/comparatifs/hebergement-wordpress.html\">comparatif hébergement WordPress</a>."),
 faq=[("Quel hébergement pour WordPress ?","Un hébergement mutualisé correct suffit pour débuter ; une offre optimisée WordPress apporte vitesse et confort."),
      ("WordPress a-t-il besoin d'un hébergement spécial ?","Non, mais un hébergement optimisé facilite l'installation, le cache et les sauvegardes."),
      ("Comment accélérer un site WordPress ?","Un hébergement avec cache serveur, un bon thème et des images optimisées font la différence.")])

add("hebergement",slug="certificat-ssl-pourquoi-c-est-important",aff=["hostinger","infomaniak"],
 title="Certificat SSL : pourquoi c'est important en 2027 ?",
 desc="Certificat SSL en 2027 : à quoi il sert, pourquoi le HTTPS est indispensable, comment l'obtenir. Le guide clair pour sécuriser son site web.",
 h1="Certificat SSL : pourquoi c'est important ?",
 lead="Le petit cadenas dans la barre d'adresse n'est pas qu'un détail : il conditionne la confiance, le référencement et la sécurité.",
 body=H2("role","À quoi sert le SSL")
  +P("Un <strong>certificat SSL</strong> chiffre les échanges entre le navigateur et le site (HTTPS). Il protège les données et rassure les visiteurs.")
  +H2("pourquoi","Pourquoi c'est indispensable")
  +UL(["<strong>Sécurité</strong> des données transmises.","<strong>Confiance</strong> des visiteurs (cadenas).","<strong>Référencement</strong> : le HTTPS est un signal attendu."])
  +cta(VERTICALS["hebergement"],["hostinger","infomaniak"])
  +P("La plupart des hébergeurs incluent désormais un certificat SSL gratuit (Let's Encrypt)."),
 faq=[("Le SSL est-il obligatoire ?","Pas légalement en soi, mais le HTTPS est devenu un standard attendu pour la sécurité et le référencement."),
      ("Le SSL est-il payant ?","De nombreux hébergeurs incluent un certificat gratuit ; des certificats payants existent pour des besoins avancés."),
      ("Comment activer le HTTPS ?","Via votre hébergeur, qui propose généralement l'activation d'un certificat SSL en quelques clics.")])

add("hebergement",slug="nom-de-domaine-comment-ca-marche",aff=["ionos","hostinger"],
 title="Nom de domaine : comment ça marche en 2027 ?",
 desc="Nom de domaine en 2027 : définition, extension, réservation, lien avec l'hébergement. Le guide pour comprendre et choisir son nom de domaine.",
 h1="Nom de domaine : comment ça marche ?",
 lead="C'est l'adresse de votre site. Bien le choisir et comprendre son fonctionnement évite des erreurs coûteuses.",
 body=H2("definition","Ce qu'est un nom de domaine")
  +P("Un <strong>nom de domaine</strong> (ex. monsite.fr) est l'adresse que tapent vos visiteurs. Il se loue à l'année auprès d'un registrar, souvent votre hébergeur.")
  +H2("choisir","Bien le choisir")
  +UL(["Court, <strong>mémorisable</strong> et lié à votre activité.","Une <strong>extension</strong> adaptée (.fr, .com…).","Vérifier la <strong>disponibilité</strong> avant tout."])
  +cta(VERTICALS["hebergement"],["ionos","hostinger"])
  +P("Nom de domaine et hébergement vont souvent de pair : voir le <a href=\"/comparatifs/meilleur-hebergement-web.html\">comparatif des hébergeurs</a>."),
 faq=[("Nom de domaine et hébergement, c'est pareil ?","Non : le domaine est l'adresse, l'hébergement stocke le site. Ils sont complémentaires et souvent vendus ensemble."),
      ("Combien coûte un nom de domaine ?","Cela dépend de l'extension ; il se loue à l'année. Comparez renouvellement inclus."),
      ("Peut-on changer de nom de domaine plus tard ?","Oui, mais cela demande des redirections pour préserver le référencement.")])

add("hebergement",slug="migrer-son-site-vers-un-autre-hebergeur",aff=["o2switch","hostinger"],
 title="Comment migrer son site vers un autre hébergeur en 2027 ?",
 desc="Migrer son site web vers un autre hébergeur en 2027 : étapes, sauvegarde, DNS, sans coupure. Le guide pour changer d'hébergement sereinement.",
 h1="Comment migrer son site vers un autre hébergeur ?",
 lead="Changer d'hébergeur fait peur, mais la démarche est balisée. Voici les étapes pour migrer sans perdre son site.",
 body=H2("etapes","Les étapes clés")
  +OL(["<strong>Sauvegarder</strong> fichiers et base de données.",
       "Préparer le site chez le <strong>nouvel hébergeur</strong>.",
       "Tester avant de basculer les <strong>DNS</strong>.",
       "Basculer le <strong>nom de domaine</strong> et vérifier."])
  +H2("conseils","Pour éviter la coupure")
  +P("Gardez l'ancien hébergement actif le temps de la propagation DNS. Beaucoup d'hébergeurs proposent une <strong>migration assistée</strong>.")
  +cta(VERTICALS["hebergement"],["o2switch","hostinger"])
  +P("Voir le <a href=\"/comparatifs/meilleur-hebergement-web.html\">comparatif des hébergeurs</a>."),
 faq=[("Migrer un site est-il risqué ?","Peu, si vous sauvegardez tout et testez avant de basculer les DNS. Une migration assistée réduit encore le risque."),
      ("Le site sera-t-il coupé pendant la migration ?","Pas si vous gardez l'ancien hébergement actif durant la propagation DNS."),
      ("Les hébergeurs aident-ils à migrer ?","Beaucoup proposent une migration gratuite ou assistée ; vérifiez l'offre avant de souscrire.")])

# ===== VPN =====
add("vpn",slug="comment-choisir-son-vpn",aff=["nordvpn","surfshark"],
 title="Comment choisir son VPN en 2027 ?",
 desc="Comment choisir un VPN en 2027 : vitesse, confidentialité, serveurs, streaming, prix. Les critères clairs pour choisir le bon VPN selon vos usages.",
 h1="Comment choisir son VPN ?",
 lead="Tous les VPN ne se valent pas. Le bon choix dépend de vos usages : confidentialité, streaming, voyage ou téléchargement.",
 body=H2("criteres","Les critères qui comptent")
  +UL(["<strong>Politique de confidentialité</strong> (no-log) et juridiction.",
       "<strong>Vitesse</strong> et nombre de serveurs.",
       "<strong>Compatibilité streaming</strong> selon vos besoins.",
       "<strong>Nombre d'appareils</strong> simultanés.",
       "<strong>Prix</strong> réel (engagement, renouvellement)."])
  +H2("usages","Selon vos usages")
  +P("Pour la <strong>confidentialité</strong>, privilégiez une politique no-log sérieuse ; pour le <strong>streaming</strong>, la compatibilité et la vitesse priment.")
  +cta(VERTICALS["vpn"],["nordvpn","surfshark"])
  +H2("eviter","Les pièges")
  +UL(["Les VPN gratuits qui monétisent vos données.","Le prix d'appel sans voir le renouvellement.","Oublier de vérifier la politique de logs."]),
 faq=[("Quel VPN choisir ?","Celui dont la confidentialité, la vitesse et la compatibilité correspondent à vos usages ; comparez sur le prix réel."),
      ("Un VPN ralentit-il la connexion ?","Un peu, mais les bons VPN limitent l'impact ; la vitesse dépend du serveur choisi."),
      ("Faut-il payer pour un bon VPN ?","Les VPN sérieux sont généralement payants ; les gratuits présentent souvent des limites ou des risques.")])

add("vpn",slug="pourquoi-utiliser-un-vpn",aff=["nordvpn","cyberghost"],
 title="Pourquoi utiliser un VPN en 2027 ?",
 desc="Pourquoi utiliser un VPN en 2027 : confidentialité, Wi-Fi public, voyage, streaming. Le guide clair sur les usages concrets d'un VPN.",
 h1="Pourquoi utiliser un VPN ?",
 lead="Un VPN chiffre votre connexion et masque votre adresse IP. Voici les usages concrets où il fait vraiment la différence.",
 body=H2("usages","Les usages concrets")
  +UL(["<strong>Wi-Fi public</strong> : sécuriser sa connexion dans un lieu partagé.",
       "<strong>Confidentialité</strong> : masquer son IP et chiffrer son trafic.",
       "<strong>Voyage</strong> : accéder à ses services habituels à l'étranger.",
       "<strong>Streaming</strong> : selon les catalogues et vos abonnements."])
  +H2("limites","Ce qu'un VPN ne fait pas")
  +P("Un VPN n'est pas un antivirus et ne vous rend pas totalement anonyme. C'est un outil de <strong>confidentialité et de sécurité réseau</strong>, pas une protection absolue.")
  +cta(VERTICALS["vpn"],["nordvpn","cyberghost"])
  +P("Voir le <a href=\"/comparatifs/meilleur-vpn.html\">comparatif des VPN</a>."),
 faq=[("À quoi sert un VPN ?","À chiffrer votre connexion et masquer votre IP : utile sur Wi-Fi public, pour la confidentialité, en voyage et pour certains usages de streaming."),
      ("Un VPN rend-il anonyme ?","Il améliore la confidentialité mais ne garantit pas l'anonymat total ; d'autres traces subsistent."),
      ("Un VPN protège-t-il des virus ?","Non : un VPN sécurise la connexion, mais ne remplace pas un antivirus.")])

add("vpn",slug="vpn-gratuit-ou-payant-que-choisir",aff=["surfshark","protonvpn"],
 title="VPN gratuit ou payant : que choisir en 2027 ?",
 desc="VPN gratuit ou payant en 2027 : limites des gratuits, avantages des payants, risques. Le guide pour choisir sans compromettre sa confidentialité.",
 h1="VPN gratuit ou payant : que choisir ?",
 lead="Les VPN gratuits sont tentants, mais ils ont un coût caché. Voici comment arbitrer selon vos usages.",
 body=H2("gratuit","Les limites du gratuit")
  +UL(["Débit et <strong>données limités</strong>.","Peu de serveurs.","Certains <strong>monétisent les données</strong> : prudence."])
  +H2("payant","Ce qu'apporte le payant")
  +UL(["<strong>Vitesse</strong> et serveurs nombreux.","Politique de <strong>confidentialité</strong> plus sérieuse.","Compatibilité <strong>streaming</strong> et support."])
  +cta(VERTICALS["vpn"],["surfshark","protonvpn"])
  +P("Certains acteurs sérieux proposent une offre gratuite limitée mais fiable ; voir le <a href=\"/comparatifs/vpn-gratuit.html\">comparatif VPN gratuit</a>."),
 faq=[("Un VPN gratuit est-il sûr ?","Certains le sont, d'autres monétisent les données. Vérifiez la réputation et la politique de logs."),
      ("Pourquoi payer un VPN ?","Pour la vitesse, le nombre de serveurs, la confidentialité et la compatibilité streaming."),
      ("Existe-t-il un bon VPN gratuit ?","Quelques acteurs sérieux offrent une version gratuite limitée ; les usages intensifs nécessitent une offre payante.")])

add("vpn",slug="vpn-pour-le-streaming-comment-ca-marche",aff=["nordvpn","surfshark"],
 title="VPN pour le streaming : comment ça marche en 2027 ?",
 desc="VPN pour le streaming en 2027 : fonctionnement, catalogues, vitesse, légalité. Le guide pour comprendre l'usage d'un VPN avec les plateformes.",
 h1="VPN pour le streaming : comment ça marche ?",
 lead="Beaucoup utilisent un VPN avec les plateformes de streaming. Voici ce qu'il faut comprendre, et les limites.",
 body=H2("principe","Le principe")
  +P("Un VPN modifie votre point de connexion apparent. Selon vos <strong>abonnements</strong> et les conditions des plateformes, cela peut changer le catalogue accessible.")
  +H2("criteres","Ce qui compte pour le streaming")
  +UL(["<strong>Vitesse</strong> élevée pour la HD/4K.","Serveurs <strong>nombreux</strong> et stables.","Compatibilité avec vos <strong>appareils</strong>."])
  +cta(VERTICALS["vpn"],["nordvpn","surfshark"])
  +P("Respectez toujours les conditions d'utilisation de vos services. Voir le <a href=\"/comparatifs/vpn-streaming.html\">comparatif VPN streaming</a>."),
 faq=[("Un VPN fonctionne-t-il avec le streaming ?","Cela dépend de la plateforme et de vos abonnements ; la vitesse et la stabilité des serveurs sont déterminantes."),
      ("Quel VPN pour le streaming ?","Un VPN rapide, avec de nombreux serveurs et une bonne compatibilité appareils."),
      ("Est-ce légal ?","Utiliser un VPN est légal ; respectez les conditions d'utilisation des services auxquels vous accédez.")])

add("vpn",slug="installer-un-vpn-guide-debutant",aff=["nordvpn","cyberghost"],
 title="Installer un VPN : le guide débutant 2027",
 desc="Installer un VPN en 2027 : étapes, appareils, configuration, premiers réglages. Le guide pas à pas pour démarrer avec un VPN sans difficulté.",
 h1="Installer un VPN : le guide débutant",
 lead="Mettre en place un VPN prend quelques minutes. Voici les étapes, du choix de l'offre aux premiers réglages.",
 body=H2("etapes","Les étapes")
  +OL(["Choisir un VPN adapté à vos usages.",
       "Créer le compte et installer l'<strong>application</strong>.",
       "Se connecter à un <strong>serveur</strong>.",
       "Activer les options utiles (démarrage auto, kill switch)."])
  +H2("reglages","Les bons réglages de départ")
  +UL(["<strong>Kill switch</strong> pour couper le trafic si le VPN tombe.","Démarrage <strong>automatique</strong>.","Choix d'un serveur proche pour la vitesse."])
  +cta(VERTICALS["vpn"],["nordvpn","cyberghost"])
  +P("Voir le <a href=\"/comparatifs/meilleur-vpn.html\">comparatif des VPN</a> pour choisir."),
 faq=[("Comment installer un VPN ?","Choisissez une offre, installez l'application, connectez-vous à un serveur et activez les options utiles."),
      ("Un VPN se configure-t-il sur mobile ?","Oui, via l'application dédiée ; l'installation est similaire à celle sur ordinateur."),
      ("C'est quoi le kill switch ?","Une option qui coupe votre connexion si le VPN se déconnecte, pour éviter toute fuite de données.")])

add("vpn",slug="vpn-et-confidentialite-ce-qu-il-faut-savoir",aff=["protonvpn","nordvpn"],
 title="VPN et confidentialité : ce qu'il faut savoir en 2027",
 desc="VPN et confidentialité en 2027 : politique no-log, juridiction, limites. Le guide pour comprendre ce qu'un VPN protège vraiment.",
 h1="VPN et confidentialité : ce qu'il faut savoir",
 lead="Un VPN améliore la confidentialité, mais pas n'importe lequel ni sans limites. Voici les points à vérifier.",
 body=H2("nolog","La politique no-log")
  +P("Une <strong>politique no-log</strong> signifie que le fournisseur n'enregistre pas votre activité. Sa crédibilité dépend de la transparence et parfois d'audits indépendants.")
  +H2("juridiction","La juridiction")
  +P("Le <strong>pays du fournisseur</strong> peut influencer les obligations légales de conservation. C'est un critère souvent négligé.")
  +cta(VERTICALS["vpn"],["protonvpn","nordvpn"])
  +H2("limites","Les limites")
  +P("Un VPN ne vous rend pas invisible : cookies, comptes connectés et autres traces subsistent."),
 faq=[("C'est quoi une politique no-log ?","L'engagement du fournisseur à ne pas enregistrer votre activité ; sa crédibilité tient à la transparence et aux audits."),
      ("La juridiction du VPN compte-t-elle ?","Oui, le pays du fournisseur peut influencer les obligations légales ; c'est un critère à regarder."),
      ("Un VPN garantit-il l'anonymat ?","Non : il améliore la confidentialité, mais d'autres traces (cookies, comptes) subsistent.")])

# ===== BANQUE PRO =====
add("banque-pro",slug="comment-choisir-sa-banque-pro",aff=["qonto","shine"],
 title="Comment choisir sa banque pro en 2027 ?",
 desc="Comment choisir une banque pro en 2027 : frais, services, dépôt de capital, comptabilité. Les critères clairs pour le compte pro d'une entreprise ou d'un indépendant.",
 h1="Comment choisir sa banque pro ?",
 lead="Néobanques pro et banques traditionnelles n'offrent pas les mêmes services. Le bon choix dépend de votre statut et de vos besoins.",
 body=H2("criteres","Les critères qui comptent")
  +UL(["<strong>Frais</strong> mensuels et par opération.",
       "<strong>Services</strong> : cartes, encaissement, facturation.",
       "<strong>Dépôt de capital</strong> si vous créez une société.",
       "Intégrations <strong>comptables</strong>.",
       "Qualité du <strong>support</strong>."])
  +H2("profils","Selon votre statut")
  +P("Un <strong>auto-entrepreneur</strong> cherche surtout un compte simple et peu coûteux ; une <strong>société</strong> a besoin du dépôt de capital et d'outils de gestion.")
  +cta(VERTICALS["banque-pro"],["qonto","shine"])
  +H2("eviter","Les pièges")
  +UL(["Payer des services inutiles.","Négliger les frais par opération.","Oublier les intégrations comptables."]),
 faq=[("Quelle banque pro choisir ?","Celle dont les frais et services correspondent à votre statut : compte simple pour un indépendant, outils complets pour une société."),
      ("Une néobanque pro suffit-elle ?","Souvent oui pour un indépendant ou une TPE ; vérifiez le dépôt de capital si vous créez une société."),
      ("Quels frais pour un compte pro ?","Un abonnement mensuel et parfois des frais par opération ; comparez selon votre usage réel.")])

add("banque-pro",slug="compte-pro-obligatoire-pour-qui",aff=["shine","qonto"],
 title="Compte pro obligatoire : pour qui en 2027 ?",
 desc="Compte pro obligatoire en 2027 : qui doit en ouvrir un, auto-entrepreneur, société, seuils. Le guide clair sur l'obligation de compte professionnel.",
 h1="Compte pro obligatoire : pour qui ?",
 lead="Tout le monde n'est pas tenu d'ouvrir un compte pro. Voici ce que prévoit la règle, selon votre statut.",
 body=H2("societes","Les sociétés")
  +P("Les <strong>sociétés</strong> (SARL, SAS…) doivent disposer d'un compte dédié, notamment pour le <strong>dépôt du capital</strong> à la création.")
  +H2("micro","Les auto-entrepreneurs")
  +P("Un auto-entrepreneur doit avoir un <strong>compte dédié à l'activité</strong> au-delà d'un certain chiffre d'affaires sur deux années consécutives ; ce n'est pas forcément un compte « pro » tarifé.")
  +cta(VERTICALS["banque-pro"],["shine","qonto"])
  +P("Vérifiez la règle à jour selon votre situation ; voir aussi notre <a href=\"/comparatifs/banque-pro-en-ligne.html\">comparatif des banques pro</a>."),
 faq=[("Un auto-entrepreneur doit-il un compte pro ?","Un compte dédié à l'activité est requis au-delà d'un seuil de chiffre d'affaires ; il n'a pas à être un compte pro tarifé."),
      ("Une société doit-elle un compte pro ?","Oui, notamment pour le dépôt de capital à la création et la gestion dédiée."),
      ("Compte dédié et compte pro, est-ce pareil ?","Non : un compte dédié peut être un compte courant distinct ; le compte pro offre des services spécifiques souvent payants.")])

add("banque-pro",slug="neobanque-pro-vs-banque-traditionnelle",aff=["qonto","finom"],
 title="Néobanque pro ou banque traditionnelle : que choisir en 2027 ?",
 desc="Néobanque pro vs banque traditionnelle en 2027 : frais, services, financement, dépôt de capital. Le guide pour choisir selon les besoins de son entreprise.",
 h1="Néobanque pro ou banque traditionnelle ?",
 lead="Les néobanques pro séduisent par leur simplicité et leurs tarifs, mais les banques traditionnelles gardent des atouts. Voici comment arbitrer.",
 body=H2("neo","Les néobanques pro")
  +UL(["<strong>Tarifs</strong> souvent plus clairs et bas.","Ouverture et gestion <strong>100 % en ligne</strong>.","Outils de <strong>facturation et comptabilité</strong> intégrés."])
  +H2("trad","Les banques traditionnelles")
  +UL(["<strong>Financement</strong> et découvert plus accessibles.","Interlocuteur <strong>physique</strong>.","Gamme de services étendue."])
  +cta(VERTICALS["banque-pro"],["qonto","finom"])
  +P("Beaucoup d'entreprises combinent les deux. Voir le <a href=\"/comparatifs/banque-pro-en-ligne.html\">comparatif des banques pro</a>."),
 faq=[("Néobanque pro ou banque classique ?","Néobanque pour les tarifs et la simplicité ; banque classique pour le financement et le conseil physique."),
      ("Peut-on avoir les deux ?","Oui, beaucoup d'entreprises combinent une néobanque pour la gestion et une banque classique pour le crédit."),
      ("Une néobanque pro propose-t-elle des crédits ?","L'offre de financement y est souvent plus limitée qu'en banque traditionnelle.")])

add("banque-pro",slug="ouvrir-un-compte-pro-en-ligne-etapes",aff=["qonto","shine"],
 title="Ouvrir un compte pro en ligne : les étapes en 2027",
 desc="Ouvrir un compte pro en ligne en 2027 : documents, étapes, délais, dépôt de capital. Le guide pas à pas pour ouvrir son compte professionnel.",
 h1="Ouvrir un compte pro en ligne : les étapes",
 lead="Ouvrir un compte pro en ligne est rapide quand on a les bons documents. Voici le déroulé.",
 body=H2("documents","Les documents utiles")
  +UL(["Pièce d'identité.","Justificatif de l'activité (statuts, Kbis ou immatriculation).","Justificatif de domicile selon les cas."])
  +H2("etapes","Les étapes")
  +OL(["Choisir l'offre adaptée à votre statut.",
       "Remplir le dossier en ligne et transmettre les pièces.",
       "Valider l'identité.",
       "Activer le compte et commander la carte."])
  +cta(VERTICALS["banque-pro"],["qonto","shine"])
  +P("Voir le <a href=\"/comparatifs/banque-pro-en-ligne.html\">comparatif des banques pro</a>."),
 faq=[("Quels documents pour ouvrir un compte pro ?","Une pièce d'identité, un justificatif d'activité (statuts, immatriculation) et parfois un justificatif de domicile."),
      ("Combien de temps pour ouvrir un compte pro en ligne ?","Souvent quelques jours, parfois moins, selon la validation du dossier."),
      ("Peut-on déposer son capital en ligne ?","Plusieurs acteurs proposent le dépôt de capital en ligne avec attestation.")])

add("banque-pro",slug="compte-pro-auto-entrepreneur-que-choisir",aff=["shine","finom"],
 title="Quel compte pro pour un auto-entrepreneur en 2027 ?",
 desc="Compte pro pour auto-entrepreneur en 2027 : obligation, frais, services utiles. Le guide pour choisir un compte adapté à la micro-entreprise.",
 h1="Quel compte pro pour un auto-entrepreneur ?",
 lead="En micro-entreprise, on cherche un compte simple, peu coûteux et bien outillé. Voici comment choisir.",
 body=H2("besoin","Le besoin réel")
  +P("Un auto-entrepreneur a besoin d'un <strong>compte dédié</strong> à l'activité, avec des frais contenus et, idéalement, des outils de <strong>facturation</strong>.")
  +H2("criteres","Les critères")
  +UL(["<strong>Frais</strong> mensuels bas.","<strong>Facturation</strong> et suivi intégrés.","Carte et <strong>encaissement</strong> adaptés."])
  +cta(VERTICALS["banque-pro"],["shine","finom"])
  +P("Voir aussi notre guide <a href=\"/guides/tpe-pour-auto-entrepreneur-guide.html\">TPE pour auto-entrepreneur</a>."),
 faq=[("Un auto-entrepreneur a-t-il besoin d'un compte pro ?","Un compte dédié à l'activité est requis au-delà d'un seuil ; une offre simple et peu coûteuse suffit souvent."),
      ("Quel compte pour une micro-entreprise ?","Un compte aux frais bas avec facturation intégrée est généralement le plus adapté."),
      ("Faut-il une offre pro tarifée ?","Pas toujours ; l'essentiel est un compte dédié à l'activité, avec les services utiles.")])

add("banque-pro",slug="frais-compte-pro-comment-les-reduire",aff=["qonto","shine"],
 title="Frais de compte pro : comment les réduire en 2027 ?",
 desc="Frais de compte pro en 2027 : types de frais, comment les comparer et les réduire. Le guide pour payer moins cher son compte professionnel.",
 h1="Frais de compte pro : comment les réduire ?",
 lead="Les frais d'un compte pro peuvent vite s'accumuler. Voici comment les comprendre et les alléger.",
 body=H2("types","Les types de frais")
  +UL(["<strong>Abonnement</strong> mensuel.","Frais <strong>par opération</strong> ou par virement.","Frais de <strong>carte</strong> et d'encaissement.","Frais à l'<strong>international</strong>."])
  +H2("reduire","Comment les réduire")
  +UL(["Choisir la <strong>formule</strong> adaptée à votre volume.","Éviter les options inutiles.","Comparer sur votre <strong>usage réel</strong>."])
  +cta(VERTICALS["banque-pro"],["qonto","shine"])
  +P("Comparez dans notre <a href=\"/comparatifs/banque-pro-en-ligne.html\">comparatif des banques pro</a>."),
 faq=[("Quels frais sur un compte pro ?","Un abonnement, des frais par opération, de carte, d'encaissement et parfois à l'international."),
      ("Comment payer moins cher ?","Choisir la formule adaptée à votre volume et éviter les options inutiles ; comparer sur votre usage réel."),
      ("Les néobanques pro sont-elles moins chères ?","Souvent oui sur l'abonnement, mais vérifiez les frais par opération selon votre activité.")])

# ===== BOURSE (YMYL : mention de risque) =====
add("bourse",slug="comment-choisir-son-courtier-en-bourse",aff=["trade-republic","etoro"],
 title="Comment choisir son courtier en bourse en 2027 ?",
 desc="Comment choisir un courtier en bourse en 2027 : frais, produits, PEA, régulation, interface. Les critères clairs pour investir via le bon courtier.",
 h1="Comment choisir son courtier en bourse ?",
 lead="Frais, produits disponibles et régulation : le choix du courtier a un impact direct sur vos investissements sur le long terme.",
 body=H2("criteres","Les critères qui comptent")
  +UL(["<strong>Frais de courtage</strong> et frais annexes.",
       "<strong>Produits</strong> disponibles (actions, ETF, PEA…).",
       "<strong>Régulation</strong> et sécurité des avoirs.",
       "Qualité de l'<strong>interface</strong> et de l'app.",
       "Fiscalité : enveloppe <strong>PEA</strong> ou compte-titres."])
  +H2("profils","Selon votre profil")
  +P("Un <strong>débutant</strong> privilégiera des frais bas et une interface simple ; un profil plus actif regardera l'étendue des produits.")
  +cta(VERTICALS["bourse"],["trade-republic","etoro"])
  +H2("eviter","Les pièges")
  +UL(["Négliger les frais annexes (change, inactivité).","Choisir un acteur mal régulé.","Oublier l'enveloppe fiscale adaptée."]),
 faq=[("Quel courtier en bourse choisir ?","Celui dont les frais, les produits et la régulation correspondent à votre profil ; comparez le coût réel sur vos opérations."),
      ("PEA ou compte-titres ?","Le PEA offre un avantage fiscal après quelques années sur les actions européennes ; le compte-titres est plus souple."),
      ("Les frais de courtage sont-ils importants ?","Oui, ils pèsent sur la performance nette dans la durée ; comparez-les selon votre fréquence d'opérations.")])

add("bourse",slug="pea-ou-compte-titres-que-choisir",aff=["trade-republic","xtb"],
 title="PEA ou compte-titres : que choisir en 2027 ?",
 desc="PEA ou compte-titres en 2027 : fiscalité, plafonds, produits éligibles, souplesse. Le guide pour choisir la bonne enveloppe d'investissement.",
 h1="PEA ou compte-titres : que choisir ?",
 lead="Ces deux enveloppes n'ont pas la même fiscalité ni les mêmes contraintes. Le bon choix dépend de votre horizon et de vos supports.",
 body=H2("pea","Le PEA")
  +UL(["<strong>Avantage fiscal</strong> sur les gains après une durée de détention.",
       "Limité aux <strong>actions européennes</strong> et certains fonds éligibles.",
       "Un <strong>plafond</strong> de versement."])
  +H2("cto","Le compte-titres")
  +UL(["<strong>Aucune limite</strong> de supports (actions monde, ETF…).",
       "Pas de plafond.",
       "Fiscalité des plus-values sans avantage spécifique."])
  +cta(VERTICALS["bourse"],["trade-republic","xtb"])
  +P("Beaucoup d'investisseurs combinent les deux selon leurs objectifs."),
 faq=[("PEA ou compte-titres ?","Le PEA pour l'avantage fiscal sur les actions européennes à long terme ; le compte-titres pour la souplesse et l'accès mondial."),
      ("Peut-on avoir les deux ?","Oui, les deux enveloppes sont complémentaires selon vos supports et votre horizon."),
      ("Le PEA a-t-il un plafond ?","Oui, il existe un plafond de versement ; le compte-titres n'en a pas.")])

add("bourse",slug="etf-comment-ca-marche",aff=["trade-republic","trading-212"],
 title="ETF : comment ça marche en 2027 ?",
 desc="ETF en 2027 : définition, fonctionnement, frais, diversification. Le guide clair pour comprendre les trackers et leur place dans un portefeuille.",
 h1="ETF : comment ça marche ?",
 lead="Les ETF (trackers) sont devenus un outil central pour investir simplement et à moindres frais. Voici le principe.",
 body=H2("definition","Ce qu'est un ETF")
  +P("Un <strong>ETF</strong> (ou tracker) réplique la performance d'un indice (par exemple un panier d'actions). Il permet de s'exposer à de nombreuses valeurs d'un coup.")
  +H2("avantages","Pourquoi ils séduisent")
  +UL(["<strong>Diversification</strong> immédiate.","<strong>Frais</strong> généralement bas.","Simplicité d'accès."])
  +cta(VERTICALS["bourse"],["trade-republic","trading-212"])
  +H2("points","Points d'attention")
  +P("Un ETF suit son indice à la hausse comme à la baisse : la <strong>diversification réduit certains risques</strong>, pas le risque de marché."),
 faq=[("C'est quoi un ETF ?","Un fonds coté qui réplique un indice et permet de s'exposer à de nombreuses valeurs en une seule ligne."),
      ("Les ETF sont-ils risqués ?","Ils suivent leur indice à la hausse comme à la baisse ; la diversification réduit certains risques, pas le risque de marché."),
      ("Les ETF ont-ils des frais ?","Oui, des frais de gestion généralement bas, à comparer d'un produit à l'autre.")])

add("bourse",slug="investir-en-bourse-quand-on-debute",aff=["trade-republic","etoro"],
 title="Investir en bourse quand on débute : par où commencer en 2027 ?",
 desc="Débuter en bourse en 2027 : principes, horizon, diversification, erreurs à éviter. Le guide pour commencer à investir prudemment.",
 h1="Investir en bourse quand on débute",
 lead="Commencer en bourse demande méthode et patience plus que des coups de chance. Voici les bases pour débuter sereinement.",
 body=H2("bases","Les principes de base")
  +UL(["Investir une somme que l'on peut <strong>immobiliser</strong>.",
       "Raisonner sur le <strong>long terme</strong>.",
       "<strong>Diversifier</strong> plutôt que miser sur une seule valeur.",
       "Comprendre ce dans quoi on investit."])
  +H2("etapes","Les premières étapes")
  +OL(["Définir son objectif et son horizon.",
       "Choisir une enveloppe (PEA, compte-titres).",
       "Choisir un courtier adapté.",
       "Commencer progressivement."])
  +cta(VERTICALS["bourse"],["trade-republic","etoro"])
  +H2("eviter","Les erreurs fréquentes")
  +UL(["Investir un argent dont on a besoin à court terme.","Réagir à la panique.","Tout miser sur une seule valeur."]),
 faq=[("Comment débuter en bourse ?","Définir son horizon, choisir une enveloppe et un courtier adaptés, diversifier et investir progressivement sur le long terme."),
      ("Combien faut-il pour commencer ?","On peut débuter avec de petits montants ; l'essentiel est de n'investir que ce que l'on peut immobiliser."),
      ("La bourse est-elle risquée ?","Oui, il existe un risque de perte en capital ; la diversification et le long terme aident à le maîtriser.")])

add("bourse",slug="frais-de-courtage-comment-les-comparer",aff=["trade-republic","degiro"],
 title="Frais de courtage : comment les comparer en 2027 ?",
 desc="Frais de courtage en 2027 : types de frais, impact sur la performance, comment comparer. Le guide pour choisir un courtier au meilleur coût.",
 h1="Frais de courtage : comment les comparer ?",
 lead="Les frais grignotent la performance dans la durée. Savoir les comparer est essentiel pour choisir son courtier.",
 body=H2("types","Les types de frais")
  +UL(["<strong>Commission</strong> par ordre.","Frais de <strong>change</strong> pour les valeurs étrangères.","Frais de <strong>tenue de compte</strong> ou d'inactivité.","Frais sur les <strong>dividendes</strong> selon les cas."])
  +H2("comparer","Comment comparer")
  +P("Rapportez les frais à votre <strong>fréquence d'opérations</strong> et à vos montants. Un courtier bon marché pour un profil passif peut être cher pour un profil actif, et inversement.")
  +cta(VERTICALS["bourse"],["trade-republic","degiro"])
  +P("Voir le <a href=\"/comparatifs/meilleur-courtier-bourse.html\">comparatif des courtiers</a>."),
 faq=[("Quels frais chez un courtier ?","Une commission par ordre, des frais de change, parfois de tenue de compte ou d'inactivité, et sur certains dividendes."),
      ("Les frais de courtage sont-ils importants ?","Oui, ils pèsent sur la performance nette dans la durée ; comparez-les selon votre profil."),
      ("Comment comparer deux courtiers ?","Rapportez leurs frais à votre fréquence d'opérations et à vos montants réels.")])

add("bourse",slug="ordre-de-bourse-les-differents-types",aff=["trade-republic","xtb"],
 title="Les types d'ordres de bourse en 2027 : le guide",
 desc="Types d'ordres de bourse en 2027 : au marché, à cours limité, stop, à seuil. Le guide pour comprendre comment passer ses ordres.",
 h1="Les types d'ordres de bourse",
 lead="Passer un ordre ne se résume pas à « acheter » ou « vendre ». Le type d'ordre change la façon dont la transaction s'exécute.",
 body=H2("types","Les principaux ordres")
  +UL(["<strong>Au marché</strong> : exécution immédiate au meilleur prix disponible.",
       "<strong>À cours limité</strong> : un prix maximum à l'achat (ou minimum à la vente).",
       "<strong>À seuil de déclenchement (stop)</strong> : se déclenche à un cours donné.",
       "<strong>À plage de déclenchement</strong> : un stop encadré par une limite."])
  +H2("usage","Quand les utiliser")
  +P("L'ordre <strong>au marché</strong> privilégie la rapidité ; l'ordre <strong>à cours limité</strong> contrôle le prix ; les ordres <strong>stop</strong> aident à encadrer les pertes ou sécuriser des gains.")
  +cta(VERTICALS["bourse"],["trade-republic","xtb"])
  +P("Voir aussi notre guide <a href=\"/guides/ordre-limite-crypto-comment-ca-marche.html\">ordre à cours limité</a>."),
 faq=[("Quels sont les types d'ordres de bourse ?","Au marché, à cours limité, à seuil de déclenchement (stop) et à plage de déclenchement."),
      ("Ordre au marché ou à cours limité ?","Au marché pour la rapidité ; à cours limité pour contrôler le prix d'exécution."),
      ("À quoi sert un ordre stop ?","À déclencher une vente (ou un achat) à un cours défini, pour encadrer une perte ou protéger un gain.")])

# ===== BATCH 2 (2027) =====
# --- Hébergement ---
add("hebergement",slug="hebergement-pour-site-e-commerce",aff=["hostinger","o2switch"],
 title="Quel hébergement pour un site e-commerce en 2027 ?",
 desc="Hébergement e-commerce en 2027 : ressources, vitesse, sécurité des paiements, pics de trafic. Le guide pour héberger une boutique en ligne.",
 h1="Quel hébergement pour un site e-commerce ?",
 lead="Une boutique en ligne a des exigences propres : vitesse, disponibilité et sécurité des transactions ne sont pas négociables.",
 body=H2("besoins","Les besoins spécifiques d'une boutique")
  +UL(["<strong>Vitesse</strong> : une page lente fait chuter les conversions.",
       "<strong>Disponibilité</strong> pour absorber les pics (soldes, promotions).",
       "<strong>SSL</strong> et sécurité des paiements.",
       "<strong>Sauvegardes</strong> régulières du catalogue et des commandes."])
  +cta(VERTICALS["hebergement"],["hostinger","o2switch"])
  +H2("type","Mutualisé, VPS ou cloud ?")
  +P("Un petit catalogue peut démarrer sur un mutualisé performant ; dès que le trafic grimpe, un VPS ou une offre cloud évolutive sécurise les ventes."),
 faq=[("Quel hébergement pour une boutique en ligne ?","Une offre rapide avec SSL et sauvegardes ; VPS ou cloud dès que le trafic et le catalogue grandissent."),
      ("Le mutualisé suffit-il pour vendre en ligne ?","Pour un petit catalogue oui, à condition d'une bonne vitesse ; au-delà, mieux vaut des ressources dédiées."),
      ("Pourquoi la vitesse compte en e-commerce ?","Chaque seconde de chargement supplémentaire réduit le taux de conversion.")])

add("hebergement",slug="hebergement-cloud-vs-serveur-dedie",aff=["ovhcloud","infomaniak"],
 title="Hébergement cloud ou serveur dédié : que choisir en 2027 ?",
 desc="Cloud vs serveur dédié en 2027 : différences, évolutivité, coût, pour qui. Le guide pour choisir entre hébergement cloud et dédié.",
 h1="Hébergement cloud ou serveur dédié ?",
 lead="Les deux offrent des ressources de haut niveau, mais leur logique diffère : élasticité d'un côté, puissance brute dédiée de l'autre.",
 body=H2("cloud","Le cloud")
  +UL(["Ressources <strong>évolutives</strong> à la demande.","Facturation souvent à l'usage.","Idéal pour un trafic variable."])
  +H2("dedie","Le serveur dédié")
  +UL(["Une machine <strong>entièrement dédiée</strong>.","Performances maximales et stables.","Gestion plus technique."])
  +cta(VERTICALS["hebergement"],["ovhcloud","infomaniak"]),
 faq=[("Cloud ou dédié ?","Cloud pour l'élasticité et un trafic variable ; dédié pour une charge lourde et stable."),
      ("Le cloud est-il moins cher ?","Il peut l'être à faible charge grâce à la facturation à l'usage, mais le coût grimpe avec l'utilisation."),
      ("Faut-il des compétences techniques ?","Le dédié en demande davantage ; certaines offres cloud sont managées.")])

add("hebergement",slug="sauvegarde-site-web-bonnes-pratiques",aff=["infomaniak","o2switch"],
 title="Sauvegarde de site web : les bonnes pratiques en 2027",
 desc="Sauvegarde de site web en 2027 : fréquence, automatisation, restauration, 3-2-1. Le guide pour ne jamais perdre son site.",
 h1="Sauvegarde de site web : les bonnes pratiques",
 lead="Une sauvegarde n'a de valeur que si elle est récente et restaurable. Voici comment s'organiser sereinement.",
 body=H2("regles","Les règles de base")
  +UL(["<strong>Automatiser</strong> les sauvegardes plutôt que de compter sur sa mémoire.",
       "Conserver <strong>plusieurs versions</strong> dans le temps.",
       "Tester régulièrement la <strong>restauration</strong>.",
       "Suivre le principe <strong>3-2-1</strong> : trois copies, deux supports, une hors site."])
  +cta(VERTICALS["hebergement"],["infomaniak","o2switch"]),
 faq=[("À quelle fréquence sauvegarder un site ?","Quotidiennement pour un site actif ; a minima avant chaque mise à jour importante."),
      ("La sauvegarde de l'hébergeur suffit-elle ?","C'est un bon socle, mais une copie externe indépendante ajoute une sécurité."),
      ("Qu'est-ce que la règle 3-2-1 ?","Trois copies des données, sur deux types de supports, dont une conservée hors site.")])

add("hebergement",slug="temps-de-chargement-comment-ameliorer",aff=["hostinger","ovhcloud"],
 title="Temps de chargement : comment l'améliorer en 2027 ?",
 desc="Vitesse d'un site web en 2027 : hébergement, cache, images, CDN. Le guide pour accélérer le chargement de vos pages.",
 h1="Temps de chargement : comment l'améliorer ?",
 lead="La vitesse influence l'expérience, le référencement et les conversions. Plusieurs leviers se cumulent.",
 body=H2("leviers","Les leviers principaux")
  +UL(["Un <strong>hébergement performant</strong> (SSD, ressources suffisantes).",
       "Le <strong>cache</strong> serveur et navigateur.",
       "Des <strong>images optimisées</strong> et au bon format.",
       "Un <strong>CDN</strong> pour rapprocher les contenus des visiteurs."])
  +cta(VERTICALS["hebergement"],["hostinger","ovhcloud"]),
 faq=[("Comment accélérer un site web ?","Un bon hébergement, du cache, des images optimisées et éventuellement un CDN."),
      ("L'hébergement influence-t-il la vitesse ?","Oui, c'est le socle : des ressources insuffisantes brident tout le reste."),
      ("Qu'est-ce qu'un CDN ?","Un réseau de serveurs qui sert les contenus depuis un point proche du visiteur, réduisant la latence.")])

add("hebergement",slug="hebergement-email-professionnel",aff=["infomaniak","ionos"],
 title="Hébergement d'e-mail professionnel : comment choisir en 2027 ?",
 desc="E-mail professionnel en 2027 : adresse au nom de domaine, fiabilité, antispam, stockage. Le guide pour choisir une messagerie pro.",
 h1="Hébergement d'e-mail professionnel : comment choisir ?",
 lead="Une adresse à votre nom de domaine renforce la crédibilité. Encore faut-il une messagerie fiable et bien protégée.",
 body=H2("criteres","Les critères")
  +UL(["Adresse au <strong>nom de domaine</strong> (vous@votreentreprise.fr).",
       "<strong>Fiabilité</strong> et bon taux de délivrabilité.",
       "<strong>Antispam</strong> et sécurité.",
       "<strong>Stockage</strong> et outils collaboratifs."])
  +cta(VERTICALS["hebergement"],["infomaniak","ionos"]),
 faq=[("Pourquoi une adresse au nom de domaine ?","Elle inspire plus de confiance qu'une adresse générique et valorise la marque."),
      ("La messagerie est-elle incluse avec l'hébergement ?","Souvent oui pour quelques adresses ; les offres dédiées apportent plus de stockage et d'outils."),
      ("Comment limiter le spam ?","Choisir une messagerie avec un bon antispam et configurer correctement les enregistrements du domaine.")])

add("hebergement",slug="nom-de-domaine-comment-le-proteger",aff=["ionos","ovhcloud"],
 title="Nom de domaine : comment le protéger en 2027 ?",
 desc="Protéger son nom de domaine en 2027 : renouvellement, verrouillage, confidentialité, extensions. Le guide pour sécuriser son domaine.",
 h1="Nom de domaine : comment le protéger ?",
 lead="Perdre son nom de domaine, c'est perdre son identité en ligne. Quelques réflexes évitent les mauvaises surprises.",
 body=H2("reflexes","Les bons réflexes")
  +UL(["Activer le <strong>renouvellement automatique</strong>.",
       "Verrouiller le domaine contre les <strong>transferts non autorisés</strong>.",
       "Protéger ses <strong>coordonnées</strong> (confidentialité WHOIS).",
       "Réserver les <strong>extensions clés</strong> de sa marque."])
  +cta(VERTICALS["hebergement"],["ionos","ovhcloud"]),
 faq=[("Comment éviter de perdre son domaine ?","Activer le renouvellement automatique et surveiller les dates d'expiration."),
      ("Faut-il réserver plusieurs extensions ?","Pour une marque, réserver les extensions principales limite le cybersquatting."),
      ("Qu'est-ce que le verrouillage de domaine ?","Une option qui empêche tout transfert du domaine sans autorisation explicite.")])

# --- VPN ---
add("vpn",slug="vpn-pour-teletravail-comment-choisir",aff=["nordvpn","protonvpn"],
 title="VPN pour le télétravail : comment choisir en 2027 ?",
 desc="VPN et télétravail en 2027 : sécurité des connexions, Wi-Fi public, accès distant. Le guide pour travailler à distance en sécurité.",
 h1="VPN pour le télétravail : comment choisir ?",
 lead="Travailler hors du bureau expose à des réseaux moins sûrs. Un VPN chiffre la connexion et protège les données professionnelles.",
 body=H2("pourquoi","Pourquoi un VPN en télétravail")
  +UL(["Chiffrer la connexion sur un <strong>Wi-Fi public</strong>.",
       "Protéger les <strong>données sensibles</strong> de l'entreprise.",
       "Sécuriser l'accès aux <strong>outils internes</strong>."])
  +cta(VERTICALS["vpn"],["nordvpn","protonvpn"]),
 faq=[("Pourquoi un VPN en télétravail ?","Pour chiffrer la connexion, surtout sur un réseau public, et protéger les données de l'entreprise."),
      ("Un VPN grand public suffit-il ?","Pour un indépendant, souvent oui ; une entreprise peut préférer une solution dédiée."),
      ("Le VPN ralentit-il la connexion ?","Un bon fournisseur limite l'impact ; choisir un serveur proche aide.")])

add("vpn",slug="vpn-sur-wifi-public-est-ce-utile",aff=["surfshark","nordvpn"],
 title="VPN sur Wi-Fi public : est-ce vraiment utile en 2027 ?",
 desc="VPN et Wi-Fi public en 2027 : risques, chiffrement, bonnes pratiques. Le guide pour se connecter en sécurité en déplacement.",
 h1="VPN sur Wi-Fi public : est-ce utile ?",
 lead="Gares, aéroports, cafés : les réseaux ouverts sont pratiques mais rarement sûrs. Le VPN apporte une couche de protection.",
 body=H2("risques","Les risques du Wi-Fi public")
  +UL(["Interception possible des données non chiffrées.","Faux points d'accès imitant un réseau légitime.","Suivi de l'activité sur le réseau."])
  +H2("apport","Ce qu'apporte le VPN")
  +P("Le VPN <strong>chiffre</strong> votre trafic : même sur un réseau ouvert, vos échanges restent illisibles pour un tiers.")
  +cta(VERTICALS["vpn"],["surfshark","nordvpn"]),
 faq=[("Le Wi-Fi public est-il dangereux ?","Il peut l'être : les données non chiffrées peuvent être interceptées."),
      ("Le VPN protège-t-il totalement ?","Il chiffre le trafic, ce qui réduit fortement le risque, sans dispenser des bons réflexes."),
      ("Faut-il un VPN même pour consulter ses mails ?","Sur un réseau public, oui, c'est une précaution simple et efficace.")])

add("vpn",slug="vpn-combien-d-appareils-couvrir",aff=["surfshark","cyberghost"],
 title="VPN : combien d'appareils peut-on couvrir en 2027 ?",
 desc="Connexions simultanées d'un VPN en 2027 : nombre d'appareils, partage familial, routeur. Le guide pour couvrir tous vos écrans.",
 h1="VPN : combien d'appareils peut-on couvrir ?",
 lead="Smartphone, ordinateur, tablette, TV : le nombre de connexions simultanées autorisées varie selon les fournisseurs.",
 body=H2("simultane","Les connexions simultanées")
  +P("La plupart des VPN autorisent plusieurs connexions en même temps ; certains sont <strong>illimités</strong>, ce qui est utile pour une famille ou plusieurs écrans.")
  +H2("routeur","L'option routeur")
  +P("Installer le VPN sur le <strong>routeur</strong> protège tous les appareils du foyer et ne compte souvent que pour une connexion.")
  +cta(VERTICALS["vpn"],["surfshark","cyberghost"]),
 faq=[("Combien d'appareils avec un VPN ?","Cela dépend du fournisseur ; certains autorisent un nombre illimité de connexions simultanées."),
      ("Peut-on partager un VPN en famille ?","Oui, dans la limite des connexions autorisées, ou via le routeur."),
      ("Le VPN sur routeur, comment ça marche ?","Il protège tout le réseau domestique et ne compte généralement que pour une connexion.")])

add("vpn",slug="vpn-et-jeux-video-faut-il-en-utiliser",aff=["nordvpn","surfshark"],
 title="VPN et jeux vidéo : faut-il en utiliser un en 2027 ?",
 desc="VPN et gaming en 2027 : latence, protection anti-DDoS, accès régional. Le guide pour savoir si un VPN est utile en jeu.",
 h1="VPN et jeux vidéo : faut-il en utiliser un ?",
 lead="En jeu, la priorité est la stabilité. Un VPN peut aider dans certains cas précis, à condition de bien le configurer.",
 body=H2("utile","Quand c'est utile")
  +UL(["Se protéger de certaines attaques <strong>DDoS</strong> en multijoueur.",
       "Accéder à des serveurs ou contenus d'une <strong>autre région</strong>.",
       "Sécuriser la connexion sur un réseau partagé."])
  +H2("latence","La question de la latence")
  +P("Un serveur <strong>proche</strong> limite l'impact sur le ping ; un serveur lointain peut au contraire dégrader l'expérience.")
  +cta(VERTICALS["vpn"],["nordvpn","surfshark"]),
 faq=[("Un VPN est-il utile pour jouer ?","Dans certains cas (anti-DDoS, accès régional) ; pour la pure performance, un serveur proche est essentiel."),
      ("Le VPN augmente-t-il le ping ?","Il peut l'augmenter ; choisir un serveur proche limite l'effet."),
      ("Peut-on jouer sur des serveurs étrangers avec un VPN ?","Oui, le VPN permet d'apparaître dans une autre région.")])

add("vpn",slug="vpn-sur-smart-tv-comment-installer",aff=["surfshark","nordvpn"],
 title="VPN sur Smart TV : comment l'installer en 2027 ?",
 desc="VPN sur Smart TV en 2027 : application dédiée, routeur, partage de connexion. Le guide pour protéger et débloquer votre téléviseur.",
 h1="VPN sur Smart TV : comment l'installer ?",
 lead="Toutes les TV ne gèrent pas une application VPN native. Plusieurs méthodes existent selon votre matériel.",
 body=H2("methodes","Les méthodes possibles")
  +UL(["Installer l'<strong>application VPN</strong> si la TV la prend en charge.",
       "Passer par le <strong>routeur</strong> pour couvrir toute la maison.",
       "Utiliser un boîtier compatible (box de streaming)."])
  +cta(VERTICALS["vpn"],["surfshark","nordvpn"]),
 faq=[("Peut-on mettre un VPN sur une Smart TV ?","Oui, via une application compatible, le routeur ou un boîtier de streaming."),
      ("Quelle méthode est la plus simple ?","L'application native quand elle existe ; sinon, le VPN sur routeur."),
      ("Le VPN sur routeur couvre-t-il la TV ?","Oui, tous les appareils connectés au routeur en bénéficient.")])

add("vpn",slug="vpn-que-signifie-no-log",aff=["protonvpn","nordvpn"],
 title="VPN « no-log » : que signifie cette promesse en 2027 ?",
 desc="Politique no-log d'un VPN en 2027 : définition, audits indépendants, juridiction. Le guide pour comprendre la confidentialité d'un VPN.",
 h1="VPN « no-log » : que signifie cette promesse ?",
 lead="La mention « no-log » est partout, mais toutes ne se valent pas. Quelques critères permettent de l'évaluer.",
 body=H2("def","Ce que veut dire no-log")
  +P("Un VPN <strong>no-log</strong> s'engage à ne pas conserver l'historique de votre activité. La valeur de cette promesse dépend de sa vérifiabilité.")
  +H2("evaluer","Comment l'évaluer")
  +UL(["Des <strong>audits indépendants</strong> publiés.",
       "Une <strong>juridiction</strong> favorable à la vie privée.",
       "Une politique de confidentialité claire."])
  +cta(VERTICALS["vpn"],["protonvpn","nordvpn"]),
 faq=[("Que signifie no-log ?","Que le fournisseur s'engage à ne pas conserver de journaux de votre activité en ligne."),
      ("Peut-on vérifier une promesse no-log ?","Les audits indépendants et la juridiction du fournisseur sont de bons indicateurs."),
      ("La juridiction compte-t-elle ?","Oui, certains pays imposent moins d'obligations de conservation des données.")])

# --- Banque pro ---
add("banque-pro",slug="compte-pro-pour-sasu-que-choisir",aff=["qonto","shine"],
 title="Compte pro pour SASU : que choisir en 2027 ?",
 desc="Compte pro SASU en 2027 : obligation, dépôt de capital, services attendus. Le guide pour choisir le compte d'une SASU.",
 h1="Compte pro pour SASU : que choisir ?",
 lead="La SASU, comme toute société, doit séparer ses finances. Le choix du compte conditionne le quotidien de gestion.",
 body=H2("obligation","Une obligation pour les sociétés")
  +P("Une <strong>SASU</strong> doit disposer d'un compte dédié, notamment pour le <strong>dépôt du capital</strong> à la création.")
  +H2("criteres","Les critères utiles")
  +UL(["Dépôt de capital et <strong>attestation</strong>.","Cartes et moyens de paiement.","Outils de <strong>gestion</strong> et export comptable."])
  +cta(VERTICALS["banque-pro"],["qonto","shine"]),
 faq=[("Une SASU doit-elle avoir un compte pro ?","Oui, une société doit disposer d'un compte dédié distinct du compte personnel."),
      ("Le dépôt de capital se fait-il en ligne ?","Plusieurs acteurs proposent le dépôt de capital et l'attestation à distance."),
      ("Néobanque ou banque pour une SASU ?","Les deux sont possibles ; le choix dépend des besoins en services et en accompagnement.")])

add("banque-pro",slug="depot-de-capital-comment-ca-marche",aff=["qonto","finom"],
 title="Dépôt de capital : comment ça marche en 2027 ?",
 desc="Dépôt de capital en 2027 : étapes, attestation, délais, en ligne. Le guide pour déposer le capital de sa société.",
 h1="Dépôt de capital : comment ça marche ?",
 lead="C'est une étape obligatoire de la création d'une société. Elle peut aujourd'hui se faire en grande partie à distance.",
 body=H2("etapes","Les étapes clés")
  +OL(["Rassembler les <strong>statuts</strong> et justificatifs.",
       "Verser le <strong>capital</strong> sur un compte dédié.",
       "Obtenir l'<strong>attestation de dépôt</strong>.",
       "Finaliser l'<strong>immatriculation</strong>."])
  +cta(VERTICALS["banque-pro"],["qonto","finom"]),
 faq=[("Qu'est-ce que le dépôt de capital ?","Le versement du capital social sur un compte dédié lors de la création d'une société."),
      ("Peut-on le faire en ligne ?","Oui, plusieurs acteurs proposent un dépôt entièrement dématérialisé."),
      ("À quoi sert l'attestation de dépôt ?","Elle est exigée pour immatriculer la société.")])

add("banque-pro",slug="encaisser-paiements-cartes-entreprise",aff=["shine","qonto"],
 title="Encaisser les paiements par carte en entreprise : comment faire en 2027 ?",
 desc="Encaissement par carte en 2027 : TPE, lien de paiement, intégration. Le guide pour accepter la carte quand on est pro.",
 h1="Encaisser les paiements par carte : comment faire ?",
 lead="Accepter la carte est devenu incontournable. Plusieurs solutions existent selon que vous vendez en boutique, en ligne ou en déplacement.",
 body=H2("solutions","Les solutions d'encaissement")
  +UL(["Le <strong>terminal de paiement</strong> en boutique ou mobile.",
       "Le <strong>lien de paiement</strong> envoyé au client.",
       "L'intégration sur un <strong>site e-commerce</strong>."])
  +cta(VERTICALS["banque-pro"],["shine","qonto"])
  +P("Voir aussi le <a href=\"/comparatifs/terminaux-paiement.html\">comparatif des terminaux de paiement</a>."),
 faq=[("Comment accepter la carte bancaire quand on est pro ?","Via un terminal de paiement, un lien de paiement ou une intégration e-commerce."),
      ("Faut-il un compte pro pour encaisser par carte ?","C'est généralement nécessaire pour recevoir les fonds de l'activité."),
      ("Quelle solution pour un commerçant mobile ?","Un terminal mobile ou une solution sur smartphone adaptée aux déplacements.")])

add("banque-pro",slug="compte-pro-pour-association-que-choisir",aff=["qonto","shine"],
 title="Compte pour association : que choisir en 2027 ?",
 desc="Compte pour association en 2027 : utilité, gestion collective, frais. Le guide pour choisir le compte d'une association.",
 h1="Compte pour association : que choisir ?",
 lead="Une association gère des fonds collectifs : un compte dédié facilite la transparence et la gestion à plusieurs.",
 body=H2("pourquoi","Pourquoi un compte dédié")
  +UL(["Séparer les <strong>fonds de l'association</strong> des comptes personnels.",
       "Faciliter la <strong>gestion à plusieurs</strong>.",
       "Suivre clairement les <strong>recettes et dépenses</strong>."])
  +cta(VERTICALS["banque-pro"],["qonto","shine"]),
 faq=[("Une association doit-elle avoir un compte dédié ?","Ce n'est pas toujours obligatoire, mais fortement recommandé pour la transparence."),
      ("Peut-on gérer le compte à plusieurs ?","Oui, certaines offres permettent des accès et des rôles multiples."),
      ("Les frais sont-ils élevés ?","Ils varient selon l'offre ; comparer les grilles reste la meilleure approche.")])

add("banque-pro",slug="integration-comptable-compte-pro",aff=["qonto","finom"],
 title="Intégration comptable d'un compte pro : pourquoi c'est utile en 2027 ?",
 desc="Intégration comptable en 2027 : export, synchronisation, gain de temps. Le guide pour relier compte pro et comptabilité.",
 h1="Intégration comptable d'un compte pro : pourquoi c'est utile ?",
 lead="Relier son compte à ses outils comptables fait gagner un temps précieux et limite les erreurs de saisie.",
 body=H2("avantages","Les avantages")
  +UL(["<strong>Export</strong> automatique des opérations.",
       "<strong>Synchronisation</strong> avec un logiciel ou un expert-comptable.",
       "Moins de <strong>saisie manuelle</strong> et d'erreurs."])
  +cta(VERTICALS["banque-pro"],["qonto","finom"]),
 faq=[("Pourquoi relier son compte à sa compta ?","Pour automatiser les écritures, gagner du temps et réduire les erreurs."),
      ("Tous les comptes pro le permettent-ils ?","La qualité des intégrations varie ; c'est un critère à vérifier."),
      ("Cela remplace-t-il un comptable ?","Non, cela facilite son travail et vos échanges avec lui.")])

add("banque-pro",slug="carte-entreprise-debit-ou-depenses-equipe",aff=["qonto","shine"],
 title="Cartes d'entreprise et gestion des dépenses d'équipe en 2027",
 desc="Cartes entreprise en 2027 : cartes multiples, plafonds, suivi des notes de frais. Le guide pour gérer les dépenses d'équipe.",
 h1="Cartes d'entreprise et dépenses d'équipe",
 lead="Dès qu'une équipe grandit, suivre les dépenses devient un enjeu. Les cartes dédiées et les plafonds simplifient tout.",
 body=H2("outils","Les outils utiles")
  +UL(["Des <strong>cartes multiples</strong> pour les collaborateurs.",
       "Des <strong>plafonds</strong> et autorisations paramétrables.",
       "Un suivi des <strong>notes de frais</strong> centralisé."])
  +cta(VERTICALS["banque-pro"],["qonto","shine"]),
 faq=[("Peut-on créer plusieurs cartes pour l'équipe ?","Oui, plusieurs offres pro permettent des cartes avec plafonds individuels."),
      ("Comment suivre les dépenses d'équipe ?","Via des cartes dédiées et des outils de gestion des notes de frais intégrés."),
      ("Peut-on limiter une carte ?","Oui, par des plafonds et des règles d'utilisation paramétrables.")])

# --- Bourse ---
add("bourse",slug="assurance-vie-ou-pea-que-choisir",aff=["trade-republic","xtb"],
 title="Assurance-vie ou PEA : que choisir en 2027 ?",
 desc="Assurance-vie vs PEA en 2027 : fiscalité, supports, horizon. Le guide pour choisir l'enveloppe adaptée à votre projet.",
 h1="Assurance-vie ou PEA : que choisir ?",
 lead="Deux enveloppes populaires, deux logiques différentes. Le choix dépend de votre horizon et de vos objectifs.",
 risk=True,
 body=H2("pea","Le PEA")
  +UL(["Dédié aux <strong>actions européennes</strong> et ETF éligibles.","Avantage fiscal après une durée de détention.","Plafond de versement."])
  +H2("av","L'assurance-vie")
  +UL(["Large choix de <strong>supports</strong> (fonds en euros, unités de compte).","Souplesse de transmission.","Fiscalité propre."])
  +cta(VERTICALS["bourse"],["trade-republic","xtb"]),
 faq=[("PEA ou assurance-vie ?","Le PEA cible les actions européennes ; l'assurance-vie offre plus de diversité de supports. Beaucoup les combinent."),
      ("Peut-on avoir les deux ?","Oui, ce sont des enveloppes complémentaires."),
      ("Laquelle pour le long terme ?","Les deux visent le long terme ; le choix dépend des supports recherchés et de l'horizon.")])

add("bourse",slug="investissement-programme-dca-comment-ca-marche",aff=["trade-republic","trading-212"],
 title="Investissement programmé (DCA) : comment ça marche en 2027 ?",
 desc="DCA en 2027 : principe, versements réguliers, avantages, limites. Le guide pour comprendre l'investissement programmé.",
 h1="Investissement programmé (DCA) : comment ça marche ?",
 lead="Investir régulièrement une somme fixe lisse les points d'entrée et discipline l'épargne. C'est le principe du DCA.",
 risk=True,
 body=H2("principe","Le principe")
  +P("Le <strong>DCA</strong> (dollar cost averaging) consiste à investir un montant fixe à intervalle régulier, quel que soit le cours du moment.")
  +H2("interet","L'intérêt")
  +UL(["Lisse le <strong>prix d'achat moyen</strong>.","Évite de vouloir <strong>timer le marché</strong>.","Instaure une <strong>discipline</strong> d'épargne."])
  +cta(VERTICALS["bourse"],["trade-republic","trading-212"]),
 faq=[("Qu'est-ce que le DCA ?","Investir un montant fixe à intervalle régulier pour lisser le prix d'achat moyen."),
      ("Le DCA garantit-il un gain ?","Non, il réduit l'impact du timing mais ne supprime pas le risque de marché."),
      ("Pour qui le DCA est-il adapté ?","Pour qui veut investir progressivement sans chercher à anticiper les cours.")])

add("bourse",slug="dividendes-comment-ca-fonctionne",aff=["trade-republic","etoro"],
 title="Dividendes : comment ça fonctionne en 2027 ?",
 desc="Dividendes en 2027 : définition, versement, réinvestissement, fiscalité. Le guide pour comprendre les dividendes d'actions.",
 h1="Dividendes : comment ça fonctionne ?",
 lead="Certaines entreprises reversent une partie de leurs bénéfices à leurs actionnaires : c'est le dividende.",
 risk=True,
 body=H2("def","Ce qu'est un dividende")
  +P("Un <strong>dividende</strong> est une part des bénéfices distribuée aux actionnaires, décidée par l'entreprise. Il n'est jamais garanti.")
  +H2("reinvest","Le réinvestissement")
  +P("Réinvestir ses dividendes permet de profiter des <strong>intérêts composés</strong> sur le long terme.")
  +cta(VERTICALS["bourse"],["trade-republic","etoro"]),
 faq=[("Qu'est-ce qu'un dividende ?","Une part des bénéfices qu'une entreprise reverse à ses actionnaires."),
      ("Les dividendes sont-ils garantis ?","Non, leur versement et leur montant dépendent des décisions de l'entreprise."),
      ("Faut-il réinvestir ses dividendes ?","Le réinvestissement favorise les intérêts composés, utile sur le long terme.")])

add("bourse",slug="actions-ou-etf-pour-debuter",aff=["trade-republic","trading-212"],
 title="Actions en direct ou ETF pour débuter en 2027 ?",
 desc="Actions vs ETF en 2027 : diversification, effort, risque. Le guide pour choisir comment débuter en bourse.",
 h1="Actions en direct ou ETF pour débuter ?",
 lead="Choisir des actions une à une ou passer par un ETF diversifié : deux approches aux exigences différentes.",
 risk=True,
 body=H2("actions","Les actions en direct")
  +UL(["Vous choisissez chaque <strong>entreprise</strong>.","Demande du <strong>temps</strong> et du suivi.","Risque concentré si peu de lignes."])
  +H2("etf","Les ETF")
  +UL(["Une <strong>diversification immédiate</strong>.","Moins de suivi au quotidien.","Souvent privilégiés pour débuter."])
  +cta(VERTICALS["bourse"],["trade-republic","trading-212"]),
 faq=[("Actions ou ETF pour débuter ?","Les ETF offrent une diversification immédiate, souvent plus simple quand on débute."),
      ("Les actions en direct sont-elles risquées ?","Le risque est plus concentré si le portefeuille comporte peu de lignes."),
      ("Peut-on combiner les deux ?","Oui, beaucoup d'investisseurs mêlent ETF de fond de portefeuille et quelques actions.")])

add("bourse",slug="horizon-de-placement-pourquoi-c-est-cle",aff=["trade-republic","etoro"],
 title="Horizon de placement : pourquoi c'est clé en 2027 ?",
 desc="Horizon de placement en 2027 : court, moyen, long terme, lien avec le risque. Le guide pour aligner placements et objectifs.",
 h1="Horizon de placement : pourquoi c'est clé ?",
 lead="Avant de choisir un support, la vraie question est : pour quand avez-vous besoin de cet argent ?",
 risk=True,
 body=H2("horizon","Court, moyen, long terme")
  +P("Plus l'<strong>horizon</strong> est lointain, plus on peut envisager des placements volatils ; un besoin proche appelle de la prudence.")
  +H2("regle","La règle de bon sens")
  +P("On n'investit pas en actions une somme dont on aura besoin dans quelques mois.")
  +cta(VERTICALS["bourse"],["trade-republic","etoro"]),
 faq=[("Qu'est-ce que l'horizon de placement ?","La durée pendant laquelle vous n'avez pas besoin de l'argent investi."),
      ("L'horizon influence-t-il le risque ?","Oui, un horizon long permet d'absorber davantage la volatilité."),
      ("Faut-il investir une épargne de précaution ?","Non, elle doit rester disponible et sécurisée.")])

add("bourse",slug="diversification-pourquoi-c-est-essentiel",aff=["trade-republic","xtb"],
 title="Diversification : pourquoi c'est essentiel en 2027 ?",
 desc="Diversification en 2027 : répartir le risque, classes d'actifs, zones géographiques. Le guide pour construire un portefeuille équilibré.",
 h1="Diversification : pourquoi c'est essentiel ?",
 lead="« Ne pas mettre tous ses œufs dans le même panier » reste la règle la plus solide de l'investissement.",
 risk=True,
 body=H2("principe","Le principe")
  +P("Répartir ses placements entre plusieurs <strong>actifs, secteurs et zones</strong> réduit l'impact d'un mauvais pari isolé.")
  +H2("comment","Comment diversifier")
  +UL(["Plusieurs <strong>classes d'actifs</strong>.","Plusieurs <strong>zones géographiques</strong>.","Éviter la surexposition à une seule ligne."])
  +cta(VERTICALS["bourse"],["trade-republic","xtb"]),
 faq=[("Pourquoi diversifier ?","Pour réduire l'impact d'un actif en difficulté sur l'ensemble du portefeuille."),
      ("Comment diversifier simplement ?","Un ETF large expose à de nombreuses entreprises en une seule ligne."),
      ("La diversification supprime-t-elle le risque ?","Non, elle le répartit ; le risque de marché demeure.")])

# -------- Template de page --------
def page(V, d):
    url=f"https://selectum.fr/guides/{d['slug']}.html"
    title=f"{d['title']} | Selectum"
    art=json.dumps({"@context":"https://schema.org","@type":"Article","headline":d['title'],"description":d['desc'],"author":{"@type":"Organization","name":"Selectum"},"publisher":{"@type":"Organization","name":"Selectum","logo":{"@type":"ImageObject","url":"https://selectum.fr/assets/selectum-logo.png"}},"datePublished":ISO,"dateModified":ISO,"mainEntityOfPage":url},ensure_ascii=False)
    fld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in d['faq']]},ensure_ascii=False)
    bc=json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Accueil","item":"https://selectum.fr/"},{"@type":"ListItem","position":2,"name":"Guides","item":"https://selectum.fr/guides/"},{"@type":"ListItem","position":3,"name":d['title'],"item":url}]},ensure_ascii=False)
    org='{"@context":"https://schema.org","@type":"Organization","name":"Selectum","url":"https://selectum.fr/","logo":"https://selectum.fr/assets/selectum-logo.png"}'
    faqh="".join(f'<div class="faq-item"><div class="faq-question">{html.escape(q)} <span>+</span></div><div class="faq-answer">{html.escape(a)}</div></div>' for q,a in d['faq'])
    risk=f'<div class="affiliate-notice" style="background:#fff7ed;border-color:#fed7aa;">{V["risk"]}</div>' if V.get("risk") else ""
    alsoh="".join(f'<a href="{u}" class="rel-chip">{l}</a>' for u,l in V["also"])
    firstaff=list(V["afflabel"].items())[0]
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
<nav class="nav"></nav><div class="header-cta"><a href="{V['comp_url']}" class="btn-primary">Voir le classement →</a></div>
</div></div></header>
<div class="article-header"><div class="container-article">
  <div class="article-breadcrumb"><a href="/index.html">Accueil</a><span>/</span><a href="/guides/">Guides</a><span>/</span>{html.escape(V['cat'])}</div>
  <h1>{html.escape(d['h1'])}</h1>
  <p class="updated">🗓️ Mis à jour le {DISP} — par l'équipe Selectum</p>
</div></div>
<div class="container-article"><div class="article-body" style="max-width:880px;margin:0 auto;">
  <div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum peut percevoir une commission via les liens partenaires, sans surcoût pour vous. Voir notre <a href="/methodologie.html">méthodologie</a>.</div>
  {risk}
  <p class="intro" style="font-size:1.12rem;color:var(--gray-700);">{html.escape(d['lead'])}</p>
  {d['body']}
  <div class="faq"><h2>❓ Questions fréquentes</h2>{faqh}</div>
  <div class="rel-links"><h2>💡 À lire aussi</h2><div class="rel-list">
    {alsoh}
    <a href="/code-promo/{firstaff[0]}.html" class="rel-chip">Offre {firstaff[1]} →</a>
  </div></div>
</div></div>
<footer class="footer"><div class="container"><div class="footer-bottom" style="border-top:none;padding:24px 0;">
<p>© 2026 Selectum — Un service de HALBC SAS. <a href="/mentions-legales.html" style="color:var(--gray-500)">Mentions légales</a> · <a href="/a-propos.html" style="color:var(--gray-500)">À propos</a> · <a href="/politique-confidentialite.html" style="color:var(--gray-500)">Confidentialité</a> · <a href="/code-promo.html" style="color:var(--gray-500)">Codes promo</a> · <a href="/guides.html" style="color:var(--gray-500)">Guides</a></p>
</div></div></footer></body></html>'''

# -------- Exécution --------
def run(vkey, cap):
    V=VERTICALS[vkey]; os.makedirs("guides",exist_ok=True); created=[]
    for d in TOPICS[vkey]:
        f=f"guides/{d['slug']}.html"
        if os.path.exists(f): continue
        open(f,"w",encoding="utf-8").write(page(V,d)); created.append(d['slug'])
        if len(created)>=cap: break
    reserve=len([d for d in TOPICS[vkey] if not os.path.exists(f"guides/{d['slug']}.html")])
    print(f"[{vkey}] publiés ce passage : {len(created)} (cap {cap}) | réserve : {reserve}")
    for s in created: print("  +",s)
    return created

if __name__=="__main__":
    which = sys.argv[1] if len(sys.argv)>1 else "all"
    cap = int(sys.argv[2]) if len(sys.argv)>2 else int(os.environ.get("WEEKLY_CAP","6"))
    keys = list(VERTICALS.keys()) if which=="all" else [which]
    for k in keys:
        if k not in VERTICALS: print("verticale inconnue:",k); continue
        run(k, cap)
