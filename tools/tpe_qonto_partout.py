#!/usr/bin/env python3
"""Qonto en 2e position sur les classements TPE du site (21/12/2026, demande de Hugues). Idempotent.
- comparatifs TPE par métier / par usage : carte Qonto en n°2, bloc « En bref », tableau, données structurées, « top 4 » -> « top 5 » ;
- page principale : lignes des tableaux remises dans l'ordre du classement, données Revolut alignées sur la page Revolut Terminal ;
- mention de transparence élargie (commission ou partenariat commercial) et phrase expliquant la place de Qonto.
Pages exclues : celles dont le critère est incompatible avec Qonto (compte payant requis) ou non vérifié."""
import glob, json, re
TPE = {"sumup", "flatpay", "zettle", "mypos", "square", "viva-wallet", "vivawallet", "stripe", "payplug"}
EXCLUS = {"terminal-paiement-sans-abonnement", "tpe-sans-abonnement", "tpe-gratuit", "tpe-sans-engagement", "tpe-american-express", "tpe-4g",
          "tpe-paiement-plusieurs-fois", "louer-un-tpe", "tpe-caisse-enregistreuse", "tpe-pourboire", "terminaux-paiement"}
DESC = "Le terminal le moins cher dès 5 000 € encaissés par mois, réservé aux titulaires d'un compte pro Qonto."
TAGS = '<div class="offer-tags"><span class="offer-tag">0,7 % cartes UE</span><span class="offer-tag">Compte Qonto requis</span><span class="offer-tag price-tag">💶 0,7 % + compte dès 9 €/mois</span></div>'
NOTE = ('<p class="rank-note" style="font-size:.85rem;color:var(--gray-500);margin-top:12px;">Classement établi pour cet usage. La note sur 10 est la note générale de chaque marque. '
        "Qonto est placé 2e pour son coût : d'après <a href=\"/comparatifs/terminaux-paiement.html#simulation\">notre simulation</a>, il est moins cher que SumUp, myPOS, Zettle, Square et Flatpay dès 5 000 € encaissés par mois, à condition d'avoir un compte pro Qonto.</p>")
NOTICE = ('<div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum est rémunéré par certaines des marques présentées, sous forme de commission ou de partenariat commercial. '
          'Les notes sont établies selon notre <a href="/methodologie.html">méthodologie</a>.</div>')

def renum(s, pat):
    for n in range(9, 1, -1):
        s = s.replace(pat % n, pat % (n + 1))
    return s

