#!/usr/bin/env python3
"""Logiciels de paie : analyse poussée de la page mère (demande de Hugues, 24/12/2026). Idempotent.

    python3 tools/paie_analyse.py      (depuis la racine du repo, après tools/gen_paie.py)

Pose la section #analyse avant « Sources » dans comparatifs/logiciel-paie.html et ajoute quatre questions à la FAQ.
Tout est calculé à partir de tools/paie_data.py (grilles officielles relevées le 21/12/2026) ; les classements des
autres comparateurs et les notes Trustpilot ont été lus sur leurs pages le 24/12/2026. Notes et classement inchangés.
"""
import json, re, sys
sys.path.insert(0, "tools")
from paie_data import DATE, MARQUES, cout, eur

MAIN = "comparatifs/logiciel-paie.html"
PAR = {m["slug"]: m for m in MARQUES}
FP, PF, MC, MB = PAR["fiche-paie-net"], PAR["payfit"], PAR["macompta-paie"], PAR["malibou"]
DATE_AUTRES = "24 décembre 2026"
# (comparatif, adresse, quatre premiers dans l'ordre de la page)
AUTRES = [("Tool Advisor", "https://tool-advisor.fr/logiciel-de-paie/", ["PayFit", "malibou", "Deel", "Silae"]),
          ("independant.io", "https://independant.io/meilleur/logiciel-paie/", ["PayFit", "Sage Business Cloud Paie", "Kelio", "malibou"]),
          ("Hack'celeration (TPE)", "https://hackceleration.com/fr/labs/meilleur/logiciel-paie-tpe", ["PayFit", "Openpaye", "Dougs", "macompta.fr"])]
TRUSTPILOT = [("PayFit", "4,5", "Environ 2 000 avis", "Page PayFit"), ("malibou", "4,6", "21 avis", "Page malibou"),
              ("macompta.fr Paie", "4,2", "407 avis", "Page macompta.fr, comptabilité et paie"), ("Fiche-Paie.net", "Pas de note", "Aucune page trouvée", "Pas de page Trustpilot au nom de l'éditeur")]
EN_PLUS = [
    (FP, "À l'unité, chaque option (compléments de salaire, avantages en nature, titres-restaurant) coûte 5 € par fiche et la DSN reste à déposer soi-même. Abonnement mensuel résiliable en ligne jusqu'à 3 jours ouvrés avant le renouvellement ; abonnement annuel : engagement d'un an. Les crédits de fiches sont valables 12 mois."),
    (PF, "Chaque établissement (SIRET) supplémentaire ajoute 29 € par mois. Notes de frais : 3 € par collaborateur et par mois. La demande de congés par le salarié, la pointeuse et la signature électronique sont réservées aux offres supérieures. L'offre Starter (27 € par collaborateur, sans abonnement) est réservée à la première paie."),
    (MC, "Prix en formule annuelle, payée en une fois à la souscription. Grille publiée jusqu'à 20 bulletins par mois. Pas de modules RH."),
    (MB, "50 € de frais de mise en place par salarié le premier mois. Accessible à partir de 5 salariés ; prix sur mesure à partir de 30."),
]
N1 = 5                      # effectif du calcul « première année »
MISE_EN_PLACE = {"malibou": 50}       # € par salarié, le premier mois
ANNUEL_FP = {1: 169, 3: 299, 6: 499}  # formules annuelles Fiche-Paie.net (effectif maximum : prix par an)
PACK = {12: 99.0, 36: 140.40}         # packs de fiches à l'unité Fiche-Paie.net


def table(head, rows):
    return ('<div class="comparison-table-wrap"><table class="comparison-table" style="font-size:.92rem;"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>\n'
            % ("".join("<th>%s</th>" % h for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)))


def plat(s): return re.sub(r"<[^>]+>", "", s).replace("\u00a0", " ")
def e(x): return eur(x).replace(",00 €", " €")


def premiere_annee():
    rows = []
    for m in MARQUES:
        c = cout(m, N1)[0]; frais = MISE_EN_PLACE.get(m["nom"], 0) * N1
        rows.append((c * 12 + frais, m, c, frais))
    rows.sort(key=lambda r: r[0])
    return rows


def plages(ns):
    """[5,6,7,10] -> « de 5 à 7 et à 10 »."""
    out, a, b = [], ns[0], ns[0]
    for n in ns[1:] + [None]:
        if n is not None and n == b + 1: b = n; continue
        out.append("à %d" % a if a == b else "de %d à %d" % (a, b)); a = b = n
    return " et ".join(out)


