#!/usr/bin/env python3
"""Catégorie « logiciel de paie » (21/12/2026). À lancer depuis la racine du repo ; idempotent.
Génère : comparatifs/logiciel-paie.html (classement, tableaux, simulateur intégré), 4 avis, 4 pages code promo, 6 duels,
l'entrée « Logiciel de paie » du menu Pro, les entrées des hubs et les redirections /go/. Données : tools/paie_data.py.
Aucun test revendiqué : tout vient des sites officiels des éditeurs, relevés à la date indiquée."""
import glob, itertools, json, re, sys
sys.path.insert(0, "tools")
from paie_data import DATE, ISO, EFFECTIFS, MARQUES, SAGE, HISTORIQUES, cout, eur

SLUG = "logiciel-paie"; BASE = "https://selectum.fr"
COMP = "/comparatifs/%s.html" % SLUG

def c(m, n):
    r = cout(m, n); return eur(r[0]) if r else None
def rangs(n):
    v = sorted((cout(m, n)[0], m["nom"]) for m in MARQUES if cout(m, n)); return [x[1] for x in v]
def faq_html(faq):
    return '<div class="faq"><h2>❓ Questions fréquentes</h2>' + "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % q for q in faq) + "</div>"
def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"
def faq_ld(faq): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]}
def bc_ld(items): return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}
def swap_ld(head, kind, obj):
    return re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "%s".*?</script>' % kind, lambda m: ld(obj), head, count=1, flags=re.S)
def head_meta(head, old_url, url, title, desc):
    head = re.sub(r"<title>.*?</title>", "<title>%s | Selectum</title>" % title, head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, head)
    head = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + title + " | Selectum", head)
    head = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + desc, head)
    return head.replace(old_url, url)
def logo(nom, cls):
    return '<div class="%s"><span style="font-weight:800;font-size:.95rem;color:var(--gray-900);text-align:center;line-height:1.2;">%s</span></div>' % (cls, nom)
def chips(links): return "".join('<a href="%s" class="rel-chip">%s →</a>' % l for l in links)
def table(head, rows):
    return ('<div class="comparison-table-wrap"><table class="comparison-table"><thead><tr>' + "".join("<th>%s</th>" % h for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join("<td>%s</td>" % x for x in r) + "</tr>" for r in rows) + "</tbody></table></div>")

# ---------------------------------------------------------------- comparatif
TITLE = "Meilleur logiciel de paie 2027 : PayFit, Fiche-Paie.net, macompta.fr, malibou"
DESC = ("Comparatif des logiciels de fiche de paie 2027 pour TPE et PME : Fiche-Paie.net, PayFit, macompta.fr, malibou, et les acteurs historiques. "
        "Tarifs officiels, DSN, engagement et simulateur de coût.")
