#!/usr/bin/env python3
"""Comptes pro : comparatif principal étoffé et pages filles remises à jour (21/12/2026). Idempotent.

    python3 tools/comptes_pro_plus.py      (depuis la racine du repo)

Grilles Qonto, Shine et Finom revérifiées sur les pages officielles le 21/12/2026 (prix HT, facturation annuelle).
- comparatifs/comptes-pro.html : sommaire, coût selon le nombre d'opérations, seuils de bascule, tableau par
  statut, questions chiffrées, dates, mention de transparence ;
- pages filles : classement repris de la page principale (Blank a fermé), tableau de coût, lien vers la page mère.
Tous les coûts sont calculés : prix de la formule + opérations hors forfait.
"""
import json, re

MAIN = "comparatifs/comptes-pro.html"
DATE = "21 décembre 2026"
FILLES = {
    "comparatifs/meilleur-compte-pro.html": None,
    "comparatifs/banque-pro-en-ligne.html": None,
    "comparatifs/compte-pro-auto-entrepreneur.html": "ae",
    "comparatifs/compte-pro-sasu.html": "societe",
    "comparatifs/compte-pro-sas.html": "societe",
}
# (formule, prix HT/mois en annuel, opérations SEPA incluses, prix de l'opération au-delà)
GRILLES = {
    "Qonto": [("Basic", 9, 30, 0.20), ("Smart", 19, 100, 0.20), ("Premium", 39, 200, 0.10), ("Essential", 49, 250, 0.15), ("Business", 109, 500, 0.15), ("Enterprise", 199, 10000, 0.10)],
    "Shine": [("Free", 0, 3, 0.50), ("Start", 9, 30, 0.20), ("Plus", 20, 150, 0.20), ("Business", 45, 300, 0.20)],
}
ATTENDU = ["Basic</td><td>9 €", "Smart</td><td>19 €", "Premium</td><td>39 €", "Start</td><td>9 €", "Plus</td><td>20 €", "Business</td><td>45 €"]
NOTICE = ('<div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum est rémunéré par certaines des marques présentées, sous forme de commission ou de partenariat commercial. '
          'Les notes sont établies selon notre <a href="/methodologie.html">méthodologie</a>.</div>')
JSON_LD = r'<script type="application/ld\+json">(.*?)</script>'


def eur(x):
    s = ("%.2f" % x).replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def cout(marque, n):
    f, c = min(((p[0], p[1] + max(0, n - p[2]) * p[3]) for p in GRILLES[marque]), key=lambda x: x[1])
    return f, round(c + 1e-9, 2)


def seuil(a, b):
    """Nombre d'opérations à partir duquel la formule b devient moins chère que la formule a."""
    n = a[2]
    while a[1] + max(0, n - a[2]) * a[3] <= b[1] + max(0, n - b[2]) * b[3] and n < 100000:
        n += 1
    return n


def tableau():
    lig = ""
    for n in (3, 10, 20, 30, 50, 80, 120, 200, 300, 500):
        (fq, cq), (fs, cs) = cout("Qonto", n), cout("Shine", n)
        best = "Égalité" if abs(cq - cs) < 0.005 else ("Shine" if cs < cq else "Qonto")
        lig += "<tr><td><strong>%d</strong></td><td>%s (%s)</td><td>%s (%s)</td><td>%s</td></tr>" % (n, eur(cq), fq, eur(cs), fs, best)
    return ('<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Virements et prélèvements SEPA par mois</th><th>Qonto</th><th>Shine</th><th>Le moins cher</th></tr></thead><tbody>%s</tbody></table></div>\n' % lig)


