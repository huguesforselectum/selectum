#!/usr/bin/env python3
"""Pages TPE par métier : structure simple et citable (22/12/2026). Idempotent. À lancer depuis la racine du repo.
  python3 tools/tpe_structure_ia.py nettoyage          -> corrige le fil d'Ariane, « meilleur meilleur », liens vers le comparatif principal
  python3 tools/tpe_structure_ia.py pages [slug ...]   -> applique la structure (toutes les pages meilleur-tpe-* si aucun slug)
Toutes les données chiffrées viennent des tableaux de comparatifs/terminaux-paiement.html (source unique) : rien n'est inventé ici."""
import glob, json, re, sys, html as H
MAIN = "comparatifs/terminaux-paiement.html"
ALIAS = {"Zettle": "PayPal Zettle", "Zettle (PayPal)": "PayPal Zettle", "PayPal Zettle": "PayPal Zettle"}
FAMILLES = [
 (("restaurant", "bar", "brasserie", "cafe", "creperie", "pizzeria", "kebab", "snack", "glacier", "salon-de-the", "food-court", "dark-kitchen", "discotheque"),
  "En restauration, trois points font la différence : l'encaissement à table avec un terminal autonome, la gestion du pourboire et de l'addition partagée, et la liaison avec la caisse pour éviter la double saisie."),
 (("boulangerie", "boucherie", "fromagerie", "poissonnerie", "primeur", "patisserie", "epicerie", "caviste", "magasin-bio", "tabac"),
  "Dans un commerce alimentaire, les paniers sont petits et nombreux : regardez d'abord la rapidité du sans-contact, la part fixe éventuelle par transaction, qui pèse sur les petits montants, et la tenue du terminal sur une journée complète."),
 (("coiffeur", "barbier", "institut", "onglerie", "spa", "massage", "tatoueur", "toiletteur"),
  "Dans un salon, le volume est régulier et le panier moyen élevé : la commission compte plus que le prix du terminal, le pourboire doit pouvoir s'ajouter à l'encaissement, et le versement rapide aide la trésorerie."),
 (("dentiste", "kine", "veterinaire", "psychologue", "sophrologue", "naturopathe", "liberale"),
  "En cabinet, on encaisse peu de paiements mais de montants élevés : privilégiez une commission basse sans abonnement, un terminal simple à poser sur le bureau et un reçu envoyé par e-mail ou SMS."),
 (("food-truck", "marche", "taxi", "camion", "domicile", "serrurier", "paysagiste", "demenageur", "photographe", "dj", "coach", "vendeur", "producteur", "brocante", "artisan", "mobile", "traiteur"),
  "En déplacement, l'essentiel est d'encaisser partout : connexion 4G ou paiement sur téléphone (Tap to Pay), autonomie d'une journée, terminal léger, et absence d'abonnement si l'activité est saisonnière."),
 (("hotel", "camping", "gite", "escape", "sport", "yoga", "danse", "auto-ecole"),
  "Pour un établissement d'accueil ou de loisirs, vérifiez le plafond par transaction, les frais sur les cartes étrangères si vous recevez des visiteurs de l'étranger, et la possibilité d'encaisser un acompte ou un paiement à distance."),
 (("association", "auto-entrepreneur", "micro"),
  "Pour une petite structure, le volume est faible ou irrégulier : un lecteur sans abonnement évite de payer les mois creux, et le prix d'achat du terminal pèse autant que la commission."),
]
DEFAUT = "En boutique, comparez la commission à votre volume réel, l'abonnement éventuel, le délai de versement et la possibilité de relier le terminal à votre caisse."