FAQ = [
 ("Quel est le logiciel de paie le moins cher ?", "Tout dépend du nombre de salariés. Pour 1 salarié, Fiche-Paie.net est le moins cher : 16,90 € HT par mois en abonnement. À partir de 3 salariés, macompta.fr prend l'avantage avec un forfait à 24,92 € HT par mois jusqu'à 5 bulletins, puis 41,58 € jusqu'à 10 bulletins. PayFit est nettement au-dessus : 109 € HT par mois pour 3 collaborateurs avec l'offre Paie."),
 ("Combien coûte PayFit ?", "L'offre Paie coûte 20 € HT par collaborateur et par mois, plus un abonnement qui dépend de l'effectif : 49 € de 1 à 3 collaborateurs, 79 € de 4 à 9, 99 € de 10 à 15, 129 € de 16 à 24. Soit 109 € par mois pour 3 collaborateurs. L'offre Starter, réservée aux entreprises qui réalisent leur première paie, est à 27 € par collaborateur sans abonnement, soit 81 € pour 3."),
 ("Un logiciel de paie fait-il aussi la DSN ?", "Oui pour les solutions du classement. PayFit inclut la DSN mensuelle et les DSN événementielles. macompta.fr inclut la DSN mensuelle. Chez Fiche-Paie.net, la DSN est automatisée avec un abonnement ; avec une fiche achetée à l'unité, elle reste à déposer soi-même. Chez malibou, un gestionnaire de paie produit les bulletins et les déclarations."),
 ("Peut-on éditer une seule fiche de paie sans abonnement ?", "Oui, chez Fiche-Paie.net : 9,90 € HT la fiche à l'unité, 27,90 € le pack de 3 et 140,40 € le pack de 36 (3,90 € la fiche), sans engagement. Le journal de paie est inclus, la DSN est à déposer soi-même."),
 ("Y a-t-il un engagement ?", "PayFit et malibou affichent leurs offres sans engagement. L'abonnement mensuel de Fiche-Paie.net se résilie en ligne ; sa formule annuelle engage sur un an. macompta.fr facture sa formule annuelle en une fois à la souscription."),
 ("Et les éditeurs historiques comme Sage, EBP, Silae, Cegid ou ADP ?", "Ils vendent presque tous sur devis. Sage Business Cloud Paie affichait 9 € par mois plus 15 € par salarié de 1 à 10 salariés dans son guide des tarifs de juillet 2025. EBP Paie, Silae, Cegid Payroll Ultimate et ADP ne publient pas de grille : Silae et Cegid visent surtout les cabinets, PME et ETI, ADP l'externalisation à partir de 11 salariés."),
 ("Logiciel de paie ou expert-comptable ?", "Un logiciel convient si quelqu'un dans l'entreprise peut saisir les variables de paie chaque mois et vérifier les bulletins. Confier la paie à un cabinet ou à un gestionnaire coûte plus cher par bulletin mais transfère la production et le contrôle. Avec une convention collective complexe ou de nombreux cas particuliers, l'accompagnement d'un professionnel reste plus sûr."),
]
SIM_JS = r'''<style>.preset-btn{cursor:pointer;border:1px solid var(--gray-300);background:var(--white);color:var(--gray-700);border-radius:999px;padding:6px 14px;font-size:.9rem;font-weight:600}.preset-btn:hover,.preset-btn.on{border-color:var(--blue);color:var(--blue)}#sim-paie input{width:110px;padding:10px 12px;border:1px solid var(--gray-300);border-radius:10px;font-size:1.05rem;font-weight:700}.sim-res{display:flex;align-items:center;gap:14px;flex-wrap:wrap;border:1px solid var(--gray-200);border-radius:12px;padding:12px 16px;margin:8px 0;background:#fff}.sim-res.best{border:2px solid var(--blue);background:#f0f6ff}.sim-res .nm{flex:1 1 200px;font-weight:700}.sim-res .nm small{display:block;font-weight:400;color:var(--gray-500)}.sim-res .px{font-weight:800;font-size:1.15rem;white-space:nowrap}.sim-res .an{color:var(--gray-500);font-size:.85rem;white-space:nowrap}</style>
<script>(function(){var D=__DATA__;var inp=document.getElementById("sim-n"),out=document.getElementById("sim-out"),ver=document.getElementById("sim-verdict");
function f(x){return x.toLocaleString("fr-FR",{minimumFractionDigits:2,maximumFractionDigits:2})+" €";}
function cost(m,n){if(n<m.mini)return null;for(var i=0;i<m.p.length;i++){if(n<=m.p[i][0])return {t:Math.round((m.p[i][1]+m.p[i][2]*n)*100)/100,l:m.p[i][3]};}return null;}
function run(){var n=Math.max(1,Math.min(24,parseInt(inp.value,10)||1));inp.value=n;var ok=[],ko=[];D.forEach(function(m){var r=cost(m,n);if(r)ok.push({m:m,r:r});else ko.push(m);});
ok.sort(function(a,b){return a.r.t-b.r.t;});
var h=ok.map(function(x,i){return '<div class="sim-res'+(i===0?' best':'')+'"><div class="nm">'+(i===0?'🏆 ':'')+x.m.n+'<small>'+x.r.l+(x.m.g?' · '+x.m.g:'')+'</small></div><div class="px">'+f(x.r.t)+' / mois</div><div class="an">'+f(x.r.t*12)+' / an · '+f(x.r.t/n)+' par bulletin</div><a href="'+x.m.go+'" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="padding:8px 14px;font-size:.85rem;">Voir l’offre →</a></div>';}).join("");
h+=ko.map(function(m){return '<div class="sim-res" style="opacity:.7"><div class="nm">'+m.n+'<small>'+(n<m.mini?'accessible à partir de '+m.mini+' salariés':'grille publique limitée à un effectif inférieur')+'</small></div><div class="an">non chiffrable pour '+n+' salarié'+(n>1?'s':'')+'</div></div>';}).join("");
out.innerHTML=h;var b=ok[0],s=ok.filter(function(x){return x!==ok[0]&&!x.m.g;})[0];ver.innerHTML='💡 Pour <strong>'+n+' salarié'+(n>1?'s':'')+'</strong>, <strong>'+b.m.n+'</strong> est le moins cher : <strong>'+f(b.r.t)+' HT par mois</strong>'+(s?', soit '+f((s.r.t-b.r.t)*12)+' de moins par an que '+s.m.n:'')+'. Hors options et hors promotions.';
[].forEach.call(document.querySelectorAll("#sim-paie .preset-btn"),function(x){x.classList.toggle("on",parseInt(x.getAttribute("data-n"),10)===n);});}
inp.addEventListener("input",run);[].forEach.call(document.querySelectorAll("#sim-paie .preset-btn"),function(x){x.addEventListener("click",function(){inp.value=x.getAttribute("data-n");run();});});run();})();</script>'''

