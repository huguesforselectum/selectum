#!/usr/bin/env python3
"""Compléments du 20/12/2026 (idempotent, à lancer depuis la racine du repo).

A. Comparatif banque : notes du tableau alignées sur celles du classement.
B. Orange Bank (fermée) : liens vers ses pages retirés des autres pages ; titres de ses 4 pages mis en « archive ».
C. Pages par usage dont l'ordre diffère des notes générales : une phrase d'explication sous le classement.
D. Duels TPE (SumUp, myPOS, Zettle, Square, Flatpay) : tableau « les chiffres » tiré du comparatif TPE.
La page comparatifs/terminaux-paiement.html est figée : elle est lue, jamais modifiée.
"""
import glob, re, html

FIGEES = {"comparatifs/terminaux-paiement.html"}
OB = {"avis/orangebank.html": ("Orange Bank : la banque a fermé (page d'archive)", "Avis Orange Bank"),
      "code-promo/orangebank.html": ("Code promo Orange Bank : plus d'offre, la banque a fermé", "Code promo Orange Bank"),
      "parrainage/orangebank.html": ("Parrainage Orange Bank : programme arrêté, la banque a fermé", "Parrainage Orange Bank"),
      "guides/orangebank.html": ("Guide Orange Bank : la banque a fermé (page d'archive)", "Orange Bank")}
OB_DUELS = {"comparatifs/%s-vs-orangebank.html" % b for b in ("boursobank", "fortuneo", "hellobank", "monabanq")}
GENERAUX = {"comparatifs/crypto.html", "comparatifs/logiciels-comptabilite.html", "comparatifs/trading-bourse.html", "comparatifs/comptes-pro.html"}
NOTE = ('<p class="rank-note" style="font-size:.85rem;color:var(--gray-500);margin-top:12px;">Classement établi pour cet usage précis : '
        "l'ordre tient compte de l'adéquation à ce besoin. La note sur 10 est la note générale de chaque marque, tous usages confondus.</p>\n      ")
TPE = {"sumup": "SumUp", "mypos": "myPOS", "zettle": "PayPal Zettle", "square": "Square", "flatpay": "Flatpay"}

def cells(row): return [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]

def tpe_data():
    t = open("comparatifs/terminaux-paiement.html", encoding="utf-8").read()
    date = re.search(r'<h2 id="tableau">[^<]*\(vérifié le ([^)]+)\)</h2>', t).group(1)
    tab = re.search(r'id="tableau".*?</table>', t, re.S).group(0)
    sim = re.search(r'<h2 id="simulation">.*?</table>', t, re.S).group(0)
    com, cout = {}, {}
    for r in re.findall(r"<tr>.*?</tr>", tab, re.S):
        c = cells(r)
        if len(c) == 5: com[c[0]] = c[1:]
    for r in re.findall(r"<tr>.*?</tr>", sim, re.S):
        c = cells(r)
        if len(c) == 4: cout[c[0].split(" (")[0]] = c[1:]
    return date, com, cout

def duel(a, b, date, com, cout):
    A, B = TPE[a], TPE[b]
    lignes = [("Commission en présentiel (cartes européennes)", com[A][0], com[B][0]), ("Abonnement", com[A][1], com[B][1]),
              ("Matériel dès", com[A][2], com[B][2]), ("Versement des fonds", com[A][3], com[B][3]),
              ("Coût pour 1 000 € encaissés par mois", cout[A][0], cout[B][0]),
              ("Coût pour 5 000 € encaissés par mois", cout[A][1], cout[B][1]),
              ("Coût pour 10 000 € encaissés par mois", cout[A][2], cout[B][2])]
    rows = "".join("<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td></tr>" % tuple(html.escape(x, quote=False) for x in l) for l in lignes)
    note = ("Coût mensuel estimé = commission × encaissements carte + abonnement éventuel, hors achat du matériel, "
            "avec la formule la plus avantageuse de chaque acteur au volume indiqué. À titre indicatif.")
    if "flatpay" in (a, b):
        note += " *Flatpay : taux maximum de 1,29 %, négociable ; chiffre d'affaires minimum de 1 300 €/mois (sinon redevance de 50 €)."
    return ('<!--chiffres-tpe--><h2 id="chiffres">%s vs %s : les chiffres</h2>\n'
            '    <p style="color:var(--gray-600);font-size:.95rem;">Tarifs relevés sur les grilles officielles des deux acteurs (tableau vérifié le %s). '
            'Détail et sources dans notre <a href="/comparatifs/terminaux-paiement.html#sources">comparatif des terminaux de paiement</a>.</p>\n'
            '    <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Critère</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>\n'
            '    <p style="color:var(--gray-500);font-size:.85rem;">%s</p><!--/chiffres-tpe-->\n\n    ') % (A, B, date, A, B, rows, note)

