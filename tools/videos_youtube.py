#!/usr/bin/env python3
"""Vidéos YouTube Selectum intégrées dans les pages utiles (jamais dans un comparatif principal). Idempotent.

    python3 tools/videos_youtube.py      (depuis la racine du repo)

Chaque bloc : titre, une phrase, le lecteur (youtube-nocookie, chargé à la demande), et des liens internes vers le
comparatif principal, le simulateur et les pages où sont les autres vidéos (maillage).
Une vidéo déjà publiée est intégrée directement, avec ses données VideoObject. Une vidéo programmée est posée
masquée : le bloc s'affiche tout seul à l'heure de publication. Relancer le script après une publication ajoute
les données VideoObject. Pour ajouter une vidéo : une ligne dans VIDEOS.
"""
import datetime, html, json, os, re

PARIS = datetime.timezone(datetime.timedelta(hours=1))
MERE = ("/comparatifs/terminaux-paiement.html", "le comparatif complet des terminaux de paiement")
SIMU = ("/outils/calculateur-cout-tpe.html", "le simulateur de coût d'un TPE")
CHAINE = "https://www.youtube.com/@Selectum_compare"
INTERDITES = {"comparatifs/terminaux-paiement.html", "comparatifs/comptes-pro.html", "comparatifs/terminal-paiement.html"}

VIDEOS = [  # id, format, publication (heure de Paris), titre affiché, phrase, pages, lien « à lire »
 dict(id="M7ubJ5GfOC8", date="2026-12-18T18:00", titre="Meilleur TPE 2027 : 5 terminaux comparés", texte="SumUp, Qonto, PayPal Zettle, myPOS et Flatpay : tarifs officiels et coût réel selon le montant encaissé.",
      pages=["guides/comment-choisir-son-tpe.html", "comparatifs/tpe-petit-commerce.html", "guides/comment-accepter-carte-bancaire-commerce.html"]),
 dict(id="cCx8Fbc8qck", date="2026-12-19T18:00", titre="SumUp ou myPOS : lequel est le moins cher ?", texte="Commission, abonnement, versement et matériel : les deux terminaux comparés formule par formule.",
      pages=["comparatifs/sumup-vs-mypos.html", "comparatifs/meilleur-tpe-mobile.html"]),
 dict(id="slMfLy4N-I0", date="2026-12-20T18:00", titre="SumUp : quel abonnement choisir ?", texte="Sans abonnement, Plus ou Max : les deux seuils de chiffre d'affaires à partir desquels l'abonnement devient rentable.",
      pages=["avis/sumup.html", "guides/frais-sumup.html", "guides/sumup.html"]),
 dict(id="ySFLuYYoQtE", date="2026-12-21T18:00", titre="TPE sans abonnement : le moins cher", texte="Pour les auto-entrepreneurs et les activités qui démarrent : la commission de chaque offre sans abonnement et le prix du boîtier.",
      pages=["comparatifs/tpe-sans-abonnement.html", "comparatifs/terminal-paiement-sans-abonnement.html", "comparatifs/meilleur-tpe-auto-entrepreneur.html", "guides/tpe-pour-auto-entrepreneur-guide.html"]),
 dict(id="_ZtE-DQkweg", date="2026-12-22T18:00", titre="Frais de TPE : combien pour 5 000 € encaissés par mois ?", texte="Le calcul complet, formule par formule : sans abonnement, avec un abonnement à 19 €, avec le terminal d'un compte pro.",
      pages=["comparatifs/frais-tpe-comparatif.html", "guides/frais-tpe-comment-ca-marche.html", "outils/calculateur-cout-tpe.html"]),
 dict(id="X4ro9QNs-X8", date="2026-12-23T18:00", titre="myPOS : One, Plus ou Pro ?", texte="Les trois formules myPOS et la bonne formule selon votre chiffre d'affaires.",
      pages=["avis/mypos.html", "guides/mypos.html"]),
 dict(id="Lmim2dCmSAw", date="2026-12-24T18:00", titre="PayPal Zettle : avis et tarifs 2027", texte="Un taux unique, sans abonnement ni engagement : pour qui PayPal Zettle est-il vraiment rentable ?",
      pages=["avis/zettle.html", "guides/frais-zettle.html", "guides/zettle.html"]),
 dict(id="MC4BwGl_LpE", date="2026-12-25T18:00", titre="Terminal de paiement Qonto : avis et tarifs 2027", texte="Commission, compte pro, boîtier : ce que coûte vraiment le terminal Qonto.",
      pages=["guides/compte-pro-avec-terminal-de-paiement.html", "comparatifs/meilleur-tpe-pme.html"]),
 dict(id="Fun-JSGTp3E", date="2026-12-26T18:00", titre="Qonto ou SumUp : quel terminal coûte le moins cher ?", texte="La banque pro face au spécialiste du paiement : les deux terminaux comparés selon le montant encaissé.",
      pages=["comparatifs/alternative-sumup.html", "comparatifs/meilleur-tpe-pas-cher.html"]),
 dict(id="LdPBwkokLdk", court=True, date="2026-12-22T12:00", titre="Encaisser par carte sans TPE : combien ça coûte ?", texte="Le coût de l'encaissement sur smartphone, en moins d'une minute.",
      pages=["comparatifs/encaisser-sans-tpe.html", "guides/tpe-ou-paiement-smartphone.html"]),
 dict(id="xIbZZe7zpLQ", court=True, date="2026-12-21T12:00", titre="TPE : à partir de quand l'abonnement est rentable ?", texte="Le seuil d'encaissements à partir duquel un abonnement coûte moins que la commission seule.",
      pages=["guides/tpe-avec-ou-sans-abonnement.html"]),
]
NOMS = {  # libellé des liens internes entre pages à vidéo
 "comparatifs/sumup-vs-mypos.html": "SumUp ou myPOS", "avis/sumup.html": "avis SumUp", "comparatifs/tpe-sans-abonnement.html": "TPE sans abonnement", "comparatifs/frais-tpe-comparatif.html": "frais de TPE comparés",
 "avis/mypos.html": "avis myPOS", "avis/zettle.html": "avis PayPal Zettle", "guides/compte-pro-avec-terminal-de-paiement.html": "compte pro avec terminal de paiement", "guides/comment-choisir-son-tpe.html": "comment choisir son TPE",
 "comparatifs/encaisser-sans-tpe.html": "encaisser sans TPE", "comparatifs/alternative-sumup.html": "alternatives à SumUp", "guides/tpe-avec-ou-sans-abonnement.html": "TPE avec ou sans abonnement"}