def comparatif(notice):
    o = MARQUES; top = o[0]
    bref = "".join('<tr><td><strong>%d</strong></td><td><strong>%s</strong></td><td>%s/10</td><td>%s</td></tr>' % (i + 1, x["nom"], x["note"], x["accroche"]) for i, x in enumerate(o))
    cards = ('<div class="offer-card top-pick">\n          <div class="tp-rank">1</div>\n          %s\n          <div class="tp-main">\n            <div class="tp-name">%s</div>\n'
             '            <div class="tp-tagline">%s</div><div class="tp-pills"><span class="price-pill">💶 %s</span></div>\n            <ul class="tp-checklist">%s</ul>\n'
             '            <a class="tp-more" href="/avis/%s.html">En savoir plus →</a>\n          </div>\n          <div class="tp-side">\n'
             '            <div class="tp-score"><b>%s</b><span>/10</span><small>Note Selectum</small></div>\n'
             '            <a class="btn-green tp-cta" href="%s" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a>\n'
             '            <a class="tp-gosite" href="%s" target="_blank" rel="sponsored nofollow noopener">Aller sur le site →</a>\n          </div>\n        </div>'
             ) % (logo(top["nom"], "tp-logo"), top["nom"], top["accroche"], top["pilule"], "".join("<li>%s</li>" % a for a in top["atouts"]), top["slug"], top["note"], top["go"], top["go"])
    for i, x in enumerate(o[1:], 2):
        bonus = '<a class="card-bonus" href="/code-promo/%s.html" title="Offre %s">🎁 Offre en cours</a>' % (x["slug"], x["nom"]) if x["promo"] else ""
        cards += ('<div class="offer-card">\n          <div class="offer-rank">%d</div>\n          %s\n          <div class="offer-info">\n            <div class="offer-name">%s</div>\n'
                  '            <div class="offer-desc">%s <a href="/avis/%s.html">Lire l\'avis</a></div>\n            <div class="offer-tags">%s<span class="offer-tag price-tag">💶 %s</span></div>\n          </div>\n'
                  '          <div class="offer-score-mini"><b>%s</b><span>/10</span></div><div class="offer-buy"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a>%s</div>\n        </div>'
                  ) % (i, logo(x["nom"], "offer-logo brand"), x["nom"], x["accroche"], x["slug"], "".join('<span class="offer-tag">%s</span>' % a for a in x["atouts"][:2]), x["pilule"], x["note"], x["go"], bonus)
    tarifs = table(["Logiciel", "Tarifs (HT / mois)", "DSN", "Engagement", "Inclus"], [["<strong>%s</strong>" % x["nom"], x["tarifs"], x["dsn_court"], x["eng_court"], x["inclus"]] for x in o])
    def cell(m, n):
        v = c(m, n)
        if not v: return "dès %d salariés" % m["mini"] if n < m["mini"] else "—"
        return "<strong>%s</strong>" % v if rangs(n)[0] == m["nom"] else v
    simu = table(["Logiciel"] + ["%d salarié%s" % (n, "s" if n > 1 else "") for n in EFFECTIFS], [["<strong>%s</strong>" % x["nom"]] + [cell(x, n) for n in EFFECTIFS] for x in sorted(o, key=lambda m: cout(m, 5)[0])]
                 + [["%s <small>(%s)</small>" % (SAGE["nom"], SAGE["grille"])] + [c(SAGE, n) for n in EFFECTIFS]])
    hist = table(["Éditeur", "Cible", "Prix", "Repères"], [["<strong>%s</strong>" % h[0], h[1], h[2], h[3]] for h in HISTORIQUES])
    src = "".join('\n      <li>%s — <a href="%s" target="_blank" rel="nofollow noopener">grille officielle</a></li>' % (m["nom"], m["source"]) for m in o)
    src += "".join('\n      <li>%s — <a href="%s" target="_blank" rel="nofollow noopener">site officiel</a></li>' % (h[0], h[4]) for h in HISTORIQUES)
    data = [dict(n=m["nom"], go=m["go"], mini=m["mini"], p=[list(p) for p in m["paliers"]]) for m in o] + [dict(n=SAGE["nom"], go=SAGE["go"], mini=1, g=SAGE["grille"], p=[list(p) for p in SAGE["paliers"]])]
    duels = [("/comparatifs/%s-vs-%s.html" % (a["slug"], b["slug"]), "%s vs %s" % (a["nom"], b["nom"])) for a, b in itertools.combinations(o, 2)]
    avis = [("/avis/%s.html" % m["slug"], "Avis %s" % m["nom"]) for m in o]
    return f'''</header>
<div class="article-header">
  <div class="container-article">
    <div class="article-breadcrumb"><a href="../index.html">Accueil</a><span>/</span><a href="/autres-comparatifs.html">Comparatifs</a><span>/</span><span>Logiciel de paie</span></div>
    <h1>Meilleur logiciel de fiche de paie 2027 : comparatif</h1>
    <p class="trust-line" data-confiance="1" style="margin:14px 0 0;color:rgba(255,255,255,.75);font-size:.875rem;">✔ {len(o)} solutions notées, {len(HISTORIQUES)} éditeurs historiques passés en revue · Tarifs relevés sur les sites officiels le {DATE} · <a href="/methodologie.html" style="color:#fff;text-decoration:underline;">Notre méthode de notation</a></p>
    <p class="updated">🗓️ Mis à jour le {DATE}</p>
  </div>
</div>
<div class="container-article">
  <div class="article-solo">
    <main class="article-body">
      {notice}
      <div class="intro-box"><p>Éditer une fiche de paie conforme, transmettre la DSN, suivre les changements de taux : un logiciel de paie s'en charge pour quelques dizaines d'euros par mois, là où une erreur de bulletin coûte vite plus cher.</p><p>Nous avons comparé Fiche-Paie.net, PayFit, macompta.fr et malibou sur leurs tarifs officiels, la DSN, l'engagement et les services inclus, puis passé en revue les éditeurs historiques (Sage, EBP, Silae, Cegid, ADP). <strong>Fiche-Paie.net est notre n°1</strong> pour une très petite équipe, PayFit pour une entreprise qui veut aussi des outils RH, macompta.fr pour le prix dès 3 salariés, malibou pour déléguer la production des bulletins.</p></div>
      <div id="en-bref" class="intro-box" style="background:#f0f6ff;border:1px solid #d6e4ff;border-radius:14px;padding:18px 20px;margin:18px 0;"><h2 style="margin-top:0;">⚡ En bref</h2><p style="margin:0 0 12px;"><strong>Notre choix global : {top["nom"]} ({top["note"]}/10)</strong> — {top["accroche"]} Pour <strong>la paie et les RH</strong> : PayFit. Pour <strong>le prix dès 3 salariés</strong> : macompta.fr. Pour <strong>déléguer la paie</strong> : malibou.</p><div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>#</th><th>Solution</th><th>Note</th><th>Idéal pour</th></tr></thead><tbody>{bref}</tbody></table></div><div style="margin-top:12px;"><strong>🎯 Le meilleur selon votre profil</strong><ul style="margin:6px 0 0;"><li><strong>1 ou 2 salariés</strong> → Fiche-Paie.net</li><li><strong>Paie + RH</strong> → PayFit</li><li><strong>3 à 20 salariés, petit budget</strong> → macompta.fr</li><li><strong>Paie déléguée, 5 salariés et plus</strong> → malibou</li></ul></div></div><h2 id="classement">🏆 Notre classement 2027</h2>
      <div class="offers-list">{cards}</div>
      <p style="color:var(--gray-600);font-size:.9rem;margin-top:14px;"><strong>Pourquoi cet ordre :</strong> le classement vise une TPE de 1 à 10 salariés. Fiche-Paie.net passe devant pour son prix, sa grille publique et son abonnement mensuel sans engagement. PayFit est la solution la plus riche (congés, veille conventionnelle, modules RH) mais coûte trois à quatre fois plus cher que Fiche-Paie.net à effectif égal. macompta.fr est le moins cher dès 3 salariés, avec une formule payée à l'année. malibou n'est accessible qu'à partir de 5 salariés mais fait produire les bulletins par un gestionnaire. Notes établies à partir des informations publiques des éditeurs, sans test en conditions réelles.</p>
      <h2 id="tableau">Tableau comparatif des tarifs (vérifié le {DATE})</h2>
      <p style="color:var(--gray-600);font-size:.95rem;">Prix <strong>hors taxes par mois</strong>, tels qu'affichés par les éditeurs, hors promotions.</p>
      {tarifs}
      <h2 id="simulateur">🧮 Simulateur : le coût de votre paie selon votre effectif</h2>
      <div id="sim-paie" style="background:#f8fafc;border:1px solid var(--gray-200);border-radius:14px;padding:18px 20px;margin:14px 0;">
        <p style="margin:0 0 10px;"><label for="sim-n"><strong>Nombre de salariés</strong> (1 à 24)</label></p>
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;"><input type="number" id="sim-n" value="3" min="1" max="24" step="1">{"".join('<button type="button" class="preset-btn" data-n="%d">%d</button>' % (n, n) for n in (1, 2, 3, 5, 10, 15, 20))}</div>
        <p style="color:var(--gray-600);font-size:.85rem;margin:10px 0 0;">Nous retenons la formule la moins chère de chaque éditeur pour votre effectif, à partir des grilles officielles vérifiées le {DATE}. Sage est calculé sur sa grille de juillet 2025. Montants hors taxes, à titre indicatif.</p>
      </div>
      <div id="sim-out"></div>
      <div class="highlight-box"><p id="sim-verdict">💡 Indiquez votre nombre de salariés pour voir le classement par coût.</p></div>
      <h2 id="simulation-cout">💶 Coût mensuel pour 1, 3, 5 et 10 salariés</h2>
      <p style="color:var(--gray-600);font-size:.95rem;">Coût mensuel HT = <strong>formule la moins chère couvrant l'effectif</strong>, hors promotions et hors options. Calculs Selectum à partir des grilles officielles vérifiées le {DATE}, à titre indicatif.</p>
      {simu}
      <p style="color:var(--gray-600);font-size:.9rem;"><strong>Lecture :</strong> pour un seul salarié, Fiche-Paie.net est le moins cher. Dès 3 salariés, le forfait de macompta.fr passe devant. PayFit et malibou se justifient par leurs services, pas par leur prix : avec l'offre Starter de PayFit, réservée aux entreprises qui réalisent leur première paie, le coût descend à 27 € pour 1 collaborateur et 81 € pour 3. malibou ajoute 50 € de frais de mise en place par salarié le premier mois.</p>
      <h2 id="historiques">🏛️ Les éditeurs historiques : Sage, EBP, Silae, Cegid, ADP</h2>
      <p>Ces éditeurs équipent depuis longtemps les entreprises et les cabinets d'expertise comptable. Ils vendent presque tous sur devis, ce qui empêche de les classer par prix : nous les présentons sans note.</p>
      {hist}
      <p style="color:var(--gray-600);font-size:.9rem;">Repères tirés des sites des éditeurs, consultés le {DATE}. Pour Sage, la dernière grille publique que nous avons pu consulter est le guide des tarifs du 18 juillet 2025.</p>
      <h2 id="sources">📑 Sources &amp; méthode</h2>
      <p style="color:var(--gray-600);font-size:.9rem;">Tarifs relevés sur les <strong>grilles tarifaires officielles</strong> des éditeurs, vérifiés le <strong>{DATE}</strong>. Les tarifs évoluent : vérifiez toujours la grille de l'éditeur avant de souscrire.</p>
      <ul style="color:var(--gray-600);font-size:.9rem;">{src}
      </ul>
      <div class="highlight-box"><p>📚 À lire aussi : <a href="/comparatifs/logiciels-comptabilite.html">comparatif des logiciels de comptabilité</a> · <a href="/comparatifs/facturation.html">comparatif des logiciels de facturation</a> · <a href="/comparatifs/comptes-pro.html">comparatif des comptes pro</a></p></div>
      <h2 id="choisir">Comment choisir ?</h2>
      <p><strong>1 ou 2 salariés, budget serré :</strong> Fiche-Paie.net.</p><p><strong>Équipe qui grandit, besoin de congés, absences et outils RH :</strong> PayFit.</p><p><strong>3 à 20 salariés et comptabilité déjà sur macompta.fr :</strong> macompta.fr Paie.</p><p><strong>Personne en interne pour produire la paie :</strong> malibou, ou un éditeur historique via votre expert-comptable.</p>
      {faq_html(FAQ)}
      <div class="container-article" data-pop="guide-achat-enrichi" style="max-width:920px;margin:0 auto;"><div class="article-body"><h2 id="guide-achat">Comment choisir un logiciel de paie en 2027 ?</h2><p>Un bon logiciel de paie produit des bulletins conformes, transmet la DSN et suit les changements de taux et de plafonds sans que vous ayez à les saisir.</p><h3>Les critères qui comptent</h3><ul><li><strong>La DSN</strong> : automatisée ou à déposer soi-même.</li><li><strong>Votre convention collective</strong> : vérifiez qu'elle est gérée avant de souscrire.</li><li><strong>Le mode de facturation</strong> : au bulletin, par salarié ou au forfait.</li><li><strong>L'engagement</strong> : mensuel résiliable ou paiement à l'année.</li><li><strong>L'accompagnement</strong> : support téléphonique, chat, gestionnaire dédié ou simple base d'aide.</li></ul><h3>Pour qui ?</h3><p>Concrètement, un employeur d'un ou deux salariés cherche surtout un prix bas et une DSN sans effort ; une PME en croissance a plutôt besoin de gérer congés, absences et entrées-sorties au même endroit.</p><h3>Les erreurs à éviter</h3><ul><li>Comparer les prix sans compter l'abonnement fixe ni les frais de mise en place</li><li>Oublier que la DSN peut rester à votre charge</li><li>Souscrire sans vérifier sa convention collective</li></ul><div class="rel-links"><h2>📚 Avis détaillés</h2><div class="rel-list">{chips(avis)}</div></div><div class="rel-links"><h2>⚔️ Duels</h2><div class="rel-list">{chips(duels)}</div></div></div></div>
      {SIM_JS.replace("__DATA__", json.dumps(data, ensure_ascii=False))}
    </main>
  </div>
</div>
'''

