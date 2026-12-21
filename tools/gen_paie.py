#!/usr/bin/env python3
"""Catégorie « logiciel de paie » (21/12/2026), à lancer depuis la racine du repo.

Génère comparatifs/logiciel-paie.html à partir du gabarit comparatifs/facturation.html (en-tête, menu, pied de page),
ajoute l'entrée « Logiciel de paie » au menu Pro de tout le site et à la page Autres comparatifs. Idempotent.
Tous les prix viennent des grilles officielles relevées le 21/12/2026 (voir SOURCES). Aucun test revendiqué.
Classement : Fiche-Paie.net, PayFit, macompta.fr (PayFit volontairement évalué sur le prix TPE : il n'est pas n°1).
"""
import glob, json, re

SLUG = "logiciel-paie"
URL = "https://selectum.fr/comparatifs/%s.html" % SLUG
DATE = "21 décembre 2026"
TITLE = "Meilleur logiciel de paie 2027 : PayFit, Fiche-Paie.net, macompta.fr"
DESC = ("Comparatif des logiciels de fiche de paie 2027 pour TPE et PME : Fiche-Paie.net, PayFit, macompta.fr. "
        "Tarifs officiels, DSN, engagement et coût de 1 à 10 salariés.")
H1 = "Meilleur logiciel de fiche de paie 2027 : comparatif"

OFFRES = [  # rang, nom, note, accroche, prix, atouts, lien
    ("Fiche-Paie.net", "8,8", "Le logiciel 100 % paie le moins cher pour 1 à 2 salariés, sans engagement en mensuel.",
     "Dès 16,90 €/mois", ["DSN automatisée", "Sans engagement en mensuel", "Support téléphonique", "Fiche à l'unité possible"], "/go/fiche-paie"),
    ("PayFit", "8,6", "La solution paie et RH la plus complète pour une équipe qui grandit, plus chère pour une TPE.",
     "20 €/collab. + abonnement", ["DSN et DSN événementielles", "Congés et absences", "Veille légale et conventionnelle", "Sans engagement"], "/go/payfit"),
    ("macompta.fr Paie", "8,4", "Le forfait le plus économique dès 3 salariés, relié à la comptabilité macompta.fr.",
     "24,92 €/mois jusqu'à 5 bulletins", ["DSN mensuelle", "Export comptable", "Virements SEPA", "Formule annuelle"], "/go/macompta"),
]

FAQ = [
    ("Quel est le logiciel de paie le moins cher ?",
     "Tout dépend du nombre de salariés. Pour 1 salarié, Fiche-Paie.net est le moins cher : 16,90 € HT par mois en abonnement. "
     "À partir de 3 salariés, macompta.fr prend l'avantage avec un forfait à 24,92 € HT par mois jusqu'à 5 bulletins, puis 41,58 € jusqu'à 10 bulletins. "
     "PayFit est nettement au-dessus : 109 € HT par mois pour 3 collaborateurs avec l'offre Paie."),
    ("Combien coûte PayFit ?",
     "L'offre Paie coûte 20 € HT par collaborateur et par mois, plus un abonnement qui dépend de l'effectif : 49 € de 1 à 3 collaborateurs, "
     "79 € de 4 à 9, 99 € de 10 à 15, 129 € de 16 à 24. Soit 109 € par mois pour 3 collaborateurs. "
     "L'offre Starter, réservée aux entreprises qui réalisent leur première paie, est à 27 € par collaborateur sans abonnement, soit 81 € pour 3."),
    ("Un logiciel de paie fait-il aussi la DSN ?",
     "Oui pour les trois solutions du classement. PayFit inclut la DSN mensuelle et les DSN événementielles. macompta.fr inclut la DSN mensuelle. "
     "Chez Fiche-Paie.net, la DSN est automatisée avec un abonnement ; avec une fiche achetée à l'unité, elle reste à déposer soi-même."),
    ("Peut-on éditer une seule fiche de paie sans abonnement ?",
     "Oui, chez Fiche-Paie.net : 9,90 € HT la fiche à l'unité, 27,90 € le pack de 3 et 140,40 € le pack de 36 (3,90 € la fiche), sans engagement. "
     "Le journal de paie est inclus, la DSN est à déposer soi-même."),
    ("Y a-t-il un engagement ?",
     "PayFit affiche toutes ses offres sans engagement. L'abonnement mensuel de Fiche-Paie.net se résilie en ligne ; sa formule annuelle engage sur un an. "
     "macompta.fr facture sa formule annuelle en une fois à la souscription."),
    ("Logiciel de paie ou expert-comptable ?",
     "Un logiciel convient si quelqu'un dans l'entreprise peut saisir les variables de paie chaque mois et vérifier les bulletins : il coûte quelques dizaines d'euros par mois. "
     "Confier la paie à un cabinet coûte plus cher par bulletin mais transfère la production et le contrôle. Avec une convention collective complexe ou de nombreux cas particuliers, "
     "l'accompagnement d'un professionnel reste plus sûr."),
]

