#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Actualites fraiches novembre 2026 (signal de fraicheur). Pas de chiffres/codes inventes."""
import os, html, json
PUB="2026-11-27"; MOD="2026-11-27"; DISP="27 novembre 2026"
def P(*x): return "".join(f"<p>{p}</p>" for p in x)
def H2(t): return f"<h2>{t}</h2>"
def UL(x): return "<ul>"+"".join(f"<li>{i}</li>" for i in x)+"</ul>"
def BOX(t): return f'<div class="highlight-box"><p>{t}</p></div>'
A=[]
def add(**k): A.append(k)

add(slug="black-friday-finance-2026",cat="Promotions",cta=("/code-promo.html","Voir tous les codes promo →"),
 title="Black Friday 2026 : les meilleures offres banque, crypto, VPN et hébergement",
 desc="Black Friday et Cyber Monday 2026 : où trouver les vraies bonnes offres sur les banques, la crypto, les VPN et l'hébergement web, et comment éviter les fausses promos.",
 h1="Black Friday 2026 : les meilleures offres banque, crypto, VPN et hébergement",
 lead="Le Black Friday ne concerne pas que l'électronique : c'est aussi la meilleure période de l'année pour les abonnements numériques et certaines primes de bienvenue. Voici comment en profiter intelligemment.",
 body=H2("Les secteurs où le Black Friday est vraiment intéressant")
  +UL(["<strong>VPN</strong> : c'est la période la plus avantageuse de l'année, avec les engagements longue durée au meilleur prix.",
       "<strong>Hébergement web</strong> : réductions marquées sur la première période d'abonnement — attention au prix au renouvellement.",
       "<strong>Banques & néobanques</strong> : primes de bienvenue renforcées sur certaines offres.",
       "<strong>Crypto & bourse</strong> : offres de parrainage et bonus à l'inscription, à conditions."])
  +H2("Comment repérer une vraie bonne affaire")
  +UL(["Comparez au <strong>prix habituel</strong>, pas seulement au prix barré.",
       "Sur l'hébergement et les VPN, regardez le <strong>prix au renouvellement</strong>, souvent bien plus élevé.",
       "Vérifiez les <strong>conditions</strong> d'une prime (dépôt, usage, durée)."])
  +BOX("💡 Nos pages dédiées listent les offres par marque : voir nos <a href=\"/code-promo.html\">codes promo</a> et nos <a href=\"/parrainage.html\">offres de parrainage</a>, mis à jour régulièrement.")
  +H2("Nos comparatifs pour choisir au bon moment")
  +P("Avant de souscrire sous l'effet d'une promo, assurez-vous que le service est le bon pour vous. Consultez le <a href=\"/comparatifs/vpn.html\">comparatif VPN</a>, le <a href=\"/comparatifs/hebergement-web.html\">comparatif hébergement</a>, le <a href=\"/comparatifs/banque-en-ligne.html\">comparatif banque en ligne</a> et le <a href=\"/comparatifs/crypto.html\">comparatif des applications crypto</a>."),
 faq=[("Le Black Friday est-il un bon moment pour un VPN ?","Oui, c'est généralement la meilleure période de l'année pour les VPN, surtout sur les engagements longue durée."),
      ("Faut-il se méfier des promos d'hébergement ?","Oui : la réduction porte souvent sur la première période seulement. Vérifiez toujours le prix au renouvellement."),
      ("Où trouver les offres du moment ?","Sur nos pages codes promo et parrainage, organisées par marque et mises à jour régulièrement.")]),