def build_comparatif():
    t = open("comparatifs/facturation.html", encoding="utf-8").read()
    head, body = t[:t.index("<body")], t[t.index("<body"):]
    notice = re.search(r'<div class="affiliate-notice">.*?</div>', body, re.S).group(0)
    head = head_meta(head, BASE + "/comparatifs/facturation.html", BASE + COMP, TITLE, DESC)
    head = swap_ld(swap_ld(head, "FAQPage", faq_ld(FAQ)), "BreadcrumbList", bc_ld([("Accueil", "/"), ("Comparatifs", "/autres-comparatifs.html"), (TITLE, COMP)]))
    open("comparatifs/%s.html" % SLUG, "w", encoding="utf-8").write(head + body[:body.index("</header>")] + comparatif(notice) + body[body.index("<footer"):])

# ---------------------------------------------------------------- pages annexes
def annexe(path, crumbs, h1, title, desc, corps, faq):
    t = open("avis/digidom.html", encoding="utf-8").read()
    head, body = t[:t.index("<body")], t[t.index("<body"):]
    notice = re.search(r'<div class="affiliate-notice">.*?</div>', body, re.S).group(0)
    head = head_meta(head, BASE + "/avis/digidom.html", BASE + "/" + path, title, desc)
    art = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "author": {"@type": "Organization", "name": "Selectum"},
           "publisher": {"@type": "Organization", "name": "Selectum", "logo": {"@type": "ImageObject", "url": BASE + "/assets/selectum-logo.png"}},
           "datePublished": ISO, "dateModified": ISO, "mainEntityOfPage": BASE + "/" + path}
    head = swap_ld(swap_ld(swap_ld(head, "Article", art), "FAQPage", faq_ld(faq)), "BreadcrumbList", bc_ld([(n, u) for n, u in crumbs] + [(h1, "/" + path)]))
    fil = "<span>/</span>".join('<a href="%s">%s</a>' % (u if u != "/" else "/index.html", n) for n, u in crumbs)
    main = ('</header>\n<div class="article-header"><div class="container-article">\n<div class="article-breadcrumb">%s<span>/</span>%s</div>\n<h1>%s</h1>\n'
            '<p class="updated">🗓️ Mis à jour le %s — tarifs relevés sur le site officiel</p>\n</div></div>\n'
            '<div class="container-article"><div class="article-body" style="max-width:880px;margin:0 auto;">\n%s\n%s\n%s\n</div></div>\n'
            ) % (fil, h1.split(" : ")[0], h1, DATE, notice, corps, faq_html(faq))
    open(path, "w", encoding="utf-8").write(head + body[:body.index("</header>")] + main + body[body.index("<footer"):])

