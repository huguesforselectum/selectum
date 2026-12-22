#!/usr/bin/env python3
"""Flatpay retiré des deux classements « sans abonnement » (décision de Hugues, 22/12/2026). Idempotent.

    python3 tools/tpe_sans_abonnement.py      (depuis la racine du repo)

- comparatifs/tpe-sans-abonnement.html : Flatpay (1er) retiré, SumUp passe en tête, « top 4 » devient « top 3 » ;
- comparatifs/terminal-paiement-sans-abonnement.html : Flatpay (4e) retiré ;
- landings lp/ correspondantes régénérées ; sur les landings où Flatpay reste n°1, la ligne
  « ✓ Sans engagement » est retirée (son contrat engage 36 mois).
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_landings as L

MAJ = "22 décembre 2026"
EXT = 'target="_blank" rel="sponsored nofollow noopener"'


def lire(f): return open(f, encoding="utf-8").read()
def ecrire(f, t): open(f, "w", encoding="utf-8").write(t)


def sans_flatpay_ld(t):
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if not isinstance(d, dict) or d.get("@type") != "ItemList": return x.group(0)
        noms = [e["name"] for e in d["itemListElement"] if e["name"] != "Flatpay"]
        d["itemListElement"] = [{"@type": "ListItem", "position": i, "name": n} for i, n in enumerate(noms, 1)]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, t, flags=re.S)


def renumeroter(t):
    """Rangs des cartes et des tableaux « En bref » après retrait d'une ligne."""
    n = [1]
    def rang(m):
        n[0] += 1; return '%s%d%s' % (m.group(1), n[0], m.group(3))
    t = re.sub(r'(<div class="offer-rank">)(\d+)(</div>)', rang, t)
    seg = re.search(r'<div id="en-bref".*?</table>', t, re.S)
    if seg:
        k = [0]
        def ligne(m):
            k[0] += 1; return "<tr><td><strong>%d</strong></td>" % k[0]
        t = t[:seg.start()] + re.sub(r"<tr><td><strong>\d+</strong></td>", ligne, seg.group(0)) + t[seg.end():]
    return t


def page_top4():
    f = "comparatifs/tpe-sans-abonnement.html"; t = lire(f)
    if 'class="tp-name">Flatpay' in t:
        # carte Flatpay retirée, SumUp devient la carte de tête
        t = re.sub(r'<div class="offer-card top-pick">(?:(?!<div class="offer-card">).)*?class="tp-name">Flatpay.*?(?=<div class="offer-card">)', "", t, count=1, flags=re.S)
        m = re.search(r'<div class="offer-card">\s*<div class="offer-rank">\d+</div>(?:(?!<div class="offer-card">).)*?class="offer-name">SumUp</div>.*?</div>\s*</div>(?=<div class="offer-card">)', t, re.S)
        c = m.group(0)
        desc = re.search(r'class="offer-desc">([^<]*)<', c).group(1); note = re.search(r'offer-score-mini"><b>([^<]*)</b>', c).group(1)
        tags = re.findall(r'<span class="offer-tag">([^<]*)</span>', c); prix = re.search(r'<span class="offer-tag price-tag">([^<]*)</span>', c).group(1)
        tete = ('<div class="offer-card top-pick"> <div class="tp-rank">1</div> <div class="tp-logo"><img width="104" height="60" src="/assets/logos/sumup.png" alt="SumUp" loading="lazy"></div> '
                '<div class="tp-main"><div class="tp-name">SumUp</div> <div class="tp-tagline">%s</div><div class="tp-pills"><span class="price-pill">%s</span></div> <ul class="tp-checklist">%s</ul> '
                '<a class="tp-more" href="/avis/sumup.html">En savoir plus →</a></div> <div class="tp-side"><div class="tp-score"><b>%s</b><span>/10</span><small>Note Selectum</small></div> '
                '<a class="btn-green tp-cta" href="/go/sumup" %s>Voir l\'offre →</a><a class="card-bonus" href="/code-promo/sumup.html" title="Offre de bienvenue SumUp">🎁 Offre de bienvenue</a> '
                '<a class="tp-gosite" href="/go/sumup" %s>Aller sur sumup.com →</a></div> </div>' % (desc, prix, "".join("<li>%s</li>" % x for x in tags), note, EXT, EXT))
        t = t[:m.start()] + tete + t[m.end():]
        t = renumeroter(t)
    t = re.sub(r"<tr><td><strong>\d+</strong></td><td><strong>Flatpay</strong></td>.*?</tr>", "", t, count=1, flags=re.S)
    t = re.sub(r"<tr><td><strong>Flatpay</strong></td><td>[^<]*</td><td>[^<]*</td></tr>", "", t)
    t = renumeroter(t) if "<strong>Flatpay</strong>" not in t else t
    t = re.sub(r"<strong>Notre choix global : Flatpay \([^)]*\)</strong> — [^<]*?(?= Pour <strong>)", "<strong>Notre choix global : SumUp (8,8/10)</strong> — Le TPE mobile le plus populaire, sans engagement ni abonnement.", t)
    t = t.replace("Top 4 (Flatpay, SumUp, PayPal POS (ex-Zettle), Square)", "Top 3 (SumUp, PayPal POS (ex-Zettle), Square)").replace("top 4 des terminaux sans frais mensuels", "top 3 des terminaux sans frais mensuels").replace("le top 4 en 2027", "le top 3 en 2027")
    t = t.replace("Notre n°1 est Flatpay.", "Notre n°1 est SumUp.")
    t = t.replace('<a href="/avis/flatpay.html">avis Flatpay</a> · <a href="/guides/flatpay-tarifs.html">tarifs Flatpay</a>', '<a href="/avis/sumup.html">avis SumUp</a> · <a href="/guides/frais-sumup.html">frais SumUp</a>')
    t = re.sub(r'(<p class="updated">🗓️ Mis à jour le )[^—<]*( —)', r"\g<1>%s\g<2>" % MAJ, t, count=1)
    ecrire(f, sans_flatpay_ld(t))


def page_comparatif():
    f = "comparatifs/terminal-paiement-sans-abonnement.html"; t = lire(f)
    t = re.sub(r'<div class="offer-card">\s*<div class="offer-rank">\d+</div>(?:(?!<div class="offer-card">).)*?class="offer-name">Flatpay</div>.*?</div>\s*</div>(?=</div>)', "", t, count=1, flags=re.S)
    t = re.sub(r"<tr><td><strong>\d+</strong></td><td><strong>Flatpay</strong></td>.*?</tr>", "", t, count=1, flags=re.S)
    ecrire(f, sans_flatpay_ld(t))


def landings():
    n = 0
    for slug in ("tpe-sans-abonnement", "terminal-paiement-sans-abonnement"):
        if os.path.exists("lp/%s.html" % slug):
            p = L.landing(L.parse("comparatifs/%s.html" % slug))
            if p: ecrire("lp/%s.html" % slug, p); n += 1
    for f in sorted(os.listdir("lp")):
        t = lire("lp/" + f)
        if re.search(r'<div class="lp-rankpill">N°1</div>\s*<h2>Flatpay</h2>', t) and "✓ Sans engagement" in t:
            ecrire("lp/" + f, t.replace("✓ Sans engagement &nbsp;·&nbsp; ", "")); n += 1
    return n


if __name__ == "__main__":
    page_top4(); page_comparatif()
    print("Flatpay retiré des 2 classements « sans abonnement » · %d landings mises à jour" % landings())