SOURCES = [
    ("Fiche-Paie.net", "https://www.fiche-paie.net/prices"),
    ("PayFit", "https://payfit.com/fr/offre-starter"),
    ("macompta.fr", "https://www.macompta.fr/tarifs/"),
    ("Sage Business Cloud Paie (guide des tarifs Sage du 18 juillet 2025)", "https://www.sage.com/fr-fr/-/media/files/sagedotcom/france/documents/pdf/conditions-generales/2025/guide-produits-et-tarifs_2025_07_18_sans_spc.pdf"),
    ("EBP Paie Solution Autonome", "https://ebp.com/Logiciels/paye/paie/solution-autonome-en-ligne"),
]

def logo(nom, cls):
    return '<div class="%s"><span style="font-weight:800;font-size:.95rem;color:var(--gray-900);text-align:center;line-height:1.2;">%s</span></div>' % (cls, nom)

def main_html(notice):
    o = OFFRES
    bref = "".join('<tr><td><strong>%d</strong></td><td><strong>%s</strong></td><td>%s/10</td><td>%s</td></tr>' % (i + 1, x[0], x[1], x[2]) for i, x in enumerate(o))
    top = o[0]
    cards = ('<div class="offer-card top-pick">\n          <div class="tp-rank">1</div>\n          %s\n          <div class="tp-main">\n'
             '            <div class="tp-name">%s</div>\n            <div class="tp-tagline">%s</div><div class="tp-pills"><span class="price-pill">💶 %s</span></div>\n'
             '            <ul class="tp-checklist">%s</ul>\n          </div>\n          <div class="tp-side">\n'
             '            <div class="tp-score"><b>%s</b><span>/10</span><small>Note Selectum</small></div>\n'
             '            <a class="btn-green tp-cta" href="%s" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a>\n'
             '            <a class="tp-gosite" href="%s" target="_blank" rel="sponsored nofollow noopener">Aller sur le site →</a>\n          </div>\n        </div>'
             ) % (logo(top[0], "tp-logo"), top[0], top[2], top[3], "".join("<li>%s</li>" % a for a in top[4]), top[1], top[5], top[5])
    for i, x in enumerate(o[1:], 2):
        cards += ('<div class="offer-card">\n          <div class="offer-rank">%d</div>\n          %s\n          <div class="offer-info">\n'
                  '            <div class="offer-name">%s</div>\n            <div class="offer-desc">%s</div>\n'
                  '            <div class="offer-tags">%s<span class="offer-tag price-tag">💶 %s</span></div>\n          </div>\n'
                  '          <div class="offer-score-mini"><b>%s</b><span>/10</span></div><div class="offer-buy"><a href="%s" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l\'offre →</a></div>\n        </div>'
                  ) % (i, logo(x[0], "offer-logo brand"), x[0], x[2], "".join('<span class="offer-tag">%s</span>' % a for a in x[4][:2]), x[3], x[1], x[5])
    faq = "".join('<div class="faq-item"><div class="faq-question">%s <span>+</span></div><div class="faq-answer">%s</div></div>' % q for q in FAQ)
    src = "".join('\n      <li>%s — <a href="%s" target="_blank" rel="nofollow noopener">grille officielle</a></li>' % s for s in SOURCES)
    return f'''</header>
<div class="article-header">
  <div class="container-article">
    <div class="article-breadcrumb"><a href="../index.html">Accueil</a><span>/</span><a href="/autres-comparatifs.html">Comparatifs</a><span>/</span><span>Logiciel de paie</span></div>
    <h1>{H1}</h1>
    <p class="trust-line" data-confiance="1" style="margin:14px 0 0;color:rgba(255,255,255,.75);font-size:.875rem;">✔ 3 solutions comparées · Tarifs relevés sur les grilles officielles le {DATE} · <a href="/methodologie.html" style="color:#fff;text-decoration:underline;">Notre méthode de notation</a></p>
    <p class="updated">🗓️ Mis à jour le {DATE}</p>
  </div>
</div>
<div class="container-article">
  <div class="article-solo">
    <main class="article-body">
      {notice}
      <div class="intro-box"><p>Éditer une fiche de paie conforme, transmettre la DSN, suivre les changements de taux : un logiciel de paie s'en charge pour quelques dizaines d'euros par mois, là où une erreur de bulletin coûte vite plus cher.</p><p>Nous avons comparé Fiche-Paie.net, PayFit et macompta.fr sur leurs tarifs officiels, la DSN, l'engagement et les services inclus. <strong>Fiche-Paie.net est notre n°1</strong> pour une très petite équipe, PayFit pour une entreprise qui veut aussi des outils RH, macompta.fr pour le prix dès 3 salariés.</p></div>
      <div id="en-bref" class="intro-box" style="background:#f0f6ff;border:1px solid #d6e4ff;border-radius:14px;padding:18px 20px;margin:18px 0;"><h2 style="margin-top:0;">⚡ En bref</h2><p style="margin:0 0 12px;"><strong>Notre choix global : {o[0][0]} ({o[0][1]}/10)</strong> — {o[0][2]} Pour <strong>la paie et les RH</strong> : PayFit. Pour <strong>le prix dès 3 salariés</strong> : macompta.fr.</p><div class="comparison-table-wrap"><table class="comparison-table"><thead><tr><th>#</th><th>Solution</th><th>Note</th><th>Idéal pour</th></tr></thead><tbody>{bref}</tbody></table></div><div style="margin-top:12px;"><strong>🎯 Le meilleur selon votre profil</strong><ul style="margin:6px 0 0;"><li><strong>1 ou 2 salariés</strong> → Fiche-Paie.net</li><li><strong>Paie + RH</strong> → PayFit</li><li><strong>3 à 10 salariés, petit budget</strong> → macompta.fr</li></ul></div></div><h2 id="classement">🏆 Notre classement 2027</h2>
      <div class="offers-list">{cards}</div>
      <p style="color:var(--gray-600);font-size:.9rem;margin-top:14px;"><strong>Pourquoi cet ordre :</strong> le classement vise une TPE de 1 à 10 salariés. Fiche-Paie.net passe devant pour son prix, sa grille publique et son abonnement mensuel sans engagement. PayFit est la solution la plus riche (congés, veille conventionnelle, modules RH) mais coûte trois à quatre fois plus cher que Fiche-Paie.net à effectif égal. macompta.fr est le moins cher dès 3 salariés, avec une formule payée à l'année. Notes établies à partir des informations publiques des éditeurs, sans test en conditions réelles.</p>
      <h2 id="tableau">Tableau comparatif des tarifs (vérifié le {DATE})</h2>
      <p style="color:var(--gray-600);font-size:.95rem;">Prix <strong>hors taxes par mois</strong>, tels qu'affichés par les éditeurs, hors promotions.</p>
      <div class="comparison-table-wrap"><table class="comparison-table">
      <thead><tr><th>Logiciel</th><th>Tarifs (HT / mois)</th><th>DSN</th><th>Engagement</th><th>Inclus</th></tr></thead>
      <tbody>
      <tr><td><strong>Fiche-Paie.net</strong></td><td>Abonnement : 16,90 € (1 salarié) · 29,85 € (1 à 3) · 49,90 € (1 à 6) · 89,90 € (1 à 12) · 99,90 € (illimité). À l'unité : 9,90 € la fiche</td><td>Automatisée en abonnement · à déposer soi-même à l'unité</td><td>Mensuel résiliable en ligne · annuel : engagement d'un an</td><td>Journal de paie, espace salariés, support téléphonique, solde de tout compte (en abonnement)</td></tr>
      <tr><td><strong>PayFit</strong></td><td>Paie : 20 € par collaborateur + abonnement 49 € (1 à 3), 79 € (4 à 9), 99 € (10 à 15), 129 € (16 à 24) · Starter : 27 € par collaborateur (première paie) · Paie avancée 27 € et RH+ 32 € par collaborateur + abonnement</td><td>DSN et DSN événementielles incluses</td><td>Sans engagement</td><td>Congés et absences, registre du personnel, veille légale et conventionnelle, support e-mail et chat · notes de frais en option (3 € par collaborateur)</td></tr>
      <tr><td><strong>macompta.fr Paie</strong></td><td>24,92 € (jusqu'à 5 bulletins) · 41,58 € (jusqu'à 10) · 74,92 € (jusqu'à 20)</td><td>DSN mensuelle incluse</td><td>Formule annuelle, payée en une fois à la souscription</td><td>Export comptable, virements SEPA des salaires, mises à jour réglementaires</td></tr>
      </tbody></table></div>
      <p style="color:var(--gray-600);font-size:.9rem;"><strong>Autres solutions :</strong> Sage Business Cloud Paie est facturé 9 € par mois + 15 € par salarié de 1 à 10 salariés (39 € + 12 € par salarié de 11 à 19) d'après le guide des tarifs Sage du 18 juillet 2025, dernière grille publique que nous avons pu consulter. EBP Paie Solution Autonome est vendu sur devis uniquement. Sans grille publique à jour, ces deux solutions ne sont pas notées.</p>
      <h2 id="simulation-cout">💶 Simulation de coût mensuel selon votre effectif</h2>
      <p style="color:var(--gray-600);font-size:.95rem;">Coût mensuel HT = <strong>formule la moins chère couvrant l'effectif</strong>, hors promotions et hors options. Calculs Selectum à partir des grilles officielles vérifiées le {DATE}, à titre indicatif.</p>
      <div class="comparison-table-wrap"><table class="comparison-table">
      <thead><tr><th>Logiciel</th><th>1 salarié</th><th>3 salariés</th><th>5 salariés</th><th>10 salariés</th></tr></thead>
      <tbody>
      <tr><td><strong>Fiche-Paie.net</strong> <small>(abonnement mensuel)</small></td><td><strong>16,90 €</strong></td><td>29,85 €</td><td>49,90 €</td><td>89,90 €</td></tr>
      <tr><td><strong>macompta.fr Paie</strong> <small>(formule annuelle)</small></td><td>24,92 €</td><td><strong>24,92 €</strong></td><td><strong>24,92 €</strong></td><td><strong>41,58 €</strong></td></tr>
      <tr><td><strong>PayFit</strong> <small>(offre Paie)</small></td><td>69,00 €</td><td>109,00 €</td><td>179,00 €</td><td>299,00 €</td></tr>
      </tbody></table></div>
      <p style="color:var(--gray-600);font-size:.9rem;"><strong>Lecture :</strong> pour un seul salarié, Fiche-Paie.net est le moins cher. Dès 3 salariés, le forfait de macompta.fr passe devant. PayFit se justifie par ses fonctions, pas par son prix : avec l'offre Starter, réservée aux entreprises qui réalisent leur première paie, le coût descend à 27 € pour 1 collaborateur et 81 € pour 3.</p>
      <h2 id="sources">📑 Sources &amp; méthode</h2>
      <p style="color:var(--gray-600);font-size:.9rem;">Tarifs relevés sur les <strong>grilles tarifaires officielles</strong> des éditeurs, vérifiés le <strong>{DATE}</strong>. Les tarifs évoluent : vérifiez toujours la grille de l'éditeur avant de souscrire.</p>
      <ul style="color:var(--gray-600);font-size:.9rem;">{src}
      </ul>
      <div class="highlight-box"><p>📚 À lire aussi : <a href="/comparatifs/logiciels-comptabilite.html">comparatif des logiciels de comptabilité</a> · <a href="/comparatifs/facturation.html">comparatif des logiciels de facturation</a> · <a href="/comparatifs/comptes-pro.html">comparatif des comptes pro</a></p></div>
      <h2 id="choisir">Comment choisir ?</h2>
      <p><strong>1 ou 2 salariés, budget serré :</strong> Fiche-Paie.net.</p><p><strong>Équipe qui grandit, besoin de congés, absences et outils RH :</strong> PayFit.</p><p><strong>3 à 10 salariés et comptabilité déjà sur macompta.fr :</strong> macompta.fr Paie.</p>
      <div class="faq"><h2>❓ Questions fréquentes</h2>{faq}</div>
      <div class="container-article" data-pop="guide-achat-enrichi" style="max-width:920px;margin:0 auto;"><div class="article-body"><h2 id="guide-achat">Comment choisir un logiciel de paie en 2027 ?</h2><p>Un bon logiciel de paie produit des bulletins conformes, transmet la DSN et suit les changements de taux et de plafonds sans que vous ayez à les saisir.</p><h3>Les critères qui comptent</h3><ul><li><strong>La DSN</strong> : automatisée ou à déposer soi-même.</li><li><strong>Votre convention collective</strong> : vérifiez qu'elle est gérée avant de souscrire.</li><li><strong>Le mode de facturation</strong> : au bulletin, par salarié ou au forfait.</li><li><strong>L'engagement</strong> : mensuel résiliable ou paiement à l'année.</li><li><strong>L'accompagnement</strong> : support téléphonique, chat ou simple base d'aide.</li></ul><h3>Pour qui ?</h3><p>Concrètement, un employeur d'un ou deux salariés cherche surtout un prix bas et une DSN sans effort ; une PME en croissance a plutôt besoin de gérer congés, absences et entrées-sorties au même endroit.</p><h3>Les erreurs à éviter</h3><ul><li>Comparer les prix sans compter l'abonnement fixe</li><li>Oublier que la DSN peut rester à votre charge</li><li>Souscrire sans vérifier sa convention collective</li></ul><div class="rel-links"><h2>📚 Guides utiles</h2><div class="rel-list"><a href="/comparatifs/logiciels-comptabilite.html" class="rel-chip">Comparatif logiciels de comptabilité →</a><a href="/comparatifs/facturation.html" class="rel-chip">Comparatif logiciels de facturation →</a><a href="/comparatifs/comptes-pro.html" class="rel-chip">Comparatif comptes pro →</a></div></div></div></div>
    </main>
  </div>
</div>
'''