def cta(m, txt=None):
    return '<p style="text-align:center;margin:22px 0;"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;">%s →</a></p>' % (m["go"], txt or "Voir le site " + m["nom"])
def liens(m):
    l = [(COMP, "Comparatif logiciels de paie"), ("/avis/%s.html" % m["slug"], "Avis " + m["nom"]), ("/code-promo/%s.html" % m["slug"], "Code promo " + m["nom"])]
    l += [("/comparatifs/%s-vs-%s.html" % (a["slug"], b["slug"]), "%s vs %s" % (a["nom"], b["nom"])) for a, b in itertools.combinations(MARQUES, 2) if m in (a, b)]
    return '<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list">%s</div></div>' % chips(l)
def source(m):
    return '<p style="color:var(--gray-600);font-size:.9rem;">Source : <a href="%s" target="_blank" rel="nofollow noopener">site officiel %s</a>, relevé le %s. Prix HT. Avis établi à partir des informations publiques de l\'éditeur, sans test en conditions réelles.</p>' % (m["source"], m["nom"], DATE)
def table_cout(m):
    rows = []
    for n in EFFECTIFS:
        r = cout(m, n)
        rows.append(["%d salarié%s" % (n, "s" if n > 1 else ""), eur(r[0]) if r else "Non proposé (à partir de %d salariés)" % m["mini"], eur(r[0] * 12) if r else "—",
                     "%d<sup>e</sup> sur %d" % (rangs(n).index(m["nom"]) + 1, len(rangs(n))) if r else "—"])
    return table(["Effectif", "Coût mensuel HT", "Coût annuel HT", "Rang parmi les solutions comparées"], rows)