add(slug="defiscalisation-avant-31-decembre-2026",cat="Épargne",cta=("/comparatifs/per-retraite.html","Voir le comparatif PER →"),
 title="Derniers gestes de défiscalisation avant le 31 décembre 2026",
 desc="Avant le 31 décembre 2026 : les leviers pour réduire ses impôts (PER, dons, épargne) et les vérifications de fin d'année. Notre rappel clair, sans conseil personnalisé.",
 h1="Défiscalisation : les derniers gestes avant le 31 décembre 2026",
 lead="La fin d'année est le moment clé pour agir sur ses impôts de l'année en cours. Voici les principaux leviers à connaître avant la clôture, à adapter à votre situation.",
 body=H2("Le PER, levier phare de fin d'année")
  +P("Les versements sur un <strong>plan d'épargne retraite (PER)</strong> sont, dans les limites prévues, déductibles du revenu imposable. C'est souvent le levier le plus utilisé par les contribuables fortement imposés avant le 31 décembre.")
  +H2("Les autres leviers courants")
  +UL(["Les <strong>dons</strong> aux associations éligibles ouvrent droit à une réduction d'impôt.",
       "Certains <strong>dispositifs d'investissement</strong> donnent droit à des avantages fiscaux, avec des contreparties et des risques.",
       "Vérifier ses <strong>crédits et réductions</strong> (emploi à domicile, garde d'enfants…)."])
  +BOX("⚠️ Cet article est informatif et ne constitue pas un conseil fiscal ou en investissement personnalisé. Les plafonds et conditions évoluent : vérifiez votre situation auprès des sources officielles ou d'un professionnel.")
  +H2("À vérifier avant la clôture")
  +P("Assurez-vous que vos versements seront bien <strong>enregistrés sur l'année en cours</strong> (délais de traitement) et conservez vos justificatifs. Pour choisir un PER, voyez notre <a href=\"/comparatifs/per-retraite.html\">comparatif PER</a> et le guide <a href=\"/guides/per-ou-assurance-vie.html\">PER ou assurance-vie</a>."),
 faq=[("Jusqu'à quand verser sur un PER pour cette année ?","Les versements doivent être effectués et enregistrés avant la fin de l'année civile ; anticipez les délais de traitement."),
      ("Le PER est-il déductible des impôts ?","Oui, les versements sont déductibles du revenu imposable dans les limites prévues par la réglementation."),
      ("Cet article remplace-t-il un conseil fiscal ?","Non : il est informatif. Pour une décision adaptée, appuyez-vous sur les sources officielles ou un professionnel.")]),

add(slug="assurance-vie-fin-annee-2026",cat="Épargne",cta=("/comparatifs/assurance-vie.html","Voir le comparatif assurance-vie →"),
 title="Assurance-vie : les bons réflexes de fin d'année 2026",
 desc="Assurance-vie fin 2026 : pourquoi décembre est un bon moment pour faire le point sur son contrat, ses frais, son allocation et ses versements. Nos réflexes clés.",
 h1="Assurance-vie : les bons réflexes de fin d'année 2026",
 lead="La fin d'année est l'occasion idéale pour faire le point sur son assurance-vie : frais, allocation, versements. Quelques vérifications simples peuvent faire la différence sur le long terme.",
 body=H2("Faire le point sur ses frais")
  +P("Les <strong>frais</strong> (gestion, versement, arbitrage) pèsent lourd sur la performance dans la durée. Un contrat en ligne sans frais d'entrée et à frais de gestion réduits peut faire une vraie différence par rapport à un contrat ancien.")
  +H2("Revoir son allocation")
  +UL(["Vérifier l'équilibre <strong>fonds euros / unités de compte</strong> selon votre horizon.",
       "S'assurer que l'allocation correspond toujours à votre <strong>tolérance au risque</strong>.",
       "Envisager des <strong>versements programmés</strong> pour lisser les points d'entrée."])
  +BOX("💡 L'antériorité fiscale de l'assurance-vie se construit avec le temps : ouvrir un contrat, même avec un petit versement, lance le compteur des 8 ans.")
  +H2("Comparer avant d'agir")
  +P("Avant d'ouvrir ou de transférer, comparez les contrats dans notre <a href=\"/comparatifs/assurance-vie.html\">comparatif assurance-vie</a> et notre <a href=\"/comparatifs/epargne-pilotee.html\">comparatif de la gestion pilotée</a>. Investir comporte un risque de perte en capital."),
 faq=[("Pourquoi faire le point sur son assurance-vie en fin d'année ?","C'est un bon moment pour revoir ses frais, son allocation et ses versements avant la nouvelle année."),
      ("Les frais d'assurance-vie sont-ils importants ?","Oui, ils pèsent fortement sur la performance à long terme : privilégiez les contrats à frais réduits."),
      ("Faut-il ouvrir un contrat même avec peu ?","Ouvrir tôt, même avec un petit versement, permet de lancer l'antériorité fiscale des 8 ans.")]),