def main():
    st = dict(banque=0, orangebank=0, note=0, duels=0)
    date, com, cout = tpe_data()
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "node_modules/", "youtube/", "lp/")) or f.startswith("google") or f in FIGEES:
            continue
        t = open(f, encoding="utf-8").read(); t0 = t

        if f == "comparatifs/banque-en-ligne.html":
            m = re.search(r'id="tableau".*?</table>', t, re.S)
            seg = m.group(0)
            for a, b in (("9.5", "9,8"), ("9.2", "9,6"), ("8.4", "8,8"), ("8.0", "8,4")):
                seg = re.sub(r">(\s*)%s(\s*)<" % re.escape(a), r">\g<1>%s\g<2><" % b, seg)
            if seg != m.group(0): t = t[:m.start()] + seg + t[m.end():]; st["banque"] += 1

        if f in OB:
            titre, ancien = OB[f]
            t = re.sub(r"<title>[^<]*</title>", "<title>%s | Selectum</title>" % titre, t, count=1)
            t = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + titre + " | Selectum" + m.group(2), t, count=1)
            t = re.sub(r"(<h1[^>]*>).*?(</h1>)", lambda m: m.group(1) + titre + m.group(2), t, count=1, flags=re.S)
        elif f not in OB_DUELS and "rangebank" in t:
            t = re.sub(r'<li>\s*<a href="[^"]*orangebank[^"]*"[^>]*>[^<]*</a>\s*</li>', "", t)
            t = re.sub(r'<a href="[^"]*orangebank[^"]*" class="hub-item">.*?</a>\n?', "", t, flags=re.S)
            t = re.sub(r'<a href="[^"]*orangebank[^"]*"[^>]*>[^<]*</a>', "", t)
            t = t.replace("<strong>Orange Bank</strong>, ", "").replace(", <strong>Orange Bank</strong>", "")
        if t != t0 and "rangebank" in t0 and f != "comparatifs/banque-en-ligne.html": st["orangebank"] += 1

        if f.startswith("comparatifs/") and f not in GENERAUX and "-vs-" not in f and 'class="rank-note"' not in t:
            m = re.search(r'<div class="offer-cards">(.*?)<h2', t, re.S)
            if m:
                sc = [float(x.replace(",", ".")) for x in re.findall(r'class="(?:tp-score|offer-score-mini)"><b>([\d,\.]+)</b>', m.group(1))]
                if sc != sorted(sc, reverse=True):
                    i = m.end() - 3
                    t = t[:i] + NOTE + t[i:]; st["note"] += 1

        m = re.match(r"comparatifs/(\w+)-vs-(\w+)\.html$", f)
        if m and m.group(1) in TPE and m.group(2) in TPE:
            t = re.sub(r'<!--chiffres-tpe-->.*?<!--/chiffres-tpe-->\s*', "", t, flags=re.S)
            v = re.search(r"<h2>[^<]*le verdict</h2>", t)
            if v:
                t = t[:v.start()] + duel(m.group(1), m.group(2), date, com, cout) + t[v.start():]
                t = re.sub(r'(<div class="vs-price">)Selon volume(</div>\s*<a href="/go/mypos")', r"\g<1>1,69 % sans abonnement\g<2>", t)
                if t != t0: st["duels"] += 1
        if t != t0:
            open(f, "w", encoding="utf-8").write(t)
    print(st)

if __name__ == "__main__":
    main()