def page_avis(m):
    n = m["nom"]
    faq = [("Combien coûte %s ?" % n, m["tarifs"] + ". Prix hors taxes, relevés le %s." % DATE),
           ("%s fait-il la DSN ?" % n, m["dsn"]), ("Y a-t-il un engagement chez %s ?" % n, m["engagement"]),
           ("Pour qui %s est-il adapté ?" % n, "%s est adapté %s." % (n, m["pour"]))]
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>En bref :</strong> %s Note Selectum : <strong>%s/10</strong>.</p>\n' % (m["bref"], m["note"])
             + '<h2 id="tarifs">Tarifs %s (vérifiés le %s)</h2>\n' % (n, DATE) + table(["Formule", "Prix / mois HT", "Détail"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in m["formules"]])
             + '\n<h2 id="cout">Ce que coûte vraiment %s selon votre effectif</h2>\n' % n + table_cout(m)
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">Formule la moins chère couvrant l\'effectif, hors options et hors promotions. Pour un autre effectif, utilisez le <a href="%s#simulateur">simulateur du comparatif</a>.</p>' % COMP
             + '\n<h2 id="dsn">DSN et déclarations</h2><p>%s</p>\n<h2 id="engagement">Engagement et frais</h2><p>%s</p>' % (m["dsn"], m["engagement"])
             + '\n<h2 id="avis">Points forts et limites</h2>\n<p><strong>Points forts</strong></p><ul>%s</ul><p><strong>Limites</strong></p><ul>%s</ul>' % ("".join("<li>%s</li>" % x for x in m["forts"]), "".join("<li>%s</li>" % x for x in m["limites"]))
             + '\n<h2 id="chiffres">Ce qu\'affiche %s</h2><p>%s</p>\n' % (n, m["affiche"]) + cta(m)
             + '\n<h2 id="offre">Offre en cours</h2><p>%s Détail sur la page <a href="/code-promo/%s.html">code promo %s</a>.</p>\n' % (m["offre"], m["slug"], n) + liens(m) + "\n" + source(m))
    annexe("avis/%s.html" % m["slug"], [("Accueil", "/"), ("Avis", "/avis.html")], "Avis %s : tarifs réels, DSN et engagement" % n,
           "Avis %s 2027 : tarifs réels, DSN et engagement" % n, "Avis %s : %s Tarifs relevés le %s." % (n, re.sub(r"<[^>]+>", "", m["bref"]), DATE), corps, faq)

