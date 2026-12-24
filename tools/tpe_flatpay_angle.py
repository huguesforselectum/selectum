#!/usr/bin/env python3
"""Pages d'angle TPE : Flatpay à sa note générale (8,0) et à la place que donne cette note (accord de Hugues, 24/12/2026).

    python3 tools/tpe_flatpay_angle.py      (depuis la racine du repo ; idempotent)

Sur 18 pages par usage (TPE pas cher, gratuit, PME, petit commerce, American Express…), Flatpay affichait 8,8 et
occupait souvent la première place, alors que sa note générale est 8,0 depuis le 22/12 (engagement de 36 mois).
Ici : note 8,0 partout ; la carte Flatpay descend derrière les cartes mieux notées. Quand elle était première, la carte
la mieux notée de la page passe en tête ; l'ordre des autres ne change pas.
La carte qui passe en tête prend le format « premier », le tableau « En bref », le tableau des notes, les données
structurées et les phrases « notre n°1 » suivent.
"""
import glob, json, os, re

NOTE = "8,0"
EXT = 'target="_blank" rel="sponsored nofollow noopener"'


def bloc_div(t, i):
    """Fin (exclue) du <div> qui commence en i."""
    n = 0
    for m in re.finditer(r"<div\b|</div>", t[i:]):
        n += 1 if m.group(0) != "</div>" else -1
        if n == 0: return i + m.end()
    raise ValueError("div non fermé")


def lire(c):
    top = "top-pick" in c[:40]
    g = lambda p, d="": (re.search(p, c, re.S).group(1).strip() if re.search(p, c, re.S) else d)
    if top:
        return dict(top=True, html=c, nom=g(r'class="tp-name">([^<]+)'), img=g(r'<div class="tp-logo">(<img[^>]*>)'), desc=g(r'class="tp-tagline">(.*?)</div>'), prix=g(r'class="price-pill">([^<]*)'),
                    tags=re.findall(r"<li>(.*?)</li>", g(r'<ul class="tp-checklist">(.*?)</ul>'), re.S), note=g(r'tp-score"[^>]*><b>([^<]+)'), go=g(r'class="btn-green tp-cta" href="([^"]+)"'),
                    bonus=g(r'(<a class="card-bonus"[^>]*>[^<]*</a>)'), avis=g(r'class="tp-more" href="([^"]+)"'))
    return dict(top=False, html=c, nom=g(r'class="offer-name">([^<]+)'), img=g(r'<div class="offer-logo[^"]*">(<img[^>]*>)'), desc=g(r'class="offer-desc">(.*?)</div>'), prix=g(r'class="offer-tag price-tag">([^<]*)'),
                tags=re.findall(r'<span class="offer-tag">([^<]*)</span>', c), note=g(r'offer-score-mini"><b>([^<]+)'), go=g(r'<div class="offer-buy"><a href="([^"]+)"'),
                bonus=g(r'(<a class="card-bonus"[^>]*>[^<]*</a>)'), avis="")


def en_tete(d):
    avis = d["avis"]
    if not avis:
        slug = re.search(r"/code-promo/([a-z0-9-]+)\.html", d["bonus"] or "")
        slug = slug.group(1) if slug else d["go"].split("/")[-1].replace("-tpe", "")
        avis = "/avis/%s.html" % slug if os.path.exists("avis/%s.html" % slug) else ""
    return ('<div class="offer-card top-pick">\n        <div class="tp-rank">1</div>\n        <div class="tp-logo">%s</div>\n        <div class="tp-main"><div class="tp-name">%s</div>\n'
            '          <div class="tp-tagline">%s</div><div class="tp-pills"><span class="price-pill">%s</span></div>\n          <ul class="tp-checklist">%s</ul>\n          %s</div>\n'
            '        <div class="tp-side"><div class="tp-score"><b>%s</b><span>/10</span><small>Note Selectum</small></div>\n          \n'
            '          <a class="btn-green tp-cta" href="%s" %s>Voir l\'offre →</a>%s\n          <a class="tp-gosite" href="%s" %s>Aller sur le site →</a></div>\n      </div>'
            % (d["img"], d["nom"], d["desc"], d["prix"], "".join("<li>%s</li>" % x for x in d["tags"]), '<a class="tp-more" href="%s">En savoir plus →</a>' % avis if avis else "", d["note"], d["go"], EXT, d["bonus"], d["go"], EXT))


def suivante(d, rang):
    return ('<div class="offer-card">\n        <div class="offer-rank">%d</div>\n        <div class="offer-logo brand">%s</div>\n        <div class="offer-info"><div class="offer-name">%s</div>\n'
            '          <div class="offer-desc">%s</div>\n          <div class="offer-tags">%s<span class="offer-tag price-tag">%s</span></div></div>\n'
            '        <div class="offer-score-mini"><b>%s</b><span>/10</span></div>\n        <div class="offer-buy"><a href="%s" class="btn-green" %s>Voir l\'offre →</a>%s</div>\n      </div>'
            % (rang, d["img"], d["nom"], d["desc"], "".join('<span class="offer-tag">%s</span>' % x for x in d["tags"][:3]), d["prix"], d["note"], d["go"], EXT, d["bonus"]))


def val(n): return float(n.replace(",", "."))
def cle(n): return n.split(" — ")[0].strip()