def duel():
    ns = [n for n in range(MB["mini"], 25) if cout(PF, n) and cout(MB, n)]
    return [n for n in ns if cout(MB, n)[0] < cout(PF, n)[0]], [n for n in ns if cout(PF, n)[0] < cout(MB, n)[0]]


def section():
    pa = premiere_annee()
    pf, mb = next(r for r in pa if r[1] is PF), next(r for r in pa if r[1] is MB)
    moins_mb, moins_pf = duel()
    cites = {}
    for _, _, top in AUTRES:
        for n in top: cites[n] = cites.get(n, 0) + 1
    h = ("<!--paie-analyse-->\n"
         '      <h2 id="analyse">🔎 Notre analyse : ce que les grilles ne disent pas en premier</h2>\n'
         '      <p>Un prix par mois ne dit ni ce qui s\'ajoute la première année, ni qui dépose la DSN, ni ce que coûte une option. Nous avons relu les grilles et les conditions des quatre solutions classées, relevées le %s.</p>\n' % DATE
         + '      <h3>1. Ce qui s\'ajoute au prix affiché</h3>\n      ' + table(["Solution", "À connaître avant de s'abonner"], [["<strong>%s</strong>" % m["nom"], t] for m, t in EN_PLUS])
         + '      <h3>2. Trois calculs que les grilles ne font pas</h3>\n'
         + '      <p><strong>Le coût de la première année pour %d salariés.</strong> Douze mensualités, plus les frais de mise en place quand il y en a :</p>\n      ' % N1
         + table(["Solution", "Par mois", "Sur 12 mois", "Frais de mise en place", "Première année"],
                 [["<strong>%s</strong>" % m["nom"], e(c), e(c * 12), e(f) if f else "Aucun affiché", "<strong>%s</strong>" % e(t)] for t, m, c, f in pa])
         + '      <p style="color:var(--gray-600);font-size:.9rem;">Prix HT. Fiche-Paie.net descend à %s par an en formule annuelle. malibou revient à %s de moins que PayFit sur la première année, frais de mise en place compris, et les bulletins y sont produits par un gestionnaire de paie.</p>\n'
         % (e(ANNUEL_FP[6]), e(pf[0] - mb[0]))
         + '      <p><strong>Fiche-Paie.net : à l\'unité ou en abonnement.</strong> Pour 1 salarié, douze fiches à l\'unité coûtent %s avec le pack de 12, contre %s par an en abonnement annuel et %s en abonnement mensuel. Pour 3 salariés, le pack de 36 fiches coûte %s, l\'abonnement annuel %s. '
           'L\'écart paie la DSN automatisée, le support téléphonique, l\'espace salariés et le solde de tout compte : à l\'unité, la DSN reste à déposer soi-même chaque mois.</p>\n'
         % (e(PACK[12]), e(ANNUEL_FP[1]), e(cout(FP, 1)[0] * 12), e(PACK[36]), e(ANNUEL_FP[3]))
         + '      <p><strong>PayFit ou malibou selon l\'effectif.</strong> PayFit Paie additionne un abonnement par palier et 20 € par collaborateur ; malibou facture 28 € par collaborateur, gestionnaire compris. Hors frais de mise en place, malibou est le moins cher des deux %s salariés ; PayFit Paie l\'est %s.</p>\n      '
         % (plages(moins_mb), plages(moins_pf))
         + table(["Salariés", "PayFit Paie", "malibou", "Écart"], [["<strong>%d</strong>" % n, e(cout(PF, n)[0]), e(cout(MB, n)[0]),
                 "%s de moins chez %s" % (e(abs(cout(PF, n)[0] - cout(MB, n)[0])), "malibou" if cout(MB, n)[0] < cout(PF, n)[0] else "PayFit")] for n in (5, 10, 12, 13, 15, 16, 20, 24)])
         + '      <h3>3. Outil par outil : à savoir avant de s\'abonner</h3>\n'
         + "".join('      <p><strong>%s.</strong> %s %s %s <strong>À choisir</strong> %s.</p>\n' % (m["nom"], m["affiche"], m["dsn"], m["engagement"], m["pour"]) for m in MARQUES)
         + '      <h3>4. Ce que classent les autres comparateurs, et ce que disent les clients</h3>\n'
         + '      <p>Pour situer notre classement, nous avons relevé les quatre premiers logiciels de trois autres comparatifs, dans l\'ordre de leur page, le %s.</p>\n      ' % DATE_AUTRES
         + table(["Comparatif", "1<sup>er</sup>", "2<sup>e</sup>", "3<sup>e</sup>", "4<sup>e</sup>"], [['<a href="%s" target="_blank" rel="nofollow noopener">%s</a>' % (u, n)] + top for n, u, top in AUTRES])
         + '      <p>PayFit est premier des trois. malibou figure dans les quatre premiers de %d comparatifs sur trois, macompta.fr d\'un seul. Fiche-Paie.net, premier de notre classement, est septième dans chacun des trois. Ces listes mêlent des logiciels, des services avec gestionnaire et des éditeurs destinés aux cabinets ; nos critères sont décrits dans la <a href="/methodologie.html">méthodologie</a>.</p>\n'
         % cites.get("malibou", 0)
         + '      <p><strong>Les notes des clients sur Trustpilot</strong>, relevées le %s :</p>\n      ' % DATE_AUTRES
         + table(["Solution", "Note sur 5", "Nombre d'avis", "Page notée"], [["<strong>%s</strong>" % a, b, c, d] for a, b, c, d in TRUSTPILOT])
         + "      <!--/paie-analyse-->\n")
    return h


