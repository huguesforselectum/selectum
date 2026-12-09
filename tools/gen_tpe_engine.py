#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Moteur de contenu NICHE TPE / terminaux de paiement (liens d'affiliation : SumUp, Flatpay,
Zettle, myPOS). Banque de sujets long-tail (guides editoriaux). Publie jusqu'a CAP articles
encore absents, mailles vers le comparatif TPE + pages affiliees.
Usage : python3 tools/gen_tpe_engine.py [cap]
"""
import os, sys, html, json, datetime

CAP = int(sys.argv[1]) if len(sys.argv)>1 else int(os.environ.get("WEEKLY_CAP","6"))
D = datetime.date.today()
MOIS=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
DISP=f"{D.day} {MOIS[D.month-1]} {D.year}"; ISO=D.isoformat()

def P(*x): return "".join(f"<p>{p}</p>" for p in x)
def H2(i,t): return f'<h2 id="{i}">{t}</h2>'
def UL(x): return "<ul>"+"".join(f"<li>{i}</li>" for i in x)+"</ul>"
def OL(x): return "<ol>"+"".join(f"<li>{i}</li>" for i in x)+"</ol>"
def BOX(t): return f'<div class="highlight-box"><p>{t}</p></div>'

AFFLABEL={"sumup":"SumUp","flatpay":"Flatpay","zettle":"Zettle","mypos":"myPOS","airwallex":"Airwallex"}
def cta(affs):
    chips="".join(f'<a href="/code-promo/{a}.html" class="rel-chip">Offre {AFFLABEL[a]} →</a>' for a in affs)
    return (f'<div class="rel-links" style="background:#f5f8ff;border:1px solid #e2ecff;border-radius:14px;padding:18px 20px;margin:22px 0;">'
            f'<h2 style="margin-top:0;">👉 Trouver le bon terminal</h2>'
            f'<p>Comparez les solutions dans notre <a href="/comparatifs/terminaux-paiement.html">comparatif des terminaux de paiement</a>, puis voyez les offres :</p>'
            f'<div class="rel-list">{chips}</div></div>')

T=[]
def add(**k): T.append(k)

add(slug="comment-choisir-son-tpe",aff=["sumup","flatpay"],
 title="Comment choisir son terminal de paiement (TPE) en 2027 ?",
 desc="Comment choisir un TPE en 2027 : commission, abonnement ou non, délai de versement, autonomie, connectivité. Les critères clairs pour un commerçant ou indépendant.",
 h1="Comment choisir son terminal de paiement (TPE) ?",
 lead="Le bon TPE dépend de votre volume d'encaissement, de votre mobilité et de votre tolérance aux frais. Voici les critères qui comptent vraiment.",
 body=H2("criteres","Les critères qui comptent")
  +UL(["<strong>Commission</strong> par transaction (le coût principal pour la plupart).",
       "<strong>Abonnement</strong> ou achat du terminal : selon votre volume.",
       "<strong>Délai de versement</strong> des fonds sur votre compte.",
       "<strong>Connectivité</strong> (Wi-Fi, 4G, Bluetooth) et autonomie.",
       "<strong>Sans engagement</strong> ou contrat : la souplesse compte."])
  +H2("profils","Selon votre profil")
  +P("Pour un <strong>faible volume ou une activité mobile</strong>, un lecteur sans abonnement (type SumUp, Zettle) est souvent idéal. Pour un <strong>volume régulier</strong>, une solution avec abonnement et commission réduite (type Flatpay) peut revenir moins cher.")
  +cta(["sumup","flatpay"])
  +H2("eviter","Les pièges à éviter")
  +UL(["Regarder la seule commission sans voir les <strong>frais annexes</strong>.","Oublier le <strong>délai de versement</strong>.","S'engager trop longtemps sans tester."]),
 faq=[("Quel TPE choisir pour un petit commerce ?","Pour un faible volume ou une activité mobile, un lecteur sans abonnement est souvent le plus adapté ; comparez les commissions."),
      ("Abonnement ou pas pour un TPE ?","Sans abonnement pour les petits volumes ; avec abonnement et commission réduite si vous encaissez beaucoup."),
      ("Quel critère prime pour choisir un TPE ?","La commission et le délai de versement, puis la connectivité et la souplesse d'engagement.")]),

add(slug="tpe-avec-ou-sans-abonnement",aff=["sumup","flatpay"],
 title="TPE avec ou sans abonnement : que choisir en 2027 ?",
 desc="TPE avec ou sans abonnement en 2027 : différences de coût, pour quel volume, avantages et limites. Le guide pour choisir la bonne formule selon votre activité.",
 h1="TPE avec ou sans abonnement : que choisir ?",
 lead="C'est la première décision à prendre. Le bon choix dépend surtout de votre volume d'encaissement mensuel.",
 body=H2("sans","Le TPE sans abonnement")
  +UL(["On <strong>achète le lecteur</strong> une fois, puis on paie une commission par transaction.",
       "Pas de frais fixes : idéal pour un <strong>volume faible ou irrégulier</strong>.",
       "Souplesse maximale, sans engagement."])
  +H2("avec","Le TPE avec abonnement")
  +UL(["Un <strong>abonnement mensuel</strong>, souvent avec une commission réduite.",
       "Rentable dès que le <strong>volume est élevé</strong> et régulier.",
       "Parfois plus de services inclus."])
  +H2("arbitrer","Comment arbitrer ?")
  +P("Estimez votre <strong>chiffre d'affaires encaissé par carte</strong> : en-dessous d'un certain seuil, le sans-abonnement gagne ; au-dessus, l'abonnement à commission réduite devient plus intéressant.")
  +cta(["sumup","flatpay"])
  +P("Voir aussi notre comparatif <a href=\"/comparatifs/terminal-paiement-sans-abonnement.html\">TPE sans abonnement</a>."),
 faq=[("TPE avec ou sans abonnement ?","Sans abonnement pour un volume faible ou irrégulier ; avec abonnement et commission réduite pour un volume élevé et régulier."),
      ("À partir de quel volume prendre un abonnement ?","Dès que la commission économisée sur vos encaissements dépasse le coût de l'abonnement mensuel."),
      ("Le sans-abonnement est-il vraiment gratuit ?","Non : on achète le lecteur et on paie une commission par transaction, mais sans frais fixes mensuels.")]),

add(slug="frais-tpe-comment-ca-marche",aff=["flatpay","sumup"],
 title="Les frais d'un TPE : comment ça marche en 2027 ?",
 desc="Les frais d'un TPE en 2027 : commission par transaction, coût du lecteur, abonnement, frais annexes. Le guide clair pour comprendre le vrai coût d'un terminal.",
 h1="Les frais d'un TPE : comment ça marche ?",
 lead="Entre commission, prix du lecteur et abonnement, le coût réel d'un TPE n'est pas toujours évident. Voici comment le décortiquer.",
 body=H2("types","Les différents frais")
  +UL(["<strong>Commission par transaction</strong> (un pourcentage, parfois + une part fixe).",
       "<strong>Coût du lecteur</strong> (achat ou location).",
       "<strong>Abonnement</strong> mensuel éventuel.",
       "<strong>Frais annexes</strong> : versement, inactivité, options."])
  +H2("calcul","Calculer le vrai coût")
  +P("Le bon réflexe : simuler sur votre <strong>volume mensuel</strong>. Une commission plus basse avec abonnement peut battre une commission plus haute sans abonnement — ou l'inverse. Tout dépend du volume.")
  +cta(["flatpay","sumup"])
  +P("Voir notre comparatif <a href=\"/comparatifs/frais-tpe-comparatif.html\">des frais de TPE</a> et nos guides <a href=\"/guides/frais-sumup.html\">frais SumUp</a> et <a href=\"/guides/frais-zettle.html\">frais Zettle</a>."),
 faq=[("Quels sont les frais d'un TPE ?","Une commission par transaction, le coût du lecteur, un éventuel abonnement et des frais annexes (versement, options)."),
      ("Comment calculer le coût réel d'un TPE ?","En simulant sur votre volume mensuel : commission plus abonnement éventuel, comparés d'une offre à l'autre."),
      ("Quelle commission pour un TPE ?","Elle varie selon l'offre et le volume ; comparez toujours sur votre chiffre d'affaires réel.")]),

add(slug="sumup-vs-zettle",aff=["sumup","zettle"],
 title="SumUp ou Zettle : quel lecteur de carte choisir en 2027 ?",
 desc="SumUp vs Zettle en 2027 : commission, lecteur, application, délai de versement. Le comparatif clair pour choisir entre ces deux solutions sans abonnement.",
 h1="SumUp ou Zettle : quel lecteur choisir ?",
 lead="Deux références du paiement sans abonnement pour petits commerçants et indépendants. Voici comment les départager.",
 body=H2("points","Ce qu'elles ont en commun")
  +P("<strong>SumUp</strong> et <strong>Zettle</strong> proposent toutes deux un lecteur de carte sans abonnement, une commission par transaction et une application de gestion. Elles visent les mêmes profils : petits volumes, mobilité, simplicité.")
  +H2("comparer","Comment les départager")
  +UL(["<strong>Commission</strong> et prix du lecteur.",
       "<strong>Délai de versement</strong> des fonds.",
       "<strong>Écosystème</strong> (facturation, caisse, boutique).",
       "Expérience de l'<strong>application</strong>."])
  +cta(["sumup","zettle"])
  +P("Pour aller plus loin : <a href=\"/guides/frais-sumup.html\">frais SumUp</a>, <a href=\"/guides/frais-zettle.html\">frais Zettle</a> et le <a href=\"/comparatifs/terminaux-paiement.html\">comparatif des TPE</a>."),
 faq=[("SumUp ou Zettle, lequel est le moins cher ?","Cela dépend de votre volume : comparez la commission et le prix du lecteur sur votre chiffre d'affaires réel."),
      ("Quelle différence entre SumUp et Zettle ?","Des solutions proches (sans abonnement, commission à la transaction) ; l'écosystème, le délai de versement et l'appli font la différence."),
      ("Les deux sont-elles sans engagement ?","Oui, ce sont des solutions sans abonnement ni engagement, adaptées aux petits volumes.")]),

add(slug="sumup-vs-flatpay",aff=["sumup","flatpay"],
 title="SumUp ou Flatpay : que choisir en 2027 ?",
 desc="SumUp vs Flatpay en 2027 : sans abonnement contre commission réduite, pour quel volume. Le comparatif clair pour choisir selon votre activité.",
 h1="SumUp ou Flatpay : que choisir ?",
 lead="Deux philosophies différentes : SumUp mise sur le sans-abonnement, Flatpay sur une commission réduite. Le bon choix dépend de votre volume.",
 body=H2("sumup","SumUp : la simplicité sans abonnement")
  +P("<strong>SumUp</strong> cible les petits volumes et la mobilité : on achète le lecteur, on paie une commission par transaction, sans frais fixes ni engagement.")
  +H2("flatpay","Flatpay : la commission réduite")
  +P("<strong>Flatpay</strong> s'adresse plutôt aux commerçants avec un <strong>volume régulier</strong>, avec une approche de commission compétitive. À comparer sur votre chiffre d'affaires réel.")
  +cta(["sumup","flatpay"])
  +P("Voir aussi <a href=\"/guides/flatpay-vs-achat-tpe.html\">Flatpay vs achat d'un TPE</a> et le <a href=\"/comparatifs/terminaux-paiement.html\">comparatif des TPE</a>."),
 faq=[("SumUp ou Flatpay ?","SumUp pour les petits volumes et la mobilité (sans abonnement) ; Flatpay plutôt pour un volume régulier avec une commission compétitive."),
      ("Flatpay est-il moins cher que SumUp ?","Cela dépend du volume : au-delà d'un certain chiffre d'affaires, une commission réduite peut l'emporter. Comparez sur vos chiffres."),
      ("Lequel choisir pour débuter ?","Pour débuter avec de petits volumes, une solution sans abonnement est souvent plus prudente.")]),

add(slug="delai-versement-tpe",aff=["sumup","flatpay"],
 title="Délai de versement d'un TPE : sous combien de temps est-on payé en 2027 ?",
 desc="Délai de versement d'un TPE en 2027 : sous combien de jours les fonds arrivent, ce qui l'influence, comment être payé plus vite. Le guide clair pour les commerçants.",
 h1="Délai de versement d'un TPE : quand est-on payé ?",
 lead="Encaisser, c'est bien ; être crédité vite, c'est mieux pour la trésorerie. Voici comment fonctionnent les délais de versement.",
 body=H2("principe","Comment ça marche")
  +P("Après un paiement par carte, les fonds sont <strong>versés sur votre compte</strong> après un délai qui dépend de la solution : de quelques jours ouvrés à un versement plus rapide selon l'offre et le compte associé.")
  +H2("facteurs","Ce qui influence le délai")
  +UL(["La <strong>solution</strong> choisie et ses options.",
       "Le <strong>jour</strong> de la transaction (week-end, jours fériés).",
       "Le <strong>compte</strong> de réception."])
  +cta(["sumup","flatpay"])
  +P("Voir aussi <a href=\"/guides/flatpay-delai-virement.html\">le délai de virement Flatpay</a>."),
 faq=[("Sous combien de temps est-on payé avec un TPE ?","Généralement quelques jours ouvrés, parfois plus rapidement selon la solution et le compte de réception."),
      ("Peut-on être payé plus vite ?","Certaines solutions proposent un versement accéléré ; vérifiez les options et leurs éventuels frais."),
      ("Le week-end ralentit-il le versement ?","Oui, les jours non ouvrés peuvent décaler la date de versement effective.")]),

add(slug="tpe-ou-paiement-smartphone",aff=["sumup","mypos"],
 title="TPE ou paiement sur smartphone : que choisir en 2027 ?",
 desc="TPE classique ou paiement par smartphone (Tap to Pay) en 2027 : différences, avantages, limites. Le guide pour choisir comment encaisser les cartes.",
 h1="TPE ou paiement sur smartphone : que choisir ?",
 lead="On peut désormais encaisser une carte sans terminal dédié, directement sur un smartphone compatible. Voici quand c'est pertinent.",
 body=H2("smartphone","Le paiement sur smartphone")
  +P("Certaines solutions permettent d'<strong>encaisser le sans-contact directement sur un smartphone</strong> compatible, via une application, sans lecteur séparé. Pratique pour démarrer ou pour une activité très mobile.")
  +H2("tpe","Le TPE dédié")
  +P("Un <strong>lecteur dédié</strong> reste plus robuste pour un usage intensif, accepte parfois plus de moyens de paiement et ne mobilise pas votre téléphone.")
  +H2("choisir","Lequel choisir ?")
  +P("Le smartphone pour <strong>démarrer sans investir</strong> ou pour l'itinérance ; le TPE dédié pour un <strong>usage régulier</strong> en point de vente.")
  +cta(["sumup","mypos"])
  +P("Voir aussi le comparatif <a href=\"/comparatifs/meilleur-tpe-mobile.html\">TPE mobile</a>."),
 faq=[("Peut-on encaisser une carte sans TPE ?","Oui, certaines solutions permettent d'encaisser le sans-contact directement sur un smartphone compatible, via une application."),
      ("TPE ou smartphone pour encaisser ?","Le smartphone pour démarrer ou l'itinérance ; un TPE dédié pour un usage régulier et intensif."),
      ("Le paiement sur smartphone est-il sûr ?","Oui lorsqu'il passe par une solution régulée ; vérifiez la compatibilité de votre téléphone.")]),

add(slug="comment-accepter-carte-bancaire-commerce",aff=["sumup","flatpay"],
 title="Comment accepter la carte bancaire dans son commerce en 2027 ?",
 desc="Accepter la carte bancaire dans son commerce en 2027 : solutions, étapes, coûts, sans-contact. Le guide pratique pour commencer à encaisser par carte.",
 h1="Comment accepter la carte bancaire dans son commerce ?",
 lead="Accepter la carte est devenu indispensable. Voici les solutions et les étapes pour commencer à encaisser simplement.",
 body=H2("solutions","Les solutions possibles")
  +UL(["<strong>Lecteur sans abonnement</strong> (simple, rapide à mettre en place).",
       "<strong>TPE avec abonnement</strong> (volume régulier).",
       "<strong>Paiement sur smartphone</strong> (démarrage, itinérance)."])
  +H2("etapes","Les étapes")
  +OL(["Choisir la solution adaptée à votre volume.",
       "Commander le lecteur et créer le compte.",
       "Activer et tester un premier encaissement.",
       "Vérifier le délai de versement sur votre compte."])
  +cta(["sumup","flatpay"])
  +P("Comparez dans notre <a href=\"/comparatifs/terminaux-paiement.html\">comparatif des TPE</a>."),
 faq=[("Comment commencer à accepter la carte ?","Choisir une solution adaptée à votre volume, commander le lecteur, créer le compte, puis tester un encaissement."),
      ("Faut-il un contrat bancaire pour encaisser la carte ?","Les solutions modernes (lecteurs sans abonnement) évitent souvent le contrat monétique classique."),
      ("Combien ça coûte d'accepter la carte ?","Un coût de lecteur et une commission par transaction, plus un éventuel abonnement selon la solution.")]),

add(slug="tpe-mobile-comment-ca-marche",aff=["sumup","mypos"],
 title="Le TPE mobile : comment ça marche en 2027 ?",
 desc="Le TPE mobile en 2027 : fonctionnement, connectivité 4G/Wi-Fi, autonomie, pour qui. Le guide pour encaisser partout, marchés, livraison, itinérance.",
 h1="Le TPE mobile : comment ça marche ?",
 lead="Marchés, livraison, foires, services à domicile : le TPE mobile permet d'encaisser partout. Voici son fonctionnement.",
 body=H2("principe","Le principe")
  +P("Un <strong>TPE mobile</strong> se connecte en <strong>4G, Wi-Fi ou Bluetooth</strong> (via un smartphone) et fonctionne sur batterie, pour encaisser hors d'un point de vente fixe.")
  +H2("pour-qui","Pour qui ?")
  +UL(["Commerçants sur <strong>marchés</strong> et foires.","<strong>Livraison</strong> et vente à domicile.","Artisans et services <strong>itinérants</strong>."])
  +cta(["sumup","mypos"])
  +P("Voir le comparatif <a href=\"/comparatifs/meilleur-tpe-mobile.html\">TPE mobile</a> et <a href=\"/comparatifs/tpe-4g.html\">TPE 4G</a>."),
 faq=[("Comment fonctionne un TPE mobile ?","Il se connecte en 4G, Wi-Fi ou Bluetooth et fonctionne sur batterie, pour encaisser en dehors d'un point de vente fixe."),
      ("Quel TPE pour un marché ?","Un TPE mobile autonome avec connectivité 4G est le plus adapté pour les marchés et foires."),
      ("Faut-il du Wi-Fi pour un TPE mobile ?","Non : les modèles 4G fonctionnent sans Wi-Fi ; certains passent aussi par le Bluetooth d'un smartphone.")]),

add(slug="tpe-pour-auto-entrepreneur-guide",aff=["sumup","flatpay"],
 title="Quel TPE pour un auto-entrepreneur en 2027 ? Le guide",
 desc="TPE pour auto-entrepreneur en 2027 : sans abonnement, commission, mobilité, facturation. Le guide pour choisir un terminal adapté à la micro-entreprise.",
 h1="Quel TPE pour un auto-entrepreneur ?",
 lead="En micro-entreprise, on cherche simplicité, coûts maîtrisés et souplesse. Voici comment choisir le bon terminal.",
 body=H2("besoins","Les besoins d'un auto-entrepreneur")
  +UL(["<strong>Pas de frais fixes</strong> inutiles : le sans-abonnement est souvent idéal.",
       "<strong>Mobilité</strong> pour les activités itinérantes.",
       "<strong>Simplicité</strong> de mise en route et de gestion."])
  +H2("conseil","Notre approche")
  +P("Pour un <strong>volume modéré</strong>, un lecteur sans abonnement (SumUp, Zettle) limite les coûts. Dès que le volume grimpe, une solution à commission réduite peut devenir intéressante.")
  +cta(["sumup","flatpay"])
  +P("Voir le comparatif <a href=\"/comparatifs/meilleur-tpe-auto-entrepreneur.html\">TPE auto-entrepreneur</a> et notre guide <a href=\"/guides/comment-devenir-auto-entrepreneur.html\">devenir auto-entrepreneur</a>."),
 faq=[("Quel TPE pour un auto-entrepreneur ?","Souvent un lecteur sans abonnement pour éviter les frais fixes, avec une bonne mobilité et une mise en route simple."),
      ("Un auto-entrepreneur peut-il encaisser par carte ?","Oui, sans difficulté, avec un lecteur sans abonnement ou une solution de paiement sur smartphone."),
      ("Faut-il un compte pro pour un TPE ?","Un compte dédié à l'activité est recommandé ; certaines solutions acceptent un compte au nom de l'activité.")]),

add(slug="tpe-sans-engagement-guide",aff=["sumup","flatpay"],
 title="TPE sans engagement : comment ça marche en 2027 ?",
 desc="TPE sans engagement en 2027 : principe, avantages, pour qui, différence avec l'abonnement. Le guide pour encaisser sans contrat qui enferme.",
 h1="TPE sans engagement : comment ça marche ?",
 lead="Beaucoup de commerçants veulent encaisser par carte sans se lier par un contrat long. Voici comment fonctionne le sans-engagement.",
 body=H2("principe","Le principe")
  +P("Un <strong>TPE sans engagement</strong> ne vous lie par aucune durée minimale : vous pouvez arrêter quand vous voulez. On paie généralement le lecteur une fois, puis une commission par transaction.")
  +H2("avantages","Les avantages")
  +UL(["Aucune <strong>durée imposée</strong>.","Idéal pour une activité <strong>saisonnière</strong> ou en test.","Pas de résiliation complexe."])
  +cta(["sumup","flatpay"])
  +P("Voir les comparatifs <a href=\"/comparatifs/tpe-sans-engagement.html\">TPE sans engagement</a> et <a href=\"/comparatifs/terminal-paiement-sans-abonnement.html\">sans abonnement</a>."),
 faq=[("C'est quoi un TPE sans engagement ?","Un terminal qu'on peut arrêter d'utiliser quand on veut, sans durée minimale ni contrat long."),
      ("Sans engagement veut dire gratuit ?","Non : on paie souvent le lecteur et une commission par transaction, mais sans contrat qui enferme."),
      ("Pour qui le sans-engagement ?","Les activités saisonnières, en test, ou les commerçants qui veulent garder leur liberté.")]),

add(slug="tpe-pour-restaurant-guide",aff=["sumup","flatpay"],
 title="Quel TPE pour un restaurant en 2027 ? Le guide",
 desc="TPE pour restaurant en 2027 : pourboire, paiement à table, addition partagée, fiabilité. Le guide pour choisir un terminal adapté à la restauration.",
 h1="Quel TPE pour un restaurant ?",
 lead="En restauration, le terminal doit gérer le pourboire, le paiement à table et les coups de feu sans faillir. Voici les critères.",
 body=H2("besoins","Les besoins spécifiques")
  +UL(["Gestion du <strong>pourboire</strong> au moment du paiement.",
       "<strong>Paiement à table</strong> (terminal mobile).",
       "<strong>Fiabilité</strong> et rapidité en service.",
       "Parfois <strong>addition partagée</strong>."])
  +H2("conseil","Notre approche")
  +P("Un <strong>terminal mobile fiable</strong>, avec gestion du pourboire et bonne autonomie, est la base. Pour un volume élevé, une commission réduite fait la différence sur l'année.")
  +cta(["sumup","flatpay"])
  +P("Voir les comparatifs <a href=\"/comparatifs/meilleur-tpe-restaurant.html\">TPE restaurant</a>, <a href=\"/comparatifs/terminal-paiement-restaurant.html\">terminal restaurant</a> et <a href=\"/comparatifs/tpe-pourboire.html\">TPE pourboire</a>."),
 faq=[("Quel TPE pour un restaurant ?","Un terminal mobile fiable gérant le pourboire et le paiement à table, avec une commission adaptée au volume."),
      ("Un TPE gère-t-il le pourboire ?","Oui, de nombreux terminaux proposent l'ajout d'un pourboire au moment du paiement."),
      ("Faut-il un TPE mobile en restauration ?","Le paiement à table améliore l'expérience client et la rotation ; un terminal mobile est alors recommandé.")]),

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
<nav class="nav"></nav><div class="header-cta"><a href="/comparatifs/terminaux-paiement.html" class="btn-primary">Comparatif TPE →</a></div>
</div></div></header>
<div class="article-header"><div class="container-article">
  <div class="article-breadcrumb"><a href="/index.html">Accueil</a><span>/</span><a href="/guides/">Guides</a><span>/</span>Paiement &amp; TPE</div>
  <h1>{html.escape(d['h1'])}</h1>
  <p class="updated">🗓️ Mis à jour le {DISP} — par l'équipe Selectum</p>
</div></div>
<div class="container-article"><div class="article-body" style="max-width:880px;margin:0 auto;">
  <div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum peut percevoir une commission via les liens partenaires, sans surcoût pour vous. Voir notre <a href="/methodologie.html">méthodologie</a>.</div>
  <p class="intro" style="font-size:1.12rem;color:var(--gray-700);">{html.escape(d['lead'])}</p>
  {d['body']}
  <div class="faq"><h2>❓ Questions fréquentes</h2>{faqh}</div>
  <div class="rel-links"><h2>💡 À lire aussi sur les TPE</h2><div class="rel-list">
    <a href="/comparatifs/terminaux-paiement.html" class="rel-chip">Comparatif des TPE →</a>
    <a href="/comparatifs/frais-tpe-comparatif.html" class="rel-chip">Comparatif des frais de TPE →</a>
    <a href="/comparatifs/terminal-paiement-sans-abonnement.html" class="rel-chip">TPE sans abonnement →</a>
    <a href="/code-promo/sumup.html" class="rel-chip">Offre SumUp →</a>
  </div></div>
</div></div>
<footer class="footer"><div class="container"><div class="footer-bottom" style="border-top:none;padding:24px 0;">
<p>© 2026 Selectum — Un service de HALBC SAS. <a href="/mentions-legales.html" style="color:var(--gray-500)">Mentions légales</a> · <a href="/a-propos.html" style="color:var(--gray-500)">À propos</a> · <a href="/politique-confidentialite.html" style="color:var(--gray-500)">Confidentialité</a> · <a href="/code-promo.html" style="color:var(--gray-500)">Codes promo</a> · <a href="/guides.html" style="color:var(--gray-500)">Guides</a></p>
</div></div></footer></body></html>'''

os.makedirs("guides",exist_ok=True)
created=[]
for d in T:
    f=f"guides/{d['slug']}.html"
    if os.path.exists(f): continue
    open(f,"w",encoding="utf-8").write(page(d)); created.append(d['slug'])
    if len(created)>=CAP: break
print(f"articles TPE publiés ce passage : {len(created)} (cap {CAP})")
for s in created: print("  +",s)
print("sujets TPE encore en réserve :", len([d for d in T if not os.path.exists(f"guides/{d['slug']}.html")]))