def build_page():
    t = open("comparatifs/facturation.html", encoding="utf-8").read()
    head = t[:t.index("<body")]
    body = t[t.index("<body"):]
    notice = re.search(r'<div class="affiliate-notice">.*?</div>', body, re.S).group(0)
    head = re.sub(r"<title>.*?</title>", "<title>%s | Selectum</title>" % TITLE, head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + DESC, head)
    head = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + TITLE + " | Selectum", head)
    head = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + DESC, head)
    head = head.replace("https://selectum.fr/comparatifs/facturation.html", URL)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    bc_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://selectum.fr/"},
        {"@type": "ListItem", "position": 2, "name": "Comparatifs", "item": "https://selectum.fr/autres-comparatifs.html"},
        {"@type": "ListItem", "position": 3, "name": TITLE, "item": URL}]}
    def ld(kind, obj, h):
        return re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "%s".*?</script>' % kind,
                      lambda m: '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>", h, count=1, flags=re.S)
    head = ld("FAQPage", faq_ld, ld("BreadcrumbList", bc_ld, head))
    page = head + body[:body.index("</header>")] + main_html(notice) + body[body.index("<footer"):]
    open("comparatifs/%s.html" % SLUG, "w", encoding="utf-8").write(page)

NAV_OLD = '            <a href="/comparatifs/domiciliation.html">Domiciliation d\'entreprise</a>\n'
NAV_NEW = NAV_OLD + '            <a href="/comparatifs/%s.html">Logiciel de paie</a>\n' % SLUG