add(slug="neobanques-bilan-2026",cat="Banque",cta=("/comparatifs/banque-en-ligne.html","Voir le comparatif banque en ligne →"),
 title="Néobanques en 2026 : le bilan et comment choisir",
 desc="Néobanques en 2026 : ce qu'elles valent aujourd'hui, leurs forces (paiements à l'étranger, appli), leurs limites, et comment choisir la bonne selon son usage.",
 h1="Néobanques en 2026 : le bilan et comment choisir",
 lead="Les néobanques se sont imposées dans le quotidien de millions de Français. En cette fin 2026, voici où elles en sont et comment choisir celle qui vous convient.",
 body=H2("Ce que les néobanques font très bien")
  +UL(["<strong>Ouverture rapide</strong> et application soignée.",
       "<strong>Paiements à l'étranger</strong> souvent sans surcoût.",
       "<strong>Cartes gratuites</strong> ou à faible coût, cartes virtuelles, suivi en temps réel."])
  +H2("Leurs limites")
  +UL(["Offre de <strong>crédit</strong> et de découvert parfois limitée.",
       "Dépôt d'espèces et chéquier rarement disponibles.",
       "Service client surtout <strong>en ligne</strong>."])
  +BOX("💡 Beaucoup d'utilisateurs combinent une néobanque (voyage, paiements) avec une banque plus complète. Voir notre guide <a href=\"/guides/neobanque-ou-banque-traditionnelle.html\">néobanque ou banque traditionnelle</a>.")
  +H2("Comment choisir")
  +P("Le bon choix dépend de votre usage : voyage, compte principal, budget. Comparez les offres dans notre <a href=\"/comparatifs/banque-en-ligne.html\">comparatif banque en ligne</a> et nos guides <a href=\"/guides/meilleure-carte-bancaire-voyage.html\">meilleure carte voyage</a> et <a href=\"/guides/meilleure-banque-jeune-actif.html\">meilleure banque jeune actif</a>."),
 faq=[("Une néobanque peut-elle être ma banque principale ?","Oui pour beaucoup d'usages, mais vérifiez le crédit, le découvert et le dépôt d'espèces selon vos besoins."),
      ("Les néobanques sont-elles sûres ?","Les acteurs sérieux sont encadrés et protègent les dépôts selon la réglementation applicable. Vérifiez le statut de l'établissement."),
      ("Quelle néobanque choisir ?","Cela dépend de votre usage : comparez cartes, frais à l'étranger et services dans notre comparatif.")]),

add(slug="crypto-fin-2026-debuter-prudemment",cat="Crypto",cta=("/comparatifs/crypto.html","Voir le comparatif crypto →"),
 title="Crypto fin 2026 : comment débuter prudemment",
 desc="Débuter en crypto fin 2026 : choisir une application régulée, sécuriser son compte, comprendre les frais et la fiscalité, investir avec méthode. Le point sans hype.",
 h1="Crypto fin 2026 : comment débuter prudemment",
 lead="La crypto reste un univers volatil qui attire de nouveaux investisseurs. Si vous envisagez de débuter, voici une approche prudente et méthodique, loin du battage médiatique.",
 body=H2("Choisir une application sérieuse")
  +P("Privilégiez une <strong>application régulée</strong>, transparente sur ses frais et reconnue pour sa sécurité. C'est la base avant tout achat. Notre <a href=\"/comparatifs/crypto.html\">comparatif des applications crypto</a> vous aide à comparer.")
  +H2("Les règles de prudence")
  +UL(["N'investir que ce que vous pouvez vous permettre de <strong>perdre</strong>.",
       "Activer la <strong>double authentification</strong> et sécuriser ses accès.",
       "Comprendre les <strong>frais</strong> avant d'acheter (ordre limite plutôt qu'achat instantané).",
       "Conserver l'<strong>historique</strong> pour la fiscalité."])
  +BOX("⚠️ Investir dans les cryptoactifs comporte un risque élevé de perte en capital. Les performances passées ne préjugent pas des performances futures.")
  +H2("Se former avant d'agir")
  +P("Avant d'acheter, lisez nos guides <a href=\"/guides/comment-acheter-cryptomonnaies.html\">comment acheter des cryptos</a>, <a href=\"/guides/comment-stocker-ses-cryptos.html\">comment stocker ses cryptos</a> et <a href=\"/guides/erreurs-debutant-crypto.html\">les erreurs à éviter</a>."),
 faq=[("Comment débuter en crypto sans se tromper ?","Choisir une application régulée, investir peu au début, sécuriser son compte et se former avant d'acheter."),
      ("Combien investir pour commencer ?","Seulement ce que vous pouvez vous permettre de perdre, compte tenu de la forte volatilité."),
      ("La crypto est-elle imposable ?","Oui, les plus-values lors d'une conversion en euros sont imposables en France ; conservez votre historique.")]),

