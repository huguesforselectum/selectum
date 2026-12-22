#!/usr/bin/env python3
"""Pages TPE par métier : 20 pages reconstruites, les autres supprimées et redirigées (21/12/2026).

    python3 tools/gen_tpe_metiers.py      (depuis la racine du repo ; idempotent)

- reconstruit les 20 pages de tools/tpe_metiers_data.py : réponse rapide, ce qui compte dans le métier,
  simulation de coût sur un profil type (modifiable), classement général, fonctions, questions, sources ;
- supprime les autres pages métier, ajoute leurs redirections 301 dans _redirects, retire leurs liens et
  leurs lignes du sitemap ;
- étoffe le comparatif principal (seuils de bascule, coût annuel, tableau par métier, questions).
Classement et notes : ceux du comparatif principal (source unique). Coûts : tools/tpe_tarifs.py.
"""
import glob, html as H, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tpe_tarifs as T
import tpe_metiers_data as D

MAIN = "comparatifs/terminaux-paiement.html"
PAGE = "comparatifs/meilleur-tpe-%s.html"
URL = "/comparatifs/meilleur-tpe-%s.html"
ALIAS = {"Zettle": T.PP, "PayPal Zettle": T.PP, "PayPal POS": T.PP}
JSON_LD = r'<script type="application/ld\+json">(.*?)</script>'


def lire(f): return open(f, encoding="utf-8").read()
def ecrire(f, t): open(f, "w", encoding="utf-8").write(t)
def cells(r): return [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]


def principal():
    t = lire(MAIN); T.verifier(t)
    bloc = re.search(r'<div class="offers-list">.*?(?=\s*<p class="rank-note")', t, re.S).group(0)
    noms = [x.strip() for x in re.findall(r'class="(?:tp-name|offer-name)">([^<]+)', bloc)]
    notes = re.findall(r'class="(?:tp-score|offer-score-mini)"><b>([\d,]+)</b>', bloc)
    tab = re.search(r'<h2 id="tableau">.*?</table>', t, re.S).group(0)
    grille = {c[0]: c[1:] for c in (cells(r) for r in re.findall(r"<tr>.*?</tr>", tab, re.S)) if len(c) == 5 and c[0] != "Solution"}
    assert len(noms) == len(notes) == 5 and all(a["n"] in grille for a in T.ACTEURS), (noms, notes)
    return {"cartes": bloc, "noms": noms, "notes": notes, "grille": grille}


def jetons(m):
    v, p = m["v"], m["p"]
    sim = T.simulation(v); ok = [r for r in sim if not r["hors"]]
    b1, b2 = T.moins_chers(v), T.moins_chers(v, True)
    c_sans = v * 1.75 / 100; c_plus = v * 0.89 / 100 + 19
    j = dict(v=T.entier(v), p=T.entier(p), n=T.entier(round(v / p, -1) if v / p >= 100 else v / p),
             t175=T.eur(p * 0.0175), t165=T.eur(p * 0.0165), t089=T.eur(p * 0.0089), t07=T.eur(p * 0.007),
             ecart_an=T.entier((max(r["c"] for r in ok) - min(r["c"] for r in ok)) * 12), eco_mois=T.eur(c_sans - b1[0]["c"]),
             c_plus=T.eur(c_plus), c_sans=T.eur(c_sans), eco_plus_an=T.entier((c_sans - c_plus) * 12),
             creux_plus=T.eur(1000 * 0.0089 + 19), creux_sans=T.eur(17.5), fixe_revolut=T.eur(round(v / p, -1) * 0.02),
             b1=T.libelle(b1), c1=T.eur(b1[0]["c"]), b2=T.libelle(b2), c2=T.eur(b2[0]["c"]),
             compte1=", compte pro compris" if b1[0]["compte"] else "")
    return j, sim, b1, b2


SCRIPT = """<script>(function(){var A=__DATA__,NV=0;
function eur(x){return x.toLocaleString('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2})+' €';}
function ent(x){return Math.round(x).toLocaleString('fr-FR');}
function pc(t){return String(t).replace('.',',')+' %';}
function best(a,v){var b=null;a.plans.forEach(function(p){var t=(a.palier&&v>=a.palier[0])?a.palier[1]:p[1],w=a.virements&&a.virements[p[0]],x=w?Math.max(0,NV-w[1])*w[0]:0,c=v*t/100+p[2]+x;if(!b||c<b.c-1e-9)b={f:p[0],t:t,abo:p[2],x:x,c:c};});b.hors=!!(a.minimum&&v<a.minimum);if(b.hors)b.c+=a.redevance;return b;}
function nom(r){return r.a.plans.length>1?r.a.n+' ('+r.b.f+')':r.a.n;}
function mini(rs){var m=Math.min.apply(null,rs.map(function(r){return r.b.c;}));var g=rs.filter(function(r){return Math.abs(r.b.c-m)<0.005;});return {t:g.length>1?g.map(nom).join(' et ')+', à égalité':nom(g[0]),c:m,compte:!!g[0].a.compte};}
function calc(){var v=Math.max(0,parseFloat(document.getElementById('tpe-v').value)||0),p=Math.max(0,parseFloat(document.getElementById('tpe-p').value)||0);NV=Math.max(0,parseInt(document.getElementById('tpe-n').value,10)||0);
var rows=document.querySelectorAll('#tpe-sim tbody tr'),res=A.map(function(a){return {a:a,b:best(a,v)};});
res.forEach(function(r,i){var td=rows[i].children;td[1].textContent=r.b.f+' : '+pc(r.b.t)+(r.b.abo?' + '+ent(r.b.abo)+' €/mois':'')+(r.b.x?' + '+ent(r.b.x)+' € de virements':'');td[2].innerHTML='<strong>'+eur(r.b.c)+(r.b.hors?'*':'')+'</strong>';td[3].textContent=eur(r.b.c*12)+(r.b.hors?'*':'');td[4].textContent=eur(p*r.b.t/100);});
var ok=res.filter(function(r){return !r.b.hors;}),x=mini(ok),y=mini(ok.filter(function(r){return !r.a.compte;}));
var s='Pour <strong>'+ent(v)+' €</strong> encaissés par carte chaque mois, le moins cher est <strong>'+x.t+'</strong> : <strong>'+eur(x.c)+'</strong> par mois'+(x.compte?', compte pro compris':'')+'.';
if(x.compte)s+=' Sans compte pro : <strong>'+y.t+'</strong>, '+eur(y.c)+'.';
document.getElementById('tpe-verdict').innerHTML=s;var e=document.getElementById('tpe-pth');if(e)e.textContent='Commission sur un ticket de '+ent(p)+' €';}
['tpe-v','tpe-p','tpe-n'].forEach(function(i){document.getElementById(i).addEventListener('input',calc);});})();</script>"""