def bloc(v, page, publie):
    iso = v["date"] + ":00+01:00"; src = "https://www.youtube-nocookie.com/embed/%s" % v["id"]
    autres = [p for p in NOMS if p != page and p not in v["pages"]]
    i = sorted(NOMS).index(page) if page in NOMS else sum(map(ord, page))
    choix = [autres[(i + k * 3) % len(autres)] for k in range(2)]
    liens = ['<a href="%s">%s</a>' % MERE] + ([] if page == SIMU[0].lstrip("/") else ['<a href="%s">%s</a>' % SIMU]) + ['<a href="/%s">%s</a>' % (p, NOMS[p]) for p in dict.fromkeys(choix)]
    cadre = ("max-width:320px;margin:14px auto;" if v.get("court") else "margin:14px 0;")
    ratio = "177.78%" if v.get("court") else "56.25%"
    iframe = ('<iframe %s="%s" title="%s" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" '
              'style="position:absolute;top:0;left:0;width:100%%;height:100%%;border:0;"></iframe>' % ("src" if publie else "data-src", src, html.escape(v["titre"], quote=True)))
    h = ('<!--video-yt-->\n<section class="video-yt" id="video"%s>\n<h2>🎬 En vidéo : %s</h2>\n<p>%s</p>\n'
         '<div style="%s"><div style="position:relative;padding-bottom:%s;height:0;overflow:hidden;border-radius:14px;background:#0f172a;">%s</div></div>\n'
         '<p style="font-size:.95rem;">À voir aussi : %s · <a href="%s" target="_blank" rel="noopener">la chaîne YouTube Selectum</a></p>\n</section>\n'
         % ("" if publie else ' data-publie="%s" hidden' % iso, html.escape(v["titre"]), html.escape(v["texte"]), cadre, ratio, iframe, " · ".join(liens), CHAINE))
    if publie:
        ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": v["titre"], "description": v["texte"], "thumbnailUrl": "https://i.ytimg.com/vi/%s/hqdefault.jpg" % v["id"],
              "uploadDate": iso, "embedUrl": src, "contentUrl": "https://www.youtube.com/watch?v=%s" % v["id"], "publisher": {"@type": "Organization", "name": "Selectum"}}
        h += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
    else:  # affichage automatique à l'heure de publication
        h += ('<script>(function(){var s=document.currentScript.previousElementSibling;if(s&&new Date()>=new Date(s.getAttribute("data-publie"))){var f=s.querySelector("iframe");'
              'f.src=f.getAttribute("data-src");s.hidden=false;}})();</script>\n')
    return h + "<!--/video-yt-->\n"


def poser(page, b):
    t = open(page, encoding="utf-8").read()
    t = re.sub(r"<!--video-yt-->.*?<!--/video-yt-->\n", "", t, flags=re.S)
    for repere in ('<div class="faq">', '<div class="faq"', '<div class="rel-links">'):
        i = t.find(repere, t.find("<h1"))
        if i > 0: break
    else:
        raise SystemExit("pas de repère d'insertion dans " + page)
    open(page, "w", encoding="utf-8").write(t[:i] + b + t[i:])


if __name__ == "__main__":
    now = datetime.datetime.now(PARIS); vus = set(); n = [0, 0]
    for v in VIDEOS:
        publie = datetime.datetime.fromisoformat(v["date"]).replace(tzinfo=PARIS) <= now
        for p in v["pages"]:
            assert os.path.exists(p), p
            assert p not in INTERDITES and p not in vus, p
            vus.add(p); poser(p, bloc(v, p, publie)); n[0 if publie else 1] += 1
    print("vidéos : %d pages avec une vidéo publiée, %d pages avec une vidéo programmée (affichage automatique)" % tuple(n))