def bloc_plus():
    q, s = GRILLES["Qonto"], GRILLES["Shine"]
    return ("<!--cp-plus-->\n"
        '      <h2 id="seuils">📊 Quel compte pro est le moins cher selon votre nombre d\'opérations ?</h2>\n'
        '      <p>Qonto et Shine facturent à l\'opération : une formule, un nombre de virements et prélèvements SEPA inclus, puis un prix à l\'unité. Le tableau retient pour chacun la formule la moins chère à chaque volume, opérations hors forfait comprises.</p>\n      '
        + tableau() +
        '      <p style="color:var(--gray-500);font-size:.85rem;">Prix HT par mois en facturation annuelle, grilles officielles vérifiées le %s. Le calcul porte sur les opérations SEPA seules : le nombre de cartes, d\'utilisateurs et les options peuvent justifier une formule supérieure.</p>\n'
        '      <h3>Les seuils de bascule</h3>\n      <ul>\n'
        '      <li><strong>Shine Free</strong> (0 €, 3 opérations puis 0,50 € HT) reste le moins cher jusqu\'à %d opérations par mois ; à partir de <strong>%d opérations</strong>, Shine Start (9 € HT) coûte moins.</li>\n'
        '      <li><strong>Shine Start</strong> cède la place à Shine Plus (20 € HT, 150 opérations) à partir de <strong>%d opérations</strong>, et Plus à Business (45 € HT, 300 opérations) à partir de %d.</li>\n'
        '      <li><strong>Qonto Basic</strong> (9 € HT, 30 opérations puis 0,20 €) cède la place à Qonto Smart (19 € HT, 100 opérations) à partir de <strong>%d opérations</strong> ; Smart à Premium (39 € HT, 200 opérations puis 0,10 €) à partir de %d.</li>\n'
        '      <li><strong>Jusqu\'à 30 opérations</strong>, Qonto Basic et Shine Start sont à égalité à 9 € HT. De 31 à 85 opérations, ils restent à égalité. Ensuite Shine est moins cher (%s contre %s à 120 opérations, %s contre %s à 300), puis Qonto repasse devant à fort volume (%s contre %s à 500 opérations).</li>\n'
        '      <li><strong>Finom</strong> ne compte pas les opérations mais le montant des virements sortants : gratuits jusqu\'à 2 500 € par mois en Solo (0 €), 25 000 € en Basic (17 € HT), 50 000 € en Smart (37 € HT).</li>\n      </ul>\n'
        '      <h2 id="statuts">🧾 Quel compte pro pour quel statut ?</h2>\n'
        '      <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Statut</th><th>Ce qui compte</th><th>Les chiffres à connaître</th><th>Notre page</th></tr></thead><tbody>'
        '<tr><td><strong>Auto-entrepreneur</strong></td><td>Un compte dédié devient obligatoire au-delà de 10 000 € de chiffre d\'affaires deux années de suite. Peu d\'opérations : une formule à 0 € peut suffire.</td><td>Shine Free : 0 €, 3 opérations incluses. Finom Solo : 0 €, virements sortants gratuits jusqu\'à 2 500 € par mois. Qonto Basic et Shine Start : 9 € HT, 30 opérations.</td><td><a href="/comparatifs/compte-pro-auto-entrepreneur.html">Compte pro auto-entrepreneur</a></td></tr>'
        '<tr><td><strong>SASU, EURL</strong></td><td>Le dépôt de capital et l\'attestation, nécessaires à l\'immatriculation.</td><td>Dépôt de capital : 69 € chez Qonto ; pack dès 69 € HT chez Shine, ou dès 108 € HT avec 12 mois de compte ; gratuit en agence chez Pro by Crédit Agricole.</td><td><a href="/comparatifs/compte-pro-sasu.html">Compte pro pour SASU</a></td></tr>'
        '<tr><td><strong>SAS, SARL avec associés ou salariés</strong></td><td>Le nombre de cartes et d\'accès inclus.</td><td>Qonto Essential (49 € HT) : 5 cartes physiques, utilisateurs illimités, 250 opérations. Shine Business (45 € HT) : 5 cartes, accès illimités, 300 opérations.</td><td><a href="/comparatifs/compte-pro-sas.html">Compte pro pour SAS</a></td></tr>'
        '<tr><td><strong>Commerçant qui encaisse par carte</strong></td><td>Le coût du terminal ajouté à celui du compte.</td><td>Terminal Qonto : 0,7 %% par paiement, avec un compte dès 9 € HT par mois.</td><td><a href="/comparatifs/terminaux-paiement.html">Comparatif des terminaux de paiement</a></td></tr>'
        '</tbody></table></div>\n      <!--/cp-plus-->\n'
        % (DATE, seuil(s[0], s[1]) - 1, seuil(s[0], s[1]), seuil(s[1], s[2]), seuil(s[2], s[3]), seuil(q[0], q[1]), seuil(q[1], q[2]),
           eur(cout("Shine", 120)[1]), eur(cout("Qonto", 120)[1]), eur(cout("Shine", 300)[1]), eur(cout("Qonto", 300)[1]), eur(cout("Qonto", 500)[1]), eur(cout("Shine", 500)[1])))