def bloc_simulation(m, j, sim, b1, b2):
    v, p = m["v"], m["p"]
    lignes = ""
    for r in sim:
        et = "*" if r["hors"] else ""
        lignes += ("<tr><td><strong>%s</strong></td><td>%s</td><td><strong>%s%s</strong></td><td>%s%s</td><td>%s</td><td>%s</td></tr>"
                   % (r["n"], T.formule(r), T.eur(r["c"]), et, T.eur(r["c"] * 12), et, T.eur(p * r["taux"] / 100), r["materiel"]))
    verdict = "Pour <strong>%s €</strong> encaissés par carte chaque mois, le moins cher est <strong>%s</strong> : <strong>%s</strong> par mois%s." % (j["v"], j["b1"], j["c1"], j["compte1"])
    if b1[0]["compte"]:
        verdict += " Sans compte pro : <strong>%s</strong>, %s." % (j["b2"], j["c2"])
    data = json.dumps([{k: a[k] for k in ("n", "plans", "compte", "minimum", "redevance", "palier", "virements") if k in a} for a in T.ACTEURS], ensure_ascii=False)
    style = "width:110px;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:1rem;"
    out = ('<h2 id="simulation">💶 Simulation : combien coûte un TPE %s ?</h2>\n' % m["lieu"]
           + '<p><strong>Profil type retenu :</strong> %s € encaissés par carte chaque mois, ticket moyen de %s €, soit environ %s paiements. C\'est une hypothèse de calcul, pas une statistique : remplacez-la par vos chiffres.</p>\n' % (j["v"], j["p"], j["n"])
           + '<div class="highlight-box" style="display:flex;flex-wrap:wrap;gap:16px;align-items:center;"><label>Encaissements carte par mois <input id="tpe-v" type="number" inputmode="numeric" min="0" step="100" value="%d" style="%s"> €</label><label>Ticket moyen <input id="tpe-p" type="number" inputmode="numeric" min="0" step="1" value="%d" style="%s"> €</label><label>Virements myPOS vers votre banque, par mois <input id="tpe-n" type="number" inputmode="numeric" min="0" step="1" value="0" style="%s"></label></div>\n' % (v, style, p, style, style)
           + '<div class="comparison-table-wrap"><table class="comparison-table" id="tpe-sim"><thead><tr><th>Solution</th><th>Formule la plus avantageuse</th><th>Coût par mois</th><th>Coût par an</th><th id="tpe-pth">Commission sur un ticket de %s €</th><th>Terminal dès (HT)</th></tr></thead><tbody>%s</tbody></table></div>\n' % (j["p"], lignes)
           + '<p id="tpe-verdict" class="highlight-box" style="display:block;">💡 %s</p>\n' % verdict
           + '<p style="color:var(--gray-600);font-size:.9rem;">Coût = commission × encaissements + abonnement éventuel, hors achat du terminal, pour des cartes de particuliers européennes en présentiel. Qonto : compte pro compris (9 € HT par mois), 0,5 %% à partir de 20 000 € encaissés par mois. %s : indiquez leur nombre dans le simulateur. *Flatpay engage pour 36 mois et demande 1 300 € encaissés par mois ; en dessous, une redevance de 50 € HT s\'ajoute, et son taux se négocie sous le maximum de 1,29 %%. Grilles officielles vérifiées le %s : <a href="/comparatifs/terminaux-paiement.html#sources">sources et détail dans le comparatif des terminaux de paiement</a>.</p>\n' % (T.NOTE_MYPOS, T.DATE_TARIFS))
    if m["autres"]:
        f = m["autres"]; q = next(r for r in sim if r["n"] == "Qonto")["c"]; fl = next(r for r in sim if r["n"] == "Flatpay")["c"]
        qmix = v * ((1 - f) * 0.7 + f * T.QONTO_AUTRES_CARTES) / 100 + 9
        s = (1.29 - 0.7 - 900 / v) / (T.QONTO_AUTRES_CARTES - 0.7) * 100
        out += ('<h3 id="autres-cartes">Cartes professionnelles et étrangères : ce qui change</h3>\n<p>Les coûts du tableau valent pour des cartes de particuliers européennes. Le taux Qonto passe de 0,7 %% à 2,6 %% sur les cartes professionnelles et hors Union européenne : si %d %% de vos encaissements viennent de ces cartes, Qonto revient à <strong>%s par mois au lieu de %s</strong>. Flatpay applique le même taux à toutes les cartes (1,29 %% au maximum, soit %s) : il devient moins cher que Qonto lorsque ces cartes dépassent <strong>%d %% de vos encaissements</strong>. Square ajoute 1,5 %% sur les cartes hors France. Pour SumUp et myPOS, vérifiez sur la grille le taux appliqué à ces cartes avec les formules Plus.</p>\n'
                % (round(f * 100), T.eur(qmix), T.eur(q), T.eur(fl), round(s)))
    return out + SCRIPT.replace("__DATA__", data) + "\n"