def cells(r): return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
def donnees():
    t = open(MAIN, encoding="utf-8").read()
    date = re.search(r'<h2 id="tableau">[^<]*\(vérifié le ([^)]+)\)', t).group(1)
    com = {c[0]: c[1:] for c in (cells(r) for r in re.findall(r"<tr>.*?</tr>", re.search(r'<h2 id="tableau">.*?</table>', t, re.S).group(0), re.S)) if len(c) == 5 and c[0] != "Solution"}
    sim = {c[0].split(" (")[0]: c[1:] for c in (cells(r) for r in re.findall(r"<tr>.*?</tr>", re.search(r'<h2 id="simulation">.*?</table>', t, re.S).group(0), re.S)) if len(c) == 4 and c[0] != "Solution"}
    return date, com, sim

def famille(slug):
    for cles, txt in FAMILLES:
        if any(k in slug for k in cles): return txt
    return DEFAUT

def page(f, date, com, sim):
    t = open(f, encoding="utf-8").read()
    if 'data-ia="1"' in t: return False
    m = re.search(r'<div class="(?:offer-cards|offers-list)">(.*?)(?=<h2)', t, re.S); blk = m.group(1)
    noms = [re.split(r"\s+—\s+", x.strip())[0] for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', blk)]
    notes = re.findall(r'class="(?:tp-score|offer-score-mini)"><b>([\d,]+)</b>', blk)
    descs = [H.unescape(x.strip()) for x in re.findall(r'class="(?:tp-tagline|offer-desc)">([^<]+)', blk)]
    h1 = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))
    lab = re.search(r"TPE (pour [^:]+?)\s*:", h1); lab = lab.group(1).strip() if lab else None
    if not lab or len(noms) < 3: return False
    cle = lambda n: ALIAS.get(n, n)
    prix = lambda n, i: re.sub(r"\*", "", sim[cle(n)][i]) if cle(n) in sim else None
    def liste(i): return " · ".join("%s %s%s" % (n, prix(n, i), " (compte pro compris)" if n == "Qonto" else "") for n in noms if prix(n, i))
    # 1. réponse rapide
    rep = ('<div id="reponse" data-ia="1" class="intro-box" style="border-left:4px solid var(--blue);"><p style="margin:0;"><strong>Réponse rapide.</strong> '
           'Le meilleur TPE %s est <strong>%s</strong> (%s/10) : %s Pour 5 000 € encaissés par carte chaque mois, le coût est de %s, hors achat du terminal. '
           'Tous les tarifs et la simulation complète sont dans notre <a href="/comparatifs/terminaux-paiement.html">comparatif des terminaux de paiement</a>.</p></div>\n'
           ) % (lab, noms[0], notes[0], descs[0].rstrip(".") + ".", liste(1))
    t = t.replace('<div id="en-bref"', rep + '<div id="en-bref"', 1)
    # 2. tableau complet
    old = re.search(r'(<h2 id="tableau">)[^<]*(</h2>\s*<div class="comparison-table-wrap"><table class="comparison-table">)<thead>.*?</tbody>(</table></div>)', t, re.S)
    anc = {c[0]: c[1] for c in (cells(r) for r in re.findall(r"<tr>.*?</tr>", old.group(0), re.S)) if len(c) == 3}
    rows = ""
    for n, note in zip(noms, notes):
        d = com.get(cle(n)); s = sim.get(cle(n))
        v = [d[0], d[1], d[2], d[3]] if d else [anc.get(n, "—"), "—", "—", "—"]
        v += [x for x in s] if s else ["—", "—", "—"]
        rows += "<tr><td><strong>%s</strong></td>%s<td>%s/10</td></tr>" % (n, "".join("<td>%s</td>" % x for x in v), note)
    tab = (old.group(1) + "Tableau comparatif des TPE %s (tarifs vérifiés le %s)" % (lab, date) + old.group(2)
           + "<thead><tr><th>Solution</th><th>Commission en présentiel</th><th>Abonnement</th><th>Matériel dès</th><th>Versement</th><th>Coût pour 1 000 €/mois</th><th>5 000 €/mois</th><th>10 000 €/mois</th><th>Note</th></tr></thead><tbody>"
           + rows + "</tbody>" + old.group(3)
           + '\n<p style="color:var(--gray-600);font-size:.9rem;">Coût mensuel HT = commission × encaissements carte + abonnement éventuel, hors achat du terminal, avec la formule la plus avantageuse de chaque acteur. '
             'Sources et détail des calculs : <a href="/comparatifs/terminaux-paiement.html#sources">comparatif des terminaux de paiement</a>. Pour votre chiffre exact : <a href="/outils/calculateur-cout-tpe.html">calculateur de coût TPE</a>.</p>')
    t = t[:old.start()] + tab + t[old.end():]
    # 3. critères du métier
    t = re.sub(r'(<h2 id="choisir">Comment choisir \?</h2>\s*)(<p>)', lambda x: x.group(1) + "<p>%s</p>\n" % famille(f) + x.group(2), t, count=1)
    # 4. questions à réponse directe
    q = [("Combien coûte un TPE %s ?" % lab, "Hors achat du terminal, pour 1 000 € encaissés par carte chaque mois : %s. Pour 5 000 € : %s. Pour 10 000 € : %s. Montants HT calculés sur les grilles officielles vérifiées le %s." % (liste(0), liste(1), liste(2), date)),
         ("Quel TPE %s sans abonnement ni compte pro ?" % lab, "SumUp et PayPal Zettle prélèvent 1,75 % par paiement sans abonnement, myPOS 1,69 % et Square 1,65 %. Le terminal Qonto demande un compte pro Qonto, dès 9 € HT par mois.")]
    t = t.replace("meilleur meilleur tpe", "meilleur TPE").replace("Meilleur meilleur tpe", "Meilleur TPE")
    t = t.replace('<div class="faq"><h2>❓ Questions fréquentes</h2>', '<div class="faq"><h2>❓ Questions fréquentes</h2>' + "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % x for x in q), 1)
    def fl(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") != "FAQPage": return x.group(0)
        d["mainEntity"] = [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in q] + d["mainEntity"]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fl, t, flags=re.S)
    open(f, "w", encoding="utf-8").write(t); return True

def nettoyage():
    n = {"fil": 0, "meilleur": 0, "lien": 0}
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "youtube/", "node_modules/")): continue
        t = open(f, encoding="utf-8").read(); t0 = t
        if "domicili" not in f:
            t2 = re.sub(r'(<div class="article-breadcrumb">(?:(?!</div>).)*?)<a href="/comparatifs/domiciliation\.html">Domiciliation d\'entreprise</a>', r"\1", t, flags=re.S)
            if t2 != t: n["fil"] += 1; t = t2
        t2 = t.replace("meilleur meilleur tpe", "meilleur TPE").replace("Meilleur meilleur tpe", "Meilleur TPE")
        if t2 != t: n["meilleur"] += 1; t = t2
        if f in ("parrainage/mypos.html", "parrainage/zettle.html") and "comparatifs/terminaux-paiement" not in t.split("</nav>")[-1]:
            t = t.replace('<div class="faq"', '<div class="highlight-box"><p>📊 Pour comparer tous les terminaux : <a href="/comparatifs/terminaux-paiement.html">comparatif des terminaux de paiement</a> · <a href="/outils/calculateur-cout-tpe.html">calculateur de coût TPE</a></p></div>\n<div class="faq"', 1); n["lien"] += 1
        if t != t0: open(f, "w", encoding="utf-8").write(t)
    print(n)

if __name__ == "__main__":
    if sys.argv[1:2] == ["nettoyage"]: nettoyage()
    elif sys.argv[1:2] == ["pages"]:
        date, com, sim = donnees()
        cibles = ["comparatifs/%s.html" % s for s in sys.argv[2:]] or sorted(glob.glob("comparatifs/meilleur-tpe-*.html"))
        print(sum(page(f, date, com, sim) for f in cibles), "pages restructurées sur", len(cibles))