def questions():
    q, s = GRILLES["Qonto"], GRILLES["Shine"]
    return [("À partir de combien d'opérations faut-il passer de Qonto Basic à Qonto Smart ?", "À partir de %d virements et prélèvements SEPA par mois. En dessous, Basic (9 € HT, 30 opérations puis 0,20 €) reste moins cher ; au-delà, Smart (19 € HT, 100 opérations) l'emporte." % seuil(q[0], q[1])),
            ("Shine Free ou Shine Start ?", "Shine Free (0 €, 3 opérations puis 0,50 € HT) est moins cher jusqu'à %d opérations par mois. À partir de %d, Shine Start (9 € HT, 30 opérations, 1 carte physique) coûte moins." % (seuil(s[0], s[1]) - 1, seuil(s[0], s[1]))),
            ("Combien coûte un compte pro pour 50 opérations par mois ?", "%s HT chez Qonto (%s) et %s HT chez Shine (%s), opérations hors forfait comprises." % (eur(cout("Qonto", 50)[1]), cout("Qonto", 50)[0], eur(cout("Shine", 50)[1]), cout("Shine", 50)[0]))]


def faq_ld(t, ajout):
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") != "FAQPage": return x.group(0)
        d["mainEntity"] += [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in ajout]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    return re.sub(JSON_LD, ld, t, count=0, flags=re.S)


# Comptes comparés mais pas encore notés (la méthodologie demande un parcours réel) : listés par prix d'entrée croissant.
# Faits repris du tableau « 10 comptes sur 8 critères » de la page (grilles officielles relevées le 18/12/2026).
AUTRES = [
    ("Wise Business", "wise.png", "/go/wise-business", "https://wise.com/fr/pricing/business", "Compte multidevise sans abonnement : virements dès 0,2 % selon la devise, conversion dès 0,2 %.", ["Multidevise", "Sans abonnement"], "0 € par mois · 60 € à l'ouverture"),
    ("Vivid Business", "vivid.png", "/go/vivid-business", "https://vivid.money/fr-fr/business/plans/", "Virements SEPA sortants gratuits, cartes virtuelles et physiques gratuites, facturation incluse.", ["Indépendants", "Facturation"], "Standard 0 € · Prime 6,90 €"),
    ("Revolut Business", "revolut.png", "/go/revolut-business", None, "10 virements domestiques par mois puis 0,20 €, change au taux interbancaire jusqu'à 1&nbsp;000&nbsp;€ par mois.", ["International", "Équipe"], "Basique 10 € par mois"),
    ("Pro by Crédit Agricole", None, "/go/pro-credit-agricole", "https://pro.credit-agricole.fr/tarifs", "Compte en ligne adossé aux agences : dépôt de capital gratuit, chèques et espèces en agence.", ["Agences", "Dépôt de capital"], "Liberté 10 € · Essentiel 25 €"),
    ("Hello bank! Pro", "hellobank.png", "/go/hello-bank-pro", "https://www.hellobankpro.fr/", "Virements et prélèvements illimités en France, chèques et espèces dans les automates BNP Paribas.", ["Indépendants", "Chèques et espèces"], "Offre unique 10,90 € HT"),
    ("Manager.one", None, "/go/manager-one", "https://www.manager.one/fr/tarifs/", "100 virements SEPA sortants par mois, cartes illimitées, compte de dépôt de capital inclus.", ["Forfait unique", "Cartes illimitées"], "Prix sur demande"),
    ("Memo Bank", None, "/go/memo-bank", "https://memo.bank/tarifs", "Banque pour PME et ETI, tarification selon les volumes.", ["PME et ETI"], "Dès 449 € HT par mois"),
]
NOTE_RANG = ('<p class="rank-note" data-cp="1" style="font-size:.85rem;color:var(--gray-500);margin-top:12px;">Les trois premiers comptes sont notés selon notre <a href="/methodologie.html">méthodologie</a>. '
             'Les comptes 4 à 10 ont été comparés sur leurs grilles officielles mais ne sont pas encore notés : ils sont listés par prix d\'entrée croissant, sans ordre de préférence.</p>')