def questions():
    pa = premiere_annee(); moins_mb, moins_pf = duel()
    return [("Combien coûte un logiciel de paie la première année pour %d salariés ?" % N1,
             " ; ".join("%s chez %s" % (plat(e(t)), m["nom"]) for t, m, c, f in pa) + ". Prix HT, douze mensualités ; chez malibou, le total comprend %s de frais de mise en place (50 € par salarié)." % plat(e(MISE_EN_PLACE["malibou"] * N1))),
            ("Fiche de paie à l'unité ou abonnement : que choisir chez Fiche-Paie.net ?",
             "Pour 1 salarié, douze fiches à l'unité coûtent %s avec le pack de 12, contre %s par an en abonnement annuel. L'abonnement ajoute la DSN automatisée, le support téléphonique, l'espace salariés et le solde de tout compte ; à l'unité, la DSN reste à déposer soi-même." % (plat(e(PACK[12])), plat(e(ANNUEL_FP[1])))),
            ("PayFit ou malibou : lequel est le moins cher ?",
             "Hors frais de mise en place, malibou (28 € par collaborateur, gestionnaire de paie compris) coûte moins que PayFit Paie %s salariés ; PayFit Paie est moins cher %s salariés. malibou ajoute 50 € par salarié le premier mois et n'est accessible qu'à partir de 5 salariés." % (plages(moins_mb), plages(moins_pf))),
            ("Qui dépose la DSN avec un logiciel de paie ?",
             " ".join("%s : %s" % (m["nom"], m["dsn"]) for m in MARQUES))]


def main():
    t = open(MAIN, encoding="utf-8").read()
    t = re.sub(r"<!--paie-analyse-->.*?<!--/paie-analyse-->\n", "", t, flags=re.S)
    i = t.index('<h2 id="sources">'); i = t.rfind("\n", 0, i) + 1
    t = t[:i] + section() + t[i:]
    qr, ajout = questions(), []
    for q, a in qr:
        if '<div class="faq-question">%s <span>' % q in t:
            t = re.sub(r'(<div class="faq-question">%s <span>\+</span></div><div class="faq-answer">).*?(</div>)' % re.escape(q), lambda x: x.group(1) + a + x.group(2), t, count=1, flags=re.S)
        else: ajout.append((q, a))
    if ajout:
        m = re.search(r'<div class="faq"><h2>❓ Questions fréquentes</h2>', t)
        t = t[:m.end()] + "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % x for x in ajout) + t[m.end():]
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if not isinstance(d, dict) or d.get("@type") != "FAQPage": return x.group(0)
        par = {e_["name"]: e_ for e_ in d["mainEntity"]}
        for q, a in qr:
            if q in par: par[q]["acceptedAnswer"]["text"] = plat(a)
            else: d["mainEntity"].insert(0, {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plat(a)}})
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, t, flags=re.S)
    open(MAIN, "w", encoding="utf-8").write(t)
    print("paie : analyse posée, %d questions" % len(qr))


if __name__ == "__main__":
    main()