add(slug="hebergement-web-black-friday-2026",cat="Promotions",cta=("/comparatifs/hebergement-web.html","Voir le comparatif hébergement →"),
 title="Hébergement web : bien profiter des promos de fin 2026",
 desc="Promos d'hébergement web fin 2026 : comment choisir un hébergeur en période de Black Friday sans se faire piéger par le prix au renouvellement. Nos critères.",
 h1="Hébergement web : bien profiter des promos de fin 2026",
 lead="La fin d'année est la meilleure période pour souscrire un hébergement web à prix réduit. Mais la vraie bonne affaire ne se résume pas au prix affiché la première année.",
 body=H2("Le piège du prix d'appel")
  +P("Les hébergeurs affichent des réductions fortes sur la <strong>première période</strong> d'abonnement. Le <strong>prix au renouvellement</strong>, lui, est souvent bien plus élevé : c'est le vrai coût à comparer sur plusieurs années.")
  +H2("Les critères qui comptent vraiment")
  +UL(["<strong>Performances</strong> et temps de chargement.",
       "<strong>Prix au renouvellement</strong>, pas seulement la première année.",
       "<strong>Support</strong> réactif et en français.",
       "Fonctionnalités : installation WordPress, SSL, sauvegardes, nom de domaine inclus."])
  +BOX("💡 Pour un projet WordPress, voir notre guide <a href=\"/guides/hebergement-wordpress-pas-cher.html\">hébergement WordPress pas cher</a> et, pour une boutique, <a href=\"/guides/meilleur-hebergement-ecommerce.html\">meilleur hébergement e-commerce</a>.")
  +H2("Comparer avant de souscrire")
  +P("Comparez les offres et leurs conditions réelles dans notre <a href=\"/comparatifs/hebergement-web.html\">comparatif hébergement web</a> avant de profiter d'une promo."),
 faq=[("Le Black Friday est-il un bon moment pour l'hébergement ?","Oui pour le prix d'entrée, mais comparez surtout le prix au renouvellement sur plusieurs années."),
      ("Quel critère prime pour un hébergeur ?","Les performances et le coût réel dans la durée, pas seulement la réduction de la première année."),
      ("Quel hébergement pour WordPress ?","Un hébergement avec installation WordPress en un clic, SSL et bon support ; voir notre guide dédié.")])