def cartes_autres(t):
    """Ajoute les cartes 4 à 10 dans le classement de la page principale, et leurs liens /go/."""
    cartes = "<!--cp-cartes-->"
    for i, (nom, logo, go, url, desc, tags, prix) in enumerate(AUTRES, 4):
        img = ('<img width="104" height="60" src="/assets/logos/%s" alt="%s" loading="lazy">' % (logo, nom)) if logo else ('<span style="font-weight:800;font-size:.95rem;color:var(--gray-900);text-align:center;line-height:1.2;">%s</span>' % nom)
        cartes += ('<div class="offer-card">\n          <div class="offer-rank">%d</div>\n          <div class="offer-logo brand">%s</div>\n          <div class="offer-info">\n            <div class="offer-name">%s</div>\n            <div class="offer-desc">%s</div>\n'
                   '            <div class="offer-tags">%s<span class="offer-tag price-tag">💶 %s</span></div>\n          </div>\n'
                   '          <div class="offer-score-mini"><span style="font-size:.8rem;">Non noté</span></div><div class="offer-buy"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a></div>\n        </div>'
                   % (i, img, nom, desc, "".join('<span class="offer-tag">%s</span>' % x for x in tags), prix, go))
    cartes += "<!--/cp-cartes-->"
    t = re.sub(r"<!--cp-cartes-->.*?<!--/cp-cartes-->", "", t, flags=re.S)
    t = re.sub(r'\s*<p class="rank-note" data-cp="1".*?</p>', "", t, flags=re.S)
    m = re.search(r'(</div>)(</div>)(\s*)(?=<h2 id="tableau">)', t)
    t = t[:m.start(2)] + cartes + m.group(2) + "\n      " + NOTE_RANG + m.group(3) + t[m.end():]
    noms = [x.strip() for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', t[t.index('<div class="offers-list">'):t.index('<h2 id="tableau">')])]
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") != "ItemList": return x.group(0)
        d["itemListElement"] = [{"@type": "ListItem", "position": i, "name": n} for i, n in enumerate(noms, 1)]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(JSON_LD, ld, t, flags=re.S)
    r = open("_redirects", encoding="utf-8").read()
    for nom, logo, go, url, *_ in AUTRES:
        if url and not re.search(r"^%s\s" % re.escape(go), r, re.M):
            r = r.rstrip("\n") + "\n%-22s %s 302\n" % (go, url)
    open("_redirects", "w", encoding="utf-8").write(r)
    return t


def principale():
    t = open(MAIN, encoding="utf-8").read()
    manque = [x for x in ATTENDU if x not in re.sub(r"\s+", " ", t).replace("</td> <td>", "</td><td>")]
    if manque: raise SystemExit("Grille de la page principale différente de tools/comptes_pro_plus.py : " + " | ".join(manque))
    plus = bloc_plus()
    if "<!--cp-plus-->" in t:
        t = re.sub(r"<!--cp-plus-->.*?<!--/cp-plus-->\n", lambda x: plus, t, flags=re.S)
    else:
        t = t.replace('<h2 id="comparatif-detaille">', plus + '      <h2 id="comparatif-detaille">', 1)
    if 'data-sommaire="1"' not in t:
        t = t.replace('<div id="en-bref"', '<p data-sommaire="1" style="font-size:.9rem;color:var(--gray-600);"><strong>Sur cette page :</strong> <a href="#classement">classement</a> · <a href="#tableau">tarifs par formule</a> · <a href="#simulation-cout">coût par profil</a> · <a href="#seuils">le moins cher selon le volume</a> · <a href="#statuts">par statut</a> · <a href="#comparatif-detaille">10 comptes sur 8 critères</a> · <a href="#sources">sources</a></p>\n      <div id="en-bref"', 1)
    t = re.sub(r'<div class="affiliate-notice">.*?</div>', lambda x: NOTICE, t, count=1, flags=re.S)
    t = t.replace("Tableau comparatif des tarifs (vérifié le 18 décembre 2026)", "Tableau comparatif des tarifs (vérifié le %s)" % DATE)
    t = t.replace("Tarifs relevés sur les grilles officielles le 18 décembre 2026", "Tarifs Qonto, Shine et Finom vérifiés sur les grilles officielles le %s" % DATE)
    t = t.replace("Tarifs par formule relevés sur les grilles officielles le 18 décembre 2026.", "Tarifs par formule vérifiés sur les grilles officielles le %s." % DATE)
    t = re.sub(r'(<p class="updated">🗓️ Mis à jour le )[^—<]*', r"\g<1>%s " % DATE, t, count=1)
    note = " Finom vend aussi deux formules pour les équipes, Pro (119 € HT par mois) et Grow (249 € HT par mois) ; en paiement mensuel, Basic passe à 21 € HT et Smart à 45 € HT."
    if "Grow (249 €" not in t:
        t = t.replace("Finom 30 jours d'essai sur ses formules payantes.", "Finom 30 jours d'essai sur ses formules payantes." + note, 1)
        t = t.replace("vérifiés le <strong>18 décembre 2026</strong>, hors taxes.", "vérifiés le <strong>18 décembre 2026</strong>, hors taxes ; Qonto, Shine et Finom revérifiés le <strong>%s</strong>." % DATE, 1)
    ajout = [(a, b) for a, b in questions() if a not in t]
    if ajout:
        m = re.search(r'<div class="faq"><h2>❓ Questions fréquentes</h2>', t)
        items = "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % x for x in ajout)
        t = t[:m.end()] + items + t[m.end():]
        t = faq_ld(t, ajout)
    t = cartes_autres(t)
    open(MAIN, "w", encoding="utf-8").write(t)
    return t


def filles(t_main):
    bloc = re.search(r'<div id="en-bref".*?(?=\s*<h2 id="tableau">)', t_main, re.S).group(0)
    noms = [x.strip() for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', bloc)]
    for f, kind in FILLES.items():
        t = open(f, encoding="utf-8").read()
        extra = ('<!--cp-fille-->\n<h2 id="cout">Coût selon le nombre d\'opérations</h2>\n<p>Coût mensuel HT de Qonto et de Shine selon le nombre de virements et prélèvements SEPA, avec la formule la moins chère à chaque volume. Finom compte en montant : virements sortants gratuits jusqu\'à 2 500 € par mois en Solo (0 €), 25 000 € en Basic (17 € HT).</p>\n'
                 + tableau()
                 + ('<p><strong>Dépôt de capital :</strong> 69 € chez Qonto ; pack dès 69 € HT chez Shine, ou dès 108 € HT avec 12 mois de compte. Le certificat de dépôt est exigé pour l\'immatriculation de la société.</p>\n' if kind == "societe" else "")
                 + ('<p><strong>Auto-entrepreneur :</strong> un compte dédié devient obligatoire au-delà de 10 000 € de chiffre d\'affaires deux années de suite. Deux formules sont à 0 € par mois : Shine Free (3 opérations incluses) et Finom Solo.</p>\n' if kind == "ae" else "")
                 + '<p style="color:var(--gray-600);font-size:.9rem;">Grilles officielles vérifiées le %s. Les dix comptes comparés sur huit critères, les sources et la simulation par profil sont dans le <a href="/comparatifs/comptes-pro.html">comparatif complet des comptes pro</a>.</p>\n<!--/cp-fille-->\n' % DATE)
        t = re.sub(r"<!--cp-fille-->.*?<!--/cp-fille-->\n", "", t, flags=re.S)
        t = re.sub(r'<div id="en-bref".*?(?=<div class="faq">)', lambda x: bloc + "\n" + extra, t, count=1, flags=re.S)
        t = re.sub(r'<div class="affiliate-notice">.*?</div>', lambda x: NOTICE, t, count=1, flags=re.S)
        t = re.sub(r'(<p class="updated">🗓️ Mis à jour le )[^—<]*', r"\g<1>%s " % DATE, t, count=1)
        t = t.replace("Qonto, Shine et Blank proposent", "Qonto et Shine proposent")
        def ld(x):
            try: d = json.loads(x.group(1))
            except Exception: return x.group(0)
            if d.get("@type") == "ItemList":
                d["itemListElement"] = [{"@type": "ListItem", "position": i, "name": n} for i, n in enumerate(noms, 1)]
                return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
            return x.group(0)
        t = re.sub(JSON_LD, ld, t, flags=re.S)
        open(f, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    filles(principale())
    print("comptes pro : page principale étoffée, %d pages filles mises à jour" % len(FILLES))