def page_promo(m):
    n = m["nom"]
    autres = [x for x in MARQUES if x is not m]
    faq = [("Existe-t-il un code promo %s ?" % n, re.sub(r"<[^>]+>", "", m["offre"]) + " Relevé le %s." % DATE),
           ("Combien coûte %s sans promotion ?" % n, m["tarifs"] + "."),
           ("Où saisir un code promo %s ?" % n, "Lors de la souscription sur le site officiel de l'éditeur. Nous ne publions que les offres affichées par l'éditeur lui-même.")]
    intro = ("l'offre %s en cours est la suivante : " % n if m["promo"] else "nous n'avons trouvé aucun code promo affiché par %s. " % n)
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>En bref :</strong> %s%s</p>\n' % (intro, m["offre"] if m["promo"] else "Voici ce qui permet réellement de payer moins cher.")
             + '<h2 id="offre">L\'offre %s du moment</h2><p>%s</p>\n' % (n, m["offre"]) + cta(m)
             + '\n<h2 id="comment">Comment en profiter</h2><ol><li>Rendez-vous sur le site officiel de %s.</li><li>Choisissez la formule adaptée à votre effectif.</li><li>%s</li></ol>' % (n, "Saisissez le code lors de la souscription et vérifiez les conditions affichées." if m["promo"] else "Comparez le prix mensuel et le prix annuel avant de valider.")
             + '\n<p>Nous ne publions que les offres affichées par l\'éditeur, relevées le %s. Une offre peut être retirée sans préavis.</p>' % DATE
             + '\n<h2 id="tarifs">Les tarifs hors promotion</h2>\n' + table(["Formule", "Prix / mois HT", "Détail"], [["<strong>%s</strong>" % f[0], f[1], f[2]] for f in m["formules"]])
             + '\n<h2 id="autres">Les offres des autres logiciels de paie</h2>\n' + table(["Logiciel", "Offre relevée le %s" % DATE], [['<a href="/code-promo/%s.html">%s</a>' % (x["slug"], x["nom"]), x["offre"]] for x in autres])
             + "\n" + liens(m) + "\n" + source(m))
    annexe("code-promo/%s.html" % m["slug"], [("Accueil", "/"), ("Codes promo", "/code-promo.html")], "Code promo %s : l'offre vérifiée" % n,
           "Code promo %s : l'offre vérifiée de décembre 2026" % n, "Code promo %s : %s Relevé le %s." % (n, re.sub(r"<[^>]+>", "", m["offre"])[:150], DATE), corps, faq)

def page_duel(a, b):
    A, B = a["nom"], b["nom"]
    rows, gagne = [], {A: 0, B: 0}
    for n in EFFECTIFS:
        ra, rb = cout(a, n), cout(b, n)
        if ra and rb: g = A if ra[0] < rb[0] else B if rb[0] < ra[0] else "Égalité"
        else: g = A if ra else B if rb else "—"
        if g in gagne: gagne[g] += 1
        rows.append(["%d salarié%s" % (n, "s" if n > 1 else ""), eur(ra[0]) if ra else "Non proposé", eur(rb[0]) if rb else "Non proposé", "<strong>%s</strong>" % g])
    moins = A if gagne[A] > gagne[B] else B if gagne[B] > gagne[A] else None
    bref = ("Sur le prix, <strong>%s</strong> est le moins cher dans %d cas sur %d. " % (moins, gagne[moins], len(EFFECTIFS)) if moins else "Les deux se partagent les effectifs sur le prix. ") + "Choisissez %s %s ; choisissez %s %s." % (A, a["pour"], B, b["pour"])
    crit = [("Note Selectum", a["note"] + "/10", b["note"] + "/10"), ("Tarifs (HT / mois)", a["tarifs"], b["tarifs"]), ("DSN", a["dsn_court"], b["dsn_court"]), ("Engagement", a["eng_court"], b["eng_court"]), ("Inclus", a["inclus"], b["inclus"])]
    faq = [("%s ou %s : lequel est le moins cher ?" % (A, B), " ".join("Pour %s : %s." % (r[0], re.sub(r"<[^>]+>", "", r[3])) for r in rows) + " Coûts mensuels HT relevés le %s." % DATE),
           ("Quelle différence entre %s et %s ?" % (A, B), "%s %s" % (re.sub(r"<[^>]+>", "", a["bref"]), re.sub(r"<[^>]+>", "", b["bref"]))),
           ("Les deux gèrent-ils la DSN ?", "%s : %s %s : %s" % (A, a["dsn"], B, b["dsn"]))]
    corps = ('<p class="intro" style="font-size:1.12rem;color:var(--gray-700);"><strong>En bref :</strong> %s</p>\n' % bref
             + '<h2 id="cout">Le coût selon votre effectif</h2>\n' + table(["Effectif", A, B, "Le moins cher"], rows)
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">Coût mensuel HT de la formule la moins chère couvrant l\'effectif, hors options et hors promotions. Pour un autre effectif : <a href="%s#simulateur">simulateur du comparatif</a>.</p>' % COMP
             + '\n<h2 id="tableau">%s vs %s en un tableau</h2>\n' % (A, B) + table(["Critère", A, B], [["<strong>%s</strong>" % x[0], x[1], x[2]] for x in crit])
             + '\n<h2 id="choisir">Lequel choisir ?</h2>\n<p><strong>Choisissez %s</strong> %s.</p><p><strong>Choisissez %s</strong> %s.</p>' % (A, a["pour"], B, b["pour"])
             + '\n<p style="text-align:center;margin:22px 0;"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir %s →</a> <a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener" style="display:inline-block;padding:12px 24px;margin:4px;">Voir %s →</a></p>' % (a["go"], A, b["go"], B)
             + '\n<div class="rel-links"><h2>Pour aller plus loin</h2><div class="rel-list">%s</div></div>' % chips([(COMP, "Comparatif logiciels de paie"), ("/avis/%s.html" % a["slug"], "Avis " + A), ("/avis/%s.html" % b["slug"], "Avis " + B)])
             + '\n<p style="color:var(--gray-600);font-size:.9rem;">Sources : sites officiels de <a href="%s" target="_blank" rel="nofollow noopener">%s</a> et de <a href="%s" target="_blank" rel="nofollow noopener">%s</a>, relevés le %s. Prix HT. Comparaison établie sur les informations publiques des éditeurs, sans test en conditions réelles.</p>' % (a["source"], A, b["source"], B, DATE))
    annexe("comparatifs/%s-vs-%s.html" % (a["slug"], b["slug"]), [("Accueil", "/"), ("Comparatifs", "/comparaisons.html"), ("Logiciel de paie", COMP)], "%s vs %s : quel logiciel de paie choisir ?" % (A, B),
           "%s vs %s 2027 : quel logiciel de paie choisir ?" % (A, B), "%s ou %s : coûts de 1 à 10 salariés, DSN, engagement. Tarifs officiels relevés le %s." % (A, B, DATE), corps, faq)