def page(f):
    t = open(f, encoding="utf-8").read()
    m = re.search(r'<div class="(?:offer-cards|offers-list)">(.*?)(?=<h2)', t, re.S)
    if not m: return False
    blk = m.group(1); gos = re.findall(r'href="/go/([a-z0-9-]+)"', blk)
    if len(set(gos) & TPE) < 2 or any(g.startswith("qonto") for g in gos): return False
    i = blk.find('<div class="offer-card">'); j = blk.find('<div class="offer-card">', i + 10)
    if i < 0 or j < 0 or '<div class="offer-rank">2</div>' not in blk[i:j]: return False
    c = blk[i:j]
    c = re.sub(r"<img[^>]*>", '<img width="104" height="60" src="/assets/logos/qonto.png" alt="Qonto" loading="lazy">', c, count=1)
    c = re.sub(r'(<div class="offer-name">)[^<]*', lambda x: x.group(1) + "Qonto", c)
    c = re.sub(r'(<div class="offer-desc">)[^<]*', lambda x: x.group(1) + DESC, c)
    c = re.sub(r'<div class="offer-tags">.*?</div>', lambda x: TAGS, c, count=1, flags=re.S)
    c = re.sub(r'(<div class="offer-score-mini"><b>)[\d,]+', lambda x: x.group(1) + "8,6", c)
    c = re.sub(r'(<span class="rating-text">)[^<]*', lambda x: x.group(1) + "4.3/5", c)
    c = re.sub(r'href="/go/[a-z0-9-]+"', 'href="/go/qonto-tpe"', c)
    c = re.sub(r'href="/code-promo/[a-z0-9-]+\.html" title="[^"]*"', 'href="/code-promo/qonto.html" title="Offre de bienvenue Qonto"', c)
    c = re.sub(r'href="/avis/[a-z0-9-]+\.html"', 'href="/avis/qonto.html"', c)
    suite = renum(blk[i:], '<div class="offer-rank">%d</div>')
    suite = re.sub(r'\s*<p class="rank-note".*?</p>', "", suite, flags=re.S)
    k = suite.rstrip().rfind("</div>")          # fermeture du conteneur des cartes
    suite = suite[:k + 6] + "\n      " + NOTE + suite[k + 6:]
    t = t[:m.start(1)] + blk[:i] + c + suite + t[m.end(1):]
    # En bref
    eb = re.search(r'(id="en-bref".*?<tbody><tr>.*?</tr>)(.*?)(</tbody>)', t, re.S)
    if eb:
        ligne = '<tr><td><strong>2</strong></td><td><strong>Qonto</strong></td><td>8,6/10</td><td>%s</td></tr>' % DESC
        t = t[:eb.start(2)] + ligne + renum(eb.group(2), '<tr><td><strong>%d</strong></td>') + t[eb.end(2):]
    # tableau Solution / Commission / Note
    tb = re.search(r'(<h2 id="tableau">.*?<thead><tr><th>Solution</th><th>Commission</th><th>Note</th></tr></thead><tbody><tr>.*?</tr>)', t, re.S)
    if tb:
        t = t[:tb.end(1)] + '<tr><td><strong>Qonto</strong></td><td>0,7 % (compte Qonto requis)</td><td>8,6/10</td></tr>' + t[tb.end(1):]
    # données structurées
    def il(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") != "ItemList": return x.group(0)
        it = d["itemListElement"]; it.insert(1, {"@type": "ListItem", "position": 2, "name": "Qonto"})
        for n, e in enumerate(it, 1): e["position"] = n
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', il, t, flags=re.S)
    t = re.sub(r'<div class="affiliate-notice">.*?</div>', lambda x: NOTICE, t, count=1, flags=re.S)
    t = t.replace("top 4", "top 5").replace("Top 4", "Top 5")
    open(f, "w", encoding="utf-8").write(t)
    return True

def principale():
    f = "comparatifs/terminaux-paiement.html"; t = open(f, encoding="utf-8").read(); t0 = t
    def trier(seg_re, ordre):
        nonlocal t
        m = re.search(seg_re, t, re.S)
        rows = re.findall(r"\s*<tr>.*?</tr>", m.group(2), re.S)
        cle = lambda r: next((i for i, o in enumerate(ordre) if o in re.sub(r"<[^>]+>", "", r)[:40]), 99)
        t = t[:m.start(2)] + "".join(sorted(rows, key=cle)) + t[m.end(2):]
    ordre = ["SumUp", "Qonto", "Zettle", "myPOS", "Flatpay", "Square", "Revolut"]
    trier(r'(<h2 id="tableau">.*?<tbody>)(.*?)(\s*</tbody>)', ordre)
    trier(r'(<h2 id="simulation">.*?<tbody>)(.*?)(\s*</tbody>)', ordre)
    t = t.replace("<td>Sur le compte Revolut Business</td>", "<td>Sous 24 heures, sur le compte Revolut Business</td>")
    t = re.sub(r'<td>\s*<strong>Revolut Business</strong>\s*</td>', '<td><strong><a href="/go/revolut-terminal" target="_blank" rel="sponsored nofollow noopener">Revolut Business</a></strong></td>', t, count=1)
    old = re.search(r'<li>Revolut Business — <a href="[^"]*"[^>]*>grille officielle</a>\s*</li>', t)
    if old:
        t = t.replace(old.group(0), '<li>Revolut Business — <a href="https://www.revolut.com/fr-FR/business/revolut-terminal/" target="_blank" rel="nofollow noopener">Revolut Terminal</a> · '
                      '<a href="https://www.revolut.com/fr-FR/business/business-account-plans/" target="_blank" rel="nofollow noopener">abonnements et frais</a></li>')
    if t != t0: open(f, "w", encoding="utf-8").write(t)
    r = open("_redirects", encoding="utf-8").read()
    if not re.search(r"^/go/revolut-terminal\s", r, re.M):
        open("_redirects", "w", encoding="utf-8").write(r.rstrip("\n") + "\n%-22s %s 302\n" % ("/go/revolut-terminal", "https://www.revolut.com/fr-FR/business/revolut-terminal/"))
    return t != t0

def guides():
    """Guides TPE : ajoute la puce « Offre Qonto » après « Offre SumUp »."""
    n = 0; a = '<a href="/code-promo/sumup.html" class="rel-chip">Offre SumUp →</a>'
    for f in sorted(glob.glob("guides/*.html")):
        t = open(f, encoding="utf-8").read()
        if a in t and "Offre Qonto" not in t:
            open(f, "w", encoding="utf-8").write(t.replace(a, a + '<a href="/code-promo/qonto.html" class="rel-chip">Offre Qonto →</a>')); n += 1
    return n

if __name__ == "__main__":
    faits = [f for f in sorted(glob.glob("comparatifs/*.html")) if "-vs-" not in f and f.split("/")[1][:-5] not in EXCLUS and page(f)]
    print(len(faits), "comparatifs TPE mis à jour ; page principale modifiée :", principale(), "; guides :", guides())