def a_retenir(nom, cols):
    b = T.FONCTIONS[nom]["bref"]
    x = ", ".join([b["base"]] + [b[c] for c in cols if c in b])
    return x[0].upper() + x[1:] + "."


def construire(slug, m, P):
    f = PAGE % slug; t = lire(f)
    j, sim, b1, b2 = jetons(m)
    fmt = lambda s: s.format(**j)
    par_nom = {r["n"]: r for r in sim}
    h1 = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))
    pour = re.search(r"TPE (pour [^:]+?)\s*:", h1).group(1).strip()

    rapide = ('<div id="reponse" class="intro-box" style="border-left:4px solid var(--blue);"><p style="margin:0;"><strong>Réponse rapide.</strong> Pour %s qui encaisse %s € par carte chaque mois (ticket moyen de %s €), le terminal le moins cher est <strong>%s</strong> : <strong>%s par mois</strong>%s, hors achat du terminal.%s %s Tous les tarifs sont dans notre <a href="/comparatifs/terminaux-paiement.html">comparatif des terminaux de paiement</a>.</p></div>\n'
              % (m["sujet"], j["v"], j["p"], j["b1"], j["c1"], j["compte1"], " Sans compte pro : <strong>%s</strong>, %s." % (j["b2"], j["c2"]) if b1[0]["compte"] else "", fmt(m["cle"])))
    sommaire = ('<p style="font-size:.9rem;color:var(--gray-600);"><strong>Sur cette page :</strong> <a href="#metier">ce qui compte %s</a> · <a href="#simulation">simulation de coût</a> · <a href="#classement">classement</a> · <a href="#fonctions">fonctions</a> · <a href="#questions">questions</a></p>\n' % m["lieu"])
    lig = ""
    for i, (n, note) in enumerate(zip(P["noms"], P["notes"]), 1):
        r = par_nom[ALIAS.get(n, n)]
        lig += "<tr><td><strong>%d</strong></td><td><strong>%s</strong></td><td>%s/10</td><td>%s%s</td><td>%s</td></tr>" % (i, n, note, T.eur(r["c"]), "*" if r["hors"] else "", a_retenir(ALIAS.get(n, n), m["cols"]))
    bref = ('<div id="en-bref" class="intro-box" style="background:#f0f6ff;border:1px solid #d6e4ff;border-radius:14px;padding:18px 20px;margin:18px 0;"><h2 style="margin-top:0;">⚡ En bref</h2>'
            '<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>#</th><th>Solution</th><th>Note</th><th>Coût par mois pour ce profil</th><th>À retenir %s</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p style="margin:10px 0 0;font-size:.9rem;color:var(--gray-600);">Classement et notes : ceux du comparatif général. Coût : %s € encaissés par mois, cartes de particuliers européennes, hors achat du terminal%s.</p></div>\n'
            % (m["lieu"], lig, j["v"], (" (*redevance Flatpay de 50 € comprise, minimum de 1 300 € non atteint)" if par_nom["Flatpay"]["hors"] else "") + ". %s. Flatpay : engagement de 36 mois" % T.NOTE_MYPOS))
    besoins = '<h2 id="metier">Ce qui compte %s</h2>\n' % m["lieu"] + "".join("<h3>%s</h3>\n<p>%s</p>\n" % (fmt(a), fmt(b)) for a, b in m["besoins"])
    classement = ('<h2 id="classement">🏆 Notre classement</h2>\n' + P["cartes"]
                  + '\n<p class="rank-note" style="font-size:.85rem;color:var(--gray-500);margin-top:12px;">Classement général Selectum, identique à celui du <a href="/comparatifs/terminaux-paiement.html">comparatif des terminaux de paiement</a> : les notes ne changent pas d\'un métier à l\'autre. Ce qui change, c\'est le coût pour votre profil, calculé dans la simulation. Qonto et PayPal POS ont la même note (8,6) ; Qonto passe devant car il est moins cher dès 5 000 € encaissés par mois, à condition d\'avoir un compte pro Qonto.</p>\n')
    cols = m["cols"]
    fonctions = ('<h2 id="fonctions">Fonctions utiles %s, solution par solution</h2>\n<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Solution</th>%s<th>Versement</th><th>Abonnement ou compte</th></tr></thead><tbody>%s</tbody></table></div>\n'
                 '<p style="color:var(--gray-600);font-size:.9rem;">Fonctions relevées sur les sites officiels le %s.</p>\n'
                 % (m["lieu"], "".join("<th>%s</th>" % T.ENTETES[c] for c in cols),
                    "".join("<tr><td><strong>%s</strong></td>%s<td>%s</td><td>%s</td></tr>" % (a["n"], "".join("<td>%s</td>" % T.FONCTIONS[a["n"]][c] for c in cols), P["grille"][a["n"]][3], P["grille"][a["n"]][1]) for a in T.ACTEURS),
                    T.DATE_FONCTIONS))
    tous = " · ".join("%s %s%s" % (r["n"], T.eur(r["c"]), " (redevance de 50 € comprise)" if r["hors"] else "") for r in sim)
    faq = [("Quel est le meilleur TPE %s ?" % pour, "Pour %s € encaissés par mois avec un ticket moyen de %s €, le moins cher est %s : %s par mois%s.%s Au classement général Selectum, %s est n°1 (%s/10), devant %s (%s/10)."
            % (j["v"], j["p"], j["b1"], j["c1"], j["compte1"], " Sans compte pro : %s, %s." % (j["b2"], j["c2"]) if b1[0]["compte"] else "", P["noms"][0], P["notes"][0], P["noms"][1], P["notes"][1])),
           ("Combien coûte un TPE %s ?" % pour, "Pour %s € encaissés par carte chaque mois, hors achat du terminal : %s. Le terminal s'achète une fois, de 0 € avec Tap to Pay à 199 € HT." % (j["v"], tous))]
    faq += [(fmt(q), fmt(a)) for q, a in m["faq"]]
    faq.append(("Comment cette simulation est-elle calculée ?", "Coût mensuel = commission × encaissements par carte + abonnement éventuel, avec la formule la plus avantageuse de chaque acteur, pour des cartes de particuliers européennes en présentiel. Pour myPOS, le coût est donné hors virements vers votre banque (1 € l'un avec la formule One, 15 gratuits par mois avec Plus, 30 avec Pro) : le simulateur vous laisse indiquer leur nombre. Les taux viennent des grilles officielles vérifiées le %s. Le profil type est une hypothèse, modifiable dans le simulateur." % T.DATE_TARIFS))
    faq_html = '<div class="faq" id="questions"><h2>❓ Questions fréquentes</h2>' + "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % (H.escape(q, False), H.escape(a, False)) for q, a in faq) + "</div>\n"
    src = []
    for k in m["src"]:
        src += [x for x in T.SOURCES[k] if x not in src]
    sources = ('<h2 id="sources">📑 Sources</h2>\n<ul style="color:var(--gray-600);font-size:.9rem;"><li>Tarifs : grilles officielles vérifiées le %s, listées dans le <a href="/comparatifs/terminaux-paiement.html#sources">comparatif des terminaux de paiement</a></li>%s</ul>\n'
               % (T.DATE_TARIFS, "".join('<li>%s — <a href="%s" target="_blank" rel="nofollow noopener">page consultée le %s</a></li>' % (a, b, T.DATE_FONCTIONS) for a, b in src)))
    liens = ('<div class="rel-links"><h2>À lire aussi</h2><div class="rel-list"><a href="/comparatifs/terminaux-paiement.html" class="rel-chip">Comparatif des terminaux de paiement →</a><a href="/outils/calculateur-cout-tpe.html" class="rel-chip">🧮 Calculateur de coût TPE →</a>'
             '<a href="/comparatifs/tpe-sans-abonnement.html" class="rel-chip">TPE sans abonnement →</a><a href="/comparatifs/meilleur-tpe-pas-cher.html" class="rel-chip">TPE pas cher →</a><a href="/comparatifs/meilleur-tpe-mobile.html" class="rel-chip">TPE mobile →</a></div></div>\n')
    milieu = rapide + sommaire + bref + besoins + bloc_simulation(m, j, sim, b1, b2) + classement + fonctions + faq_html + sources + liens

    a = re.search(r'<div class="affiliate-notice">.*?</div>', t, re.S).end(); b = t.index("</main>")
    t = t[:a] + "\n" + milieu + "    " + t[b:]
    # maillage de bas de page : les 19 autres métiers
    autres = "".join('<a href="%s" class="rel-chip">TPE %s →</a>' % (URL % s, x["nom"]) for s, x in D.M.items() if s != slug)
    t = re.sub(r'(<div class="container-article" data-maillage="1"[^>]*><div class="rel-links"><h2>)[^<]*(</h2><div class="rel-list">).*?(</div></div></div>)',
               lambda x: x.group(1) + "Terminaux de paiement : les autres métiers" + x.group(2) + autres + x.group(3), t, count=1, flags=re.S)
    # en-tête
    t = re.sub(r'(<p class="updated">)[^<]*(</p>)', r"\g<1>🗓️ Mis à jour le %s — Analysé par notre équipe\g<2>" % T.DATE_MAJ, t, count=1)
    desc = "TPE %s : coût simulé pour %s € encaissés par mois (%s : %s), ce qui compte %s, classement 2027 et simulateur." % (pour, j["v"], j["b1"], j["c1"], m["lieu"])
    t = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda x: x.group(1) + H.escape(desc) + x.group(2), t, count=1)
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if d.get("@type") == "ItemList":
            d["itemListElement"] = [{"@type": "ListItem", "position": i, "name": n} for i, n in enumerate(P["noms"], 1)]
        elif d.get("@type") == "FAQPage":
            d["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in faq]
        else: return x.group(0)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    t = re.sub(JSON_LD, ld, t, flags=re.S)
    ecrire(f, t)
    return j, b1, b2


def supprimer_et_rediriger():
    cible = {x: k for k, v in D.VERS.items() for x in v}
    dest = lambda k: "/comparatifs/%s.html" % (k if k == D.PRINCIPAL else "meilleur-tpe-" + k)
    n = 0
    for x in cible:
        if os.path.exists(PAGE % x): os.remove(PAGE % x); n += 1
    r = lire("_redirects")
    if "# Pages TPE par métier regroupées" not in r:
        r = r.rstrip("\n") + "\n\n# Pages TPE par métier regroupées le 21/12/2026 (20 pages conservées)\n"
    for x, k in sorted(cible.items()):
        for src in (URL % x, (URL % x)[:-5]):
            ligne = "%s  %s 301" % (src, dest(k))
            if not re.search(r"^%s\s" % re.escape(src), r, re.M): r += ligne + "\n"
    ecrire("_redirects", r)
    # liens (tous des puces « rel-chip ») et sitemap
    pat = re.compile(r'<a href="/comparatifs/meilleur-tpe-(%s)\.html" class="rel-chip">[^<]*</a>' % "|".join(map(re.escape, cible)))
    reste = re.compile(r'meilleur-tpe-(%s)\.html' % "|".join(map(re.escape, cible)))
    nl = 0
    for f in glob.glob("**/*.html", recursive=True):
        if f.startswith(("prospection/", "youtube/", "node_modules/")): continue
        t = lire(f); t2 = pat.sub("", t)
        t2 = reste.sub(lambda x: dest(cible[x.group(1)]).split("/")[-1], t2)
        if t2 != t: ecrire(f, t2); nl += 1
    s = lire("sitemap.xml")
    s2 = re.sub(r'[ \t]*<url><loc>https://selectum\.fr/comparatifs/meilleur-tpe-(%s)\.html</loc>.*?</url>\n' % "|".join(map(re.escape, cible)), "", s)
    for k in D.M:
        s2 = re.sub(r'(<loc>https://selectum\.fr/comparatifs/meilleur-tpe-%s\.html</loc><lastmod>)[^<]*' % re.escape(k), r"\g<1>2026-12-21", s2)
    s2 = re.sub(r'(<loc>https://selectum\.fr/comparatifs/terminaux-paiement\.html</loc><lastmod>)[^<]*', r"\g<1>2026-12-21", s2)
    ecrire("sitemap.xml", s2)
    return n, nl


def poser_questions(t, nq):
    """Met à jour la réponse des questions déjà présentes (bloc visible et données FAQ), ajoute les autres."""
    for q, a in nq:
        pat = re.compile(r'(<div class="faq-question">%s <span>\+</span></div><div class="faq-answer">).*?(</div>)' % re.escape(q), re.S)
        if pat.search(t):
            t = pat.sub(lambda x: x.group(1) + a + x.group(2), t, count=1)
        else:
            faq1 = re.search(r'<div class="faq"><h2>❓ Questions fréquentes</h2>.*?</div></div></div>', t, re.S)
            pos = faq1.end() - len("</div>")
            t = t[:pos] + '<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % (q, a) + t[pos:]
    fait = []
    def ld(x):
        try: d = json.loads(x.group(1))
        except Exception: return x.group(0)
        if not isinstance(d, dict) or d.get("@type") != "FAQPage" or fait: return x.group(0)
        fait.append(1); r = dict(nq); vus = set()
        for e in d["mainEntity"]:
            if e["name"] in r: e["acceptedAnswer"]["text"] = r[e["name"]]; vus.add(e["name"])
        d["mainEntity"] += [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in nq if q not in vus]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    return re.sub(JSON_LD, ld, t, flags=re.S)


def maj_principale():
    """Parties écrites à la main du comparatif principal, alignées sur tools/tpe_tarifs.py (22/12/2026)."""
    t = lire(MAIN)
    t = t.replace("0,7 % cartes UE (0,5 % au-delà de 20 000 €/mois)", "0,7 % cartes UE (0,5 % dès 20 000 €/mois)")
    t = t.replace("<td>Aucun frais mensuel</td><td>0 € au démarrage</td>", "<td>Aucun frais mensuel · engagement de 36 mois · 50 € HT par mois sous 1 300 € encaissés</td><td>0 € au démarrage</td>")
    for d in ("16 décembre 2026", "21 décembre 2026"):
        t = t.replace(d, T.DATE_TARIFS)
    # tableau de simulation écrit à la main : chiffres recalculés
    seg = re.search(r'(<h2 id="simulation">.*?<tbody>)(.*?)(</tbody>)', t, re.S)
    vols = (1000, 5000, 10000); sims = [T.simulation(v) for v in vols]; lig = ""
    for i, a in enumerate(T.ACTEURS):
        sous = {"Qonto": " <small>(+ compte dès 9 €)</small>", "Flatpay": " <small>(taux max)</small>", "myPOS": " <small>(hors virements)</small>"}.get(a["n"], "")
        cel = "".join("<td>%s%s%s</td>" % (T.eur(s[i]["c"]), "*" if s[i]["hors"] else "", " <small>(%s)</small>" % ("sans abo" if s[i]["f"] == "sans abonnement" else s[i]["f"]) if len(a["plans"]) > 1 else "") for s in sims)
        lig += "\n        <tr><td><strong>%s</strong>%s</td>%s</tr>" % (a["n"], sous, cel)
    t = t[:seg.start(2)] + lig + "\n      " + t[seg.end(2):]
    t = t.replace("*Flatpay applique un chiffre d'affaires minimum de 1 300 €/mois (sinon redevance de 50 €) et un taux négociable sous le maximum de 1,29 %.",
                  T.NOTE_MYPOS + ". *Flatpay engage pour 36 mois et applique un minimum de 1 300 € encaissés par mois : en dessous, la redevance de 50 € HT est comprise dans le coût affiché ; son taux se négocie sous le maximum de 1,29 %.")
    t = t.replace("le <strong>sans-abonnement</strong> (SumUp, Square) est le plus économique", "le <strong>sans-abonnement</strong> (SumUp, myPOS, Square) est le plus économique")
    t = t.replace("Qonto et Zettle ont la même note (8,6)", "Qonto et PayPal POS ont la même note (8,6)")
    t = re.sub(r"myPOS : \d+ virements par mois vers votre banque compris \(1 € l'un avec la formule One\)\.", T.NOTE_MYPOS + ".", t)
    ecrire(MAIN, t)


DUELS = {"sumup": "SumUp", "mypos": "myPOS", "zettle": T.PP, "square": "Square", "flatpay": "Flatpay"}


def duels(P):
    """Bloc « les chiffres » des duels entre terminaux : mêmes taux et mêmes coûts que le comparatif principal."""
    n = 0
    def c(nom, v):
        r = next(x for x in T.simulation(v) if x["n"] == nom); a = next(x for x in T.ACTEURS if x["n"] == nom)
        return "%s%s%s" % (T.eur(r["c"]), "*" if r["hors"] else "", " (%s)" % ("sans abo" if r["f"] == "sans abonnement" else r["f"]) if len(a["plans"]) > 1 else "")
    for f in sorted(glob.glob("comparatifs/*-vs-*.html")):
        m = re.match(r"comparatifs/(\w+)-vs-(\w+)\.html$", f)
        if not m or m.group(1) not in DUELS or m.group(2) not in DUELS: continue
        t = lire(f)
        if "<!--chiffres-tpe-->" not in t: continue
        A, B = DUELS[m.group(1)], DUELS[m.group(2)]; g = P["grille"]
        lignes = [("Commission en présentiel (cartes européennes)", g[A][0], g[B][0]), ("Abonnement", g[A][1], g[B][1]), ("Matériel dès", g[A][2], g[B][2]), ("Versement des fonds", g[A][3], g[B][3])]
        lignes += [("Coût pour %s € encaissés par mois" % T.entier(v), c(A, v), c(B, v)) for v in (1000, 5000, 10000)]
        rows = "".join("<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td></tr>" % tuple(H.escape(x, quote=False) for x in l) for l in lignes)
        note = "Coût mensuel estimé = commission × encaissements carte + abonnement éventuel, hors achat du matériel, avec la formule la plus avantageuse de chaque acteur au volume indiqué. À titre indicatif."
        if "myPOS" in (A, B):
            note += " " + T.NOTE_MYPOS + "."
        if "Flatpay" in (A, B):
            note += " *Flatpay : engagement de 36 mois ; taux maximum de 1,29 %, négociable ; redevance de 50 € HT comprise sous 1 300 € encaissés par mois."
        bloc = ('<!--chiffres-tpe--><h2 id="chiffres">%s vs %s : les chiffres</h2>\n'
                '    <p style="color:var(--gray-600);font-size:.95rem;">Tarifs relevés sur les grilles officielles des deux acteurs (tableau vérifié le %s). '
                'Détail et sources dans notre <a href="/comparatifs/terminaux-paiement.html#sources">comparatif des terminaux de paiement</a>.</p>\n'
                '    <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Critère</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>\n'
                '    <p style="color:var(--gray-500);font-size:.85rem;">%s</p><!--/chiffres-tpe-->') % (A, B, T.DATE_TARIFS, A, B, rows, note)
        t2 = re.sub(r"<!--chiffres-tpe-->.*?<!--/chiffres-tpe-->", lambda x: bloc, t, flags=re.S)
        if t2 != t: ecrire(f, t2); n += 1
    return n


def calculateur():
    """Simulateur de coût TPE : palier Qonto à 0,5 % et virements myPOS, comme dans tools/tpe_tarifs.py."""
    f = "outils/calculateur-cout-tpe.html"; t = lire(f); t0 = t
    t = t.replace("// Grilles officielles vérifiées le 16/12/2026 (Qonto : 18/12/2026)", "// Grilles officielles vérifiées le 22/12/2026")
    t = t.replace('taux réduit 0,5 % dès 20 000 €/mois non simulé.', 'taux de 0,5 % appliqué dès 20 000 €/mois. myPOS : virements vers la banque saisis par le visiteur (1 € en One, 15 gratuits en Plus, 30 en Pro).')
    t = t.replace('{f:"Terminal + compte pro Basic",com:0.7,abo:9}]},', '{f:"Terminal + compte pro Basic",com:0.7,abo:9,palier:[20000,0.5]}]},')
    t = t.replace('{f:"One",com:1.69,abo:0},\n   {f:"Plus",com:0.89,abo:19},\n   {f:"Pro",com:0.79,abo:39}]},', '{f:"One",com:1.69,abo:0,vir:[1,0]},\n   {f:"Plus",com:0.89,abo:19,vir:[0.5,15]},\n   {f:"Pro",com:0.79,abo:39,vir:[0.25,30]}]},')
    t = t.replace('function planCost(p,ca){return ca*p.com/100+p.abo;}',
                  'var NV=0;\nfunction taux(p,ca){return (p.palier&&ca>=p.palier[0])?p.palier[1]:p.com;}\nfunction virs(p){return p.vir?Math.max(0,NV-p.vir[1])*p.vir[0]:0;}\nfunction planCost(p,ca){return ca*taux(p,ca)/100+p.abo+virs(p);}')
    t = t.replace("var best=a.plans.map(function(p){return {f:p.f,com:p.com,abo:p.abo,total:planCost(p,ca)};})", "var best=a.plans.map(function(p){return {f:p.f,com:taux(p,ca),abo:p.abo+virs(p),total:planCost(p,ca)};})")
    t = t.replace("'</td><td>'+p.com.toLocaleString(\"fr-FR\")+' %</td><td>'+fmt(p.abo)+'</td>", "'</td><td>'+taux(p,ca).toLocaleString(\"fr-FR\")+' %</td><td>'+fmt(p.abo+virs(p))+'</td>")
    t = t.replace("· abonnement '+fmt(r.abo)+' — soit", "· abonnement et virements '+fmt(r.abo)+' — soit")
    t = t.replace("Le taux passe à 0,5 % à partir de 20 000 € encaissés par mois (non simulé ici, le calcul retient 0,7 %) et à 2,6 %", "Le taux passe à 0,5 % à partir de 20 000 € encaissés par mois (appliqué par le calcul) et à 2,6 %")
    t = t.replace("Prix publics relevés le 16 décembre 2026.", "Prix publics relevés le %s." % T.DATE_TARIFS).replace(" (relevé le 18 décembre 2026)", "").replace(" (vérifié le 18 décembre 2026)", "")
    t = t.replace("16 décembre 2026", T.DATE_TARIFS)
    t = t.replace("<th>Commission</th><th>Abonnement</th><th>Coût / mois</th>", "<th>Commission</th><th>Abonnement et virements</th><th>Coût / mois</th>")
    note = "Coût mensuel = <strong>commission × CA carte + abonnement</strong>, à votre volume. La formule retenue ci-dessus est surlignée."
    t = t.replace(note, "Coût mensuel = <strong>commission × CA carte + abonnement + frais de virement</strong>, à votre volume. La formule retenue ci-dessus est surlignée.")
    # aucun nombre de virements supposé : le visiteur saisit le sien
    t = re.sub(r"var NV=\d+;", "var NV=0;", t)
    t = t.replace("myPOS : NV virements par mois vers la banque (1 € en One, 15 gratuits en Plus, 30 en Pro).", "myPOS : virements vers la banque saisis par le visiteur (1 € en One, 15 gratuits en Plus, 30 en Pro).")
    if 'id="nv"' not in t:
        champ = '<input type="number" id="ca" value="5000" min="0" step="100"></div>'
        assert champ in t
        t = t.replace(champ, champ + '\n  <div class="tool-row"><label for="nv">Virements myPOS vers votre banque / mois</label><input type="number" id="nv" value="0" min="0" step="1"></div>', 1)
    if 'getElementById("nv")' not in t:
        ca = ' var ca=parseFloat(document.getElementById("ca").value)||0;'
        assert ca in t
        t = t.replace(ca, ca + '\n NV=Math.max(0,parseInt(document.getElementById("nv").value,10)||0);', 1)
    t = re.sub(r"(frais de virement</strong>, à votre volume\. La formule retenue ci-dessus est surlignée\.)[^<]*",
               lambda x: x.group(1) + " myPOS : indiquez ci-dessus votre nombre de virements par mois vers votre banque (1 € l'un avec la formule One, 15 gratuits avec Plus, 30 avec Pro).", t, count=1)
    if t != t0: ecrire(f, t)
    return "palier:[20000,0.5]" in t and "vir:[1,0]" in t and "function virs" in t


def etoffer_principal(resume):
    t = lire(MAIN)
    su = T.ACTEURS[0]["plans"]; my = T.ACTEURS[3]["plans"]
    vols = [500, 1000, 2500, 5000, 10000, 15000, 20000]
    def cell(v, r):
        return "%s%s" % (T.eur(r["c"]), "*" if r["hors"] else "")
    lig = ""
    for v in vols:
        sim = T.simulation(v)
        lig += "<tr><td><strong>%s €</strong></td>%s<td>%s</td><td>%s</td></tr>" % (T.entier(v), "".join("<td>%s</td>" % cell(v, r) for r in sim), T.libelle(T.moins_chers(v, True)), T.libelle(T.moins_chers(v)))
    an = "".join("<tr><td><strong>%s</strong></td>%s<td>%s</td></tr>" % (r0["n"], "".join("<td>%s%s</td>" % (T.eur(T.simulation(v)[i]["c"] * 12, 0), "*" if T.simulation(v)[i]["hors"] else "") for v in (1000, 5000, 10000, 20000)), r0["materiel"]) for i, r0 in enumerate(T.simulation(5000)))
    met = "".join('<tr><td><a href="%s"><strong>%s</strong></a></td><td>%s € par mois · ticket de %s €</td><td>%s : %s</td><td>%s : %s</td></tr>'
                  % (URL % s, D.M[s]["nom"].capitalize(), j["v"], j["p"], j["b1"], j["c1"], j["b2"], j["c2"]) for s, (j, b1, b2) in resume.items())
    q_sq = 900 / (1.65 - 0.7); q_su = 900 / (1.75 - 0.7); MY = T.ACTEURS[3]
    plus = ("<!--tpe-plus-->\n"
        '      <h2 id="seuils">📊 Quel TPE est le moins cher selon vos encaissements ?</h2>\n'
        '      <p>Le terminal le moins cher n\'est pas le même à 1 000 € et à 10 000 € encaissés par mois. Le tableau reprend le calcul de la simulation sur sept volumes, avec la formule la plus avantageuse de chaque acteur.</p>\n'
        '      <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Encaissements carte par mois</th>%s<th>Le moins cher sans compte pro</th><th>Le moins cher, compte pro Qonto compris</th></tr></thead><tbody>%s</tbody></table></div>\n'
        '      <p style="color:var(--gray-500);font-size:.85rem;">Coût mensuel HT, cartes de particuliers européennes en présentiel, hors achat du terminal. Qonto : compte pro compris (9 € HT par mois), 0,5 %% à partir de 20 000 € encaissés par mois. NOTEMYPOS. *Flatpay : engagement de 36 mois ; redevance de 50 € comprise lorsque le minimum de 1 300 € encaissés n\'est pas atteint ; son taux se négocie sous le maximum de 1,29 %%.</p>\n'
        '      <h3>Les seuils de bascule</h3>\n      <ul>\n'
        '      <li><strong>SumUp Plus</strong> (0,89 %% + 19 € par mois) devient moins cher que SumUp sans abonnement (1,75 %%) à partir de <strong>%s € encaissés par mois</strong> ; SumUp Max (0,69 %% + 49 €) à partir de %s €.</li>\n'
        '      <li><strong>myPOS Plus</strong> (0,89 %% + 19 €) devient moins cher que myPOS One (1,69 %%) à partir de <strong>%s €</strong>, hors virements : chaque virement vers votre banque payé 1 € en formule One abaisse ce seuil de 125 € ; myPOS Pro (0,79 %% + 39 €) à partir de %s €.</li>\n'
        '      <li><strong>Qonto</strong> (0,7 %% + compte à 9 € HT) devient moins cher que Square (1,65 %%) à partir de <strong>%s €</strong> et qu\'un lecteur à 1,75 %% à partir de %s €. Si vous avez déjà un compte Qonto, seule la commission de 0,7 %% s\'ajoute. À partir de 20 000 € encaissés par mois, Qonto annonce 0,5 %%.</li>\n'
        '      <li><strong>Flatpay</strong> (1,29 %% au maximum, sans abonnement, engagement de 36 mois) est le moins cher sans compte pro entre 1 300 € et %s € encaissés par mois ; au-delà, SumUp Plus et myPOS Plus passent devant.</li>\n'
        '      <li><strong>Cartes professionnelles et hors Union européenne</strong> : Qonto passe de 0,7 %% à 2,6 %%, Square ajoute 1,5 %% hors France, Flatpay garde le même taux pour toutes les cartes.</li>\n      </ul>\n'
        '      <h3 id="cout-annuel">Coût sur un an</h3>\n'
        '      <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Solution</th><th>1 000 €/mois</th><th>5 000 €/mois</th><th>10 000 €/mois</th><th>20 000 €/mois</th><th>Terminal dès (HT, payé une fois)</th></tr></thead><tbody>%s</tbody></table></div>\n'
        '      <p style="color:var(--gray-500);font-size:.85rem;">Coût annuel = 12 × le coût mensuel de la simulation, hors achat du terminal et hors virements myPOS. *Redevance Flatpay comprise sous 1 300 € encaissés par mois.</p>\n'
        '      <h2 id="metiers">🧑‍🍳 Quel TPE pour quel métier ?</h2>\n'
        '      <p>Chaque page métier part d\'un profil type (une hypothèse de calcul, modifiable sur la page) et détaille ce qui est propre à l\'activité : titres-restaurant, pourboire, connexion en déplacement, cartes étrangères.</p>\n'
        '      <div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>Métier</th><th>Profil type simulé</th><th>Le moins cher (compte pro compris)</th><th>Le moins cher sans compte pro</th></tr></thead><tbody>%s</tbody></table></div>\n'
        "      <!--/tpe-plus-->\n"
        % ("".join("<th>%s</th>" % a["n"] for a in T.ACTEURS), lig, T.entier(T.seuil(su[0], su[1])), T.entier(T.seuil(su[1], su[2])), T.entier(T.seuil(my[0], my[1], MY)), T.entier(T.seuil(my[1], my[2], MY)),
           T.entier(q_sq), T.entier(q_su), T.entier(19 / (1.29 - 0.89) * 100), an, met)).replace("NOTEMYPOS", T.NOTE_MYPOS)
    if "<!--tpe-plus-->" in t:
        t = re.sub(r"<!--tpe-plus-->.*?<!--/tpe-plus-->\n", lambda x: plus, t, flags=re.S)
    else:
        t = t.replace('      <h2 id="sources">', plus + '      <h2 id="sources">', 1)
    # sommaire
    som = ('<p data-sommaire="1" style="font-size:.9rem;color:var(--gray-600);"><strong>Sur cette page :</strong> <a href="#classement">classement</a> · <a href="#tableau">commissions</a> · <a href="#simulation">simulation de coût</a> · <a href="#seuils">le moins cher selon le volume</a> · <a href="#cout-annuel">coût sur un an</a> · <a href="#metiers">par métier</a> · <a href="#sources">sources</a></p>\n      ')
    if 'data-sommaire="1"' not in t:
        t = t.replace('<div id="en-bref"', som + '<div id="en-bref"', 1)
    # dates de vérification alignées sur le titre du tableau et la ligne de confiance
    t = t.replace("vérifiées le 9 décembre 2026", "vérifiées le %s" % T.DATE_TARIFS).replace("vérifiés le <strong>9 décembre 2026</strong>", "vérifiés le <strong>%s</strong>" % T.DATE_TARIFS)
    # questions à réponse chiffrée
    s5 = {r["n"]: r for r in T.simulation(5000)}; s500 = {r["n"]: r for r in T.simulation(500)}
    b5 = T.moins_chers(5000, True)
    nq = [("Quel est le TPE le moins cher pour 5 000 € encaissés par mois ?", "Qonto : %s par mois, compte pro compris (0,7 %% + 9 € HT). Sans compte pro, %s à %s, devant Flatpay (%s au taux maximum, avec un engagement de 36 mois), Square (%s) et PayPal POS (%s)."
           % (T.eur(s5["Qonto"]["c"], 0), T.libelle(b5).replace(", à égalité", " sont à égalité"), T.eur(b5[0]["c"]), T.eur(s5["Flatpay"]["c"]), T.eur(s5["Square"]["c"]), T.eur(s5[T.PP]["c"]))),
          ("Quel est le TPE le moins cher pour 20 000 € encaissés par mois ?", "%s : %s par mois, compte pro compris, au taux de 0,5 %% que Qonto annonce à partir de 20 000 € encaissés par mois. Sans compte pro : %s, %s. Un lecteur à 1,75 %% sans abonnement coûterait 350 €." % (T.libelle(T.moins_chers(20000)), T.eur(T.moins_chers(20000)[0]["c"]), T.libelle(T.moins_chers(20000, True)), T.eur(T.moins_chers(20000, True)[0]["c"]))),
          ("Quel TPE pour moins de 1 000 € encaissés par mois ?", "Un lecteur sans abonnement : Square à 1,65 %%, SumUp ou PayPal POS à 1,75 %%. Pour 500 € encaissés, cela représente %s à %s par mois. myPOS affiche 1,69 %% (%s), plus 1 € par virement vers votre banque. Qonto ne devient moins cher qu'à partir de %s € encaissés, et Flatpay demande 1 300 € par mois au minimum."
           % (T.eur(s500["Square"]["c"]), T.eur(s500["SumUp"]["c"]), T.eur(s500["myPOS"]["c"]), T.entier(q_sq))),
          ("À partir de quel montant un abonnement TPE est-il rentable ?", "À partir de %s € encaissés par mois chez SumUp (Plus : 0,89 %% + 19 €) et de %s € chez myPOS (Plus : 0,89 %% + 19 €, hors virements vers votre banque). En dessous, le sans-abonnement coûte moins cher." % (T.entier(T.seuil(su[0], su[1])), T.entier(T.seuil(my[0], my[1], MY))))]
    t = poser_questions(t, nq)
    ecrire(MAIN, t)


if __name__ == "__main__":
    maj_principale()
    P = principal()
    resume = {s: construire(s, m, P) for s, m in D.M.items()}
    n, nl = supprimer_et_rediriger()
    etoffer_principal(resume)
    nd = duels(P); ok = calculateur()
    print("%d duels mis à jour · calculateur %s" % (nd, "à jour" if ok else "À VÉRIFIER"))
    print("%d pages métier reconstruites · %d pages supprimées · liens retirés dans %d fichiers" % (len(resume), n, nl))