def page(d):
    url=f"https://selectum.fr/actualites/{d['slug']}.html"
    na=json.dumps({"@context":"https://schema.org","@type":"NewsArticle","headline":d['title'],"description":d['desc'],"author":{"@type":"Organization","name":"Selectum"},"publisher":{"@type":"Organization","name":"Selectum","logo":{"@type":"ImageObject","url":"https://selectum.fr/assets/selectum-logo.png"}},"datePublished":PUB,"dateModified":MOD,"mainEntityOfPage":url},ensure_ascii=False)
    fld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in d['faq']]},ensure_ascii=False)
    bc=json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Accueil","item":"https://selectum.fr/"},{"@type":"ListItem","position":2,"name":"Actualités","item":"https://selectum.fr/actualites.html"},{"@type":"ListItem","position":3,"name":d['title'],"item":url}]},ensure_ascii=False)
    faqh="".join(f'<div class="faq-item"><div class="faq-question">{html.escape(q)} <span>+</span></div><div class="faq-answer">{html.escape(a)}</div></div>' for q,a in d['faq'])
    return f'''<!DOCTYPE html>
<html lang="fr"><head>
<meta charset="UTF-8"><meta name="theme-color" content="#1B5FD9"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(d['title'])}</title><meta name="description" content="{html.escape(d['desc'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png"><link rel="icon" type="image/svg+xml" href="/assets/selectum-appicon.svg">
<link rel="stylesheet" href="/css/style.css">
<link rel="canonical" href="{url}"><meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:site_name" content="Selectum">
<meta property="og:title" content="{html.escape(d['title'])}"><meta property="og:description" content="{html.escape(d['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://selectum.fr/assets/selectum-logo.png">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">{na}</script>
<script type="application/ld+json">{fld}</script>
<script type="application/ld+json">{bc}</script>
</head><body>
<header class="header"><div class="container"><div class="header-inner">
<a href="/index.html" class="logo"><img src="/assets/selectum-logo.svg" alt="Selectum — Comparatifs indépendants" class="logo-img"></a>
<nav class="nav"></nav><div class="header-cta"><a href="{d['cta'][0]}" class="btn-primary">{html.escape(d['cta'][1])}</a></div>
</div></div></header>
<div class="article-header"><div class="container-article">
  <div class="article-breadcrumb"><a href="/index.html">Accueil</a><span>/</span><a href="/actualites.html">Actualités</a><span>/</span>{html.escape(d['cat'])}</div>
  <h1>{html.escape(d['h1'])}</h1>
  <p class="updated">🗓️ Publié le {DISP} — par l'équipe Selectum</p>
</div></div>
<div class="container-article"><div class="article-body" style="max-width:880px;margin:0 auto;">
  <div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> article informatif. Selectum peut percevoir une commission via les liens partenaires, sans surcoût pour vous.</div>
  <p class="intro" style="font-size:1.12rem;color:var(--gray-700);">{html.escape(d['lead'])}</p>
  {d['body']}
  <div class="faq"><h2>❓ Questions fréquentes</h2>{faqh}</div>
</div></div>
<footer class="footer"><div class="container"><div class="footer-bottom" style="border-top:none;padding:24px 0;">
<p>© 2026 Selectum — Un service de HALBC SAS. <a href="/mentions-legales.html" style="color:var(--gray-500)">Mentions légales</a> · <a href="/a-propos.html" style="color:var(--gray-500)">À propos</a> · <a href="/politique-confidentialite.html" style="color:var(--gray-500)">Confidentialité</a> · <a href="/code-promo.html" style="color:var(--gray-500)">Codes promo</a> · <a href="/guides.html" style="color:var(--gray-500)">Guides</a> · <a href="/etudes.html" style="color:var(--gray-500)">Études</a></p>
</div></div></footer></body></html>'''

os.makedirs("actualites",exist_ok=True)
for d in A:
    open(f"actualites/{d['slug']}.html","w",encoding="utf-8").write(page(d))

# injecter une section "A la une" en haut du hub actualites.html
t=open("actualites.html",encoding="utf-8").read()
if 'id="une-nov2026"' not in t:
    cards="".join(f'<a href="/actualites/{d["slug"]}.html" class="hub-item">{html.escape(d["title"])}</a>' for d in A)
    sec=f'<section class="section" id="une-nov2026"><div class="container"><div class="section-title"><div class="eyebrow">À la une — novembre 2026</div><h2>Nos derniers décryptages</h2></div><div class="hub-grid">{cards}</div></div></section>\n'
    # inserer juste avant la 1ere <section class="section">
    i=t.find('<section class="section">')
    t=t[:i]+sec+t[i:]
    open("actualites.html","w",encoding="utf-8").write(t)
    print("section 'A la une' injectee dans actualites.html")
print("actualites nov 2026 creees :", len(A))