def nav_et_hub():
    n = 0
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "node_modules/", "youtube/")) or f.startswith("google"):
            continue
        t = open(f, encoding="utf-8").read()
        if "/comparatifs/%s.html\">Logiciel de paie</a>" % SLUG in t or NAV_OLD not in t:
            continue
        open(f, "w", encoding="utf-8").write(t.replace(NAV_OLD, NAV_NEW)); n += 1
    f = "autres-comparatifs.html"; t = open(f, encoding="utf-8").read()
    carte = '<a class="ac-card" href="/comparatifs/domiciliation.html"><span class="ac-name">Domiciliation d\'entreprise</span><span class="ac-badge ac-live">En ligne</span></a>'
    if 'class="ac-card" href="/comparatifs/%s.html"' % SLUG not in t and carte in t:
        t = t.replace(carte, carte + '\n      <a class="ac-card" href="/comparatifs/%s.html"><span class="ac-name">Logiciel de paie</span><span class="ac-badge ac-live">En ligne</span></a>' % SLUG)
        open(f, "w", encoding="utf-8").write(t)
    f = "_redirects"; t = open(f, encoding="utf-8").read()
    for cle, dest in (("/go/payfit", "https://payfit.com/fr/"), ("/go/fiche-paie", "https://www.fiche-paie.net/"), ("/go/macompta", "https://www.macompta.fr/logiciel-paie-dsn/")):
        if not re.search(r"^%s\s" % re.escape(cle), t, re.M):
            t = t.rstrip("\n") + "\n%-22s %s 302\n" % (cle, dest)
    open(f, "w", encoding="utf-8").write(t)
    return n

if __name__ == "__main__":
    build_page()
    build_page()  # la page générée reçoit ensuite l'entrée de menu comme les autres
    print("page générée ; menu mis à jour sur", nav_et_hub(), "pages")