def page(f):
    t = open(f, encoding="utf-8").read()
    m = re.search(r'<div class="(?:offer-cards|offers-list)">', t)
    if not m: return None
    cartes, i = [], m.end()
    while True:
        mm = re.match(r'\s*(?=<div class="offer-card)', t[i:])
        if not mm: break
        a = i + mm.end(); b = bloc_div(t, a); cartes.append(lire(t[a:b])); i = b
    fp = [c for c in cartes if cle(c["nom"]).lower() == "flatpay"]
    if not fp or len(cartes) < 2: return None
    fp = fp[0]
    avant = [cle(c["nom"]) for c in cartes]
    fp["note"] = NOTE
    reste = [c for c in cartes if c is not fp]
    k = len([c for c in reste if val(c["note"]) > val(NOTE)])
    if cartes[0] is fp and reste:
        # Flatpay quitte la première place : la carte la mieux notée passe en tête (à note égale, la première dans l'ordre actuel)
        best = max(reste, key=lambda c: val(c["note"]))
        reste = [best] + [c for c in reste if c is not best]
    ordre = reste[:k] + [fp] + reste[k:]
    apres = [cle(c["nom"]) for c in ordre]
    out = []
    for r, c in enumerate(ordre, 1):
        if r == 1: out.append(c["html"] if c["top"] else en_tete(c))
        elif c["top"] or c is fp: out.append(suivante(c, r))
        else: out.append(re.sub(r'(<div class="offer-rank">)\d+(</div>)', lambda x: "%s%d%s" % (x.group(1), r, x.group(2)), c["html"], count=1))
    t = t[:m.end()] + "".join(out) + t[i:]
    premier = ordre[0]
    # En bref
    eb = re.search(r'(id="en-bref".*?<tbody>)(.*?)(</tbody>)', t, re.S)
    if eb:
        rows = re.findall(r"<tr>.*?</tr>", eb.group(2), re.S)
        nom = lambda r: cle(re.sub(r"<[^>]+>", "", re.findall(r"<td>(.*?)</td>", r, re.S)[1]))
        rows.sort(key=lambda r: apres.index(nom(r)) if nom(r) in apres else 99)
        rows = [re.sub(r"<tr><td><strong>\d+</strong></td>", "<tr><td><strong>%d</strong></td>" % n, r, count=1) for n, r in enumerate(rows, 1)]
        rows = [re.sub(r"<td>[\d,]+/10</td>", "<td>%s/10</td>" % NOTE, r, count=1) if nom(r) == "Flatpay" else r for r in rows]
        t = t[:eb.start(2)] + "".join(rows) + t[eb.end(2):]
    # tableau Solution / Commission / Note
    tb = re.search(r'(<h2 id="tableau">.*?<tbody>)(.*?)(</tbody>)', t, re.S)
    if tb and "<th>Note</th>" in tb.group(1):
        rows = re.findall(r"<tr>.*?</tr>", tb.group(2), re.S)
        nom = lambda r: cle(re.sub(r"<[^>]+>", "", re.findall(r"<td>(.*?)</td>", r, re.S)[0]))
        rows = [re.sub(r"<td>[\d,]+/10</td>", "<td>%s/10</td>" % NOTE, r) if nom(r) == "Flatpay" else r for r in rows]
        rows.sort(key=lambda r: apres.index(nom(r)) if nom(r) in apres else 99)
        t = t[:tb.start(2)] + "".join(rows) + t[tb.end(2):]
    # données structurées
    def il(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if not isinstance(d, dict) or d.get("@type") != "ItemList": return x.group(0)
        noms = sorted([e["name"] for e in d["itemListElement"]], key=lambda n: apres.index(cle(n)) if cle(n) in apres else 99)
        d["itemListElement"] = [{"@type": "ListItem", "position": n, "name": x} for n, x in enumerate(noms, 1)]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', il, t, flags=re.S)
    # phrases
    t = re.sub(r"Flatpay \([\d,]+/10\)", "Flatpay (%s/10)" % NOTE, t)
    if cle(premier["nom"]) != "Flatpay":
        p = cle(premier["nom"])
        t = re.sub(r"<strong>Notre choix global : Flatpay \([^)]*\)</strong> — [^<]*?(?= Pour <strong>|</p>)", lambda x: "<strong>Notre choix global : %s (%s/10)</strong> — %s" % (p, premier["note"], re.sub(r"<[^>]+>", "", premier["desc"]).rstrip(".") + "."), t)
        t = t.replace("Notre n°1 est Flatpay.", "Notre n°1 est %s." % p)
    open(f, "w", encoding="utf-8").write(t)
    return avant, apres


if __name__ == "__main__":
    for f in sorted(glob.glob("comparatifs/*.html")):
        s = open(f, encoding="utf-8").read()
        if not re.search(r'class="(?:tp-name|offer-name)">\s*Flatpay', s): continue
        if not re.search(r'class="(?:tp-name|offer-name)">\s*Flatpay[^<]*<(?:(?!class="(?:offer-name|tp-name)").){0,2500}?class="(?:tp-score|offer-score-mini)"[^>]*><b>8,8', s, re.S): continue
        r = page(f)
        if r: print("%-48s %s  →  %s" % (f.split("/")[-1], ", ".join(r[0]), ", ".join(r[1])))