# ---------------------------------------------------------------- menu, hubs, redirections
NAV_OLD = '            <a href="/comparatifs/domiciliation.html">Domiciliation d\'entreprise</a>\n'
NAV_NEW = NAV_OLD + '            <a href="%s">Logiciel de paie</a>\n' % COMP
def maillage():
    n = 0
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "node_modules/", "youtube/")) or f.startswith("google"): continue
        t = open(f, encoding="utf-8").read()
        if '%s">Logiciel de paie</a>' % COMP in t or NAV_OLD not in t: continue
        open(f, "w", encoding="utf-8").write(t.replace(NAV_OLD, NAV_NEW)); n += 1
    def apres(f, ancre_href, ajouts):
        t = open(f, encoding="utf-8").read()
        m = re.search(r'<a href="%s" class="hub-item">.*?</a>\n?' % re.escape(ancre_href), t, re.S)
        if not m: return
        add = "".join('<a href="%s" class="hub-item">%s</a>\n' % x for x in ajouts if 'href="%s"' % x[0] not in t)
        if add: open(f, "w", encoding="utf-8").write(t[:m.end()] + add + t[m.end():])
    apres("avis.html", "/avis/zettle.html", [("/avis/%s.html" % m["slug"], "Avis " + m["nom"]) for m in MARQUES])
    apres("code-promo.html", "/code-promo/zettle.html", [("/code-promo/%s.html" % m["slug"], "Code promo " + m["nom"]) for m in MARQUES])
    apres("comparaisons.html", "/comparatifs/zettle-vs-mypos.html", [("/comparatifs/%s-vs-%s.html" % (a["slug"], b["slug"]), "%s <span>vs</span> %s" % (a["nom"], b["nom"])) for a, b in itertools.combinations(MARQUES, 2)])
    f = "autres-comparatifs.html"; t = open(f, encoding="utf-8").read()
    carte = '<a class="ac-card" href="/comparatifs/domiciliation.html"><span class="ac-name">Domiciliation d\'entreprise</span><span class="ac-badge ac-live">En ligne</span></a>'
    if 'class="ac-card" href="%s"' % COMP not in t and carte in t:
        open(f, "w", encoding="utf-8").write(t.replace(carte, carte + '\n      <a class="ac-card" href="%s"><span class="ac-name">Logiciel de paie</span><span class="ac-badge ac-live">En ligne</span></a>' % COMP))
    f = "_redirects"; t = open(f, encoding="utf-8").read()
    for cle, dest in (("/go/payfit", "https://payfit.com/fr/"), ("/go/fiche-paie", "https://www.fiche-paie.net/"), ("/go/macompta", "https://www.macompta.fr/logiciel-paie-dsn/"), ("/go/malibou", "https://www.malibou.com/")):
        if not re.search(r"^%s\s" % re.escape(cle), t, re.M): t = t.rstrip("\n") + "\n%-22s %s 302\n" % (cle, dest)
    open(f, "w", encoding="utf-8").write(t)
    return n

if __name__ == "__main__":
    build_comparatif()
    for m in MARQUES: page_avis(m); page_promo(m)
    for a, b in itertools.combinations(MARQUES, 2): page_duel(a, b)
    print("comparatif + %d avis + %d codes promo + %d duels ; menu ajouté sur %d pages" % (len(MARQUES), len(MARQUES), 6, maillage()))
    build_comparatif()
    for m in MARQUES: page_avis(m); page_promo(m)
    for a, b in itertools.combinations(MARQUES, 2): page_duel(a, b)
