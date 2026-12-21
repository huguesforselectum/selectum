#!/usr/bin/env python3
"""Comparatif TPE : intègre Qonto en 2e position (21/12/2026, demande de Hugues après le partenariat Qonto).
Qonto 8,6 comme Zettle ; départage expliqué sur la page (coût le plus bas dès 5 000 € encaissés par mois, compte Qonto requis).
La mention de transparence indique désormais commissions et partenariats commerciaux. Idempotent ; ne touche à rien d'autre."""
import re
F = "comparatifs/terminaux-paiement.html"
t = open(F, encoding="utf-8").read()
if 'href="/go/qonto-tpe"' in t:
    print("déjà fait"); raise SystemExit
CARTE = '''<div class="offer-card">
          <div class="offer-rank">2</div>
          <div class="offer-logo brand"><img width="104" height="60" src="/assets/logos/qonto.png" alt="Qonto" loading="lazy"></div>
          <div class="offer-info">
            <div class="offer-name">Qonto</div>
            <div class="offer-desc">Le terminal le moins cher dès 5 000 € encaissés par mois, réservé aux titulaires d'un compte pro Qonto.</div>
            <div class="offer-stars"><div class="stars"><span class="star">★</span><span class="star">★</span><span class="star">★</span><span class="star">★</span><span class="star empty">★</span><span class="rating-text">4.3/5</span></div></div>
            <div class="offer-tags"><span class="offer-tag">0,7 % cartes UE</span><span class="offer-tag">Compte Qonto requis</span><span class="offer-tag price-tag">💶 0,7 % + compte dès 9 €/mois</span></div>
          </div>
          <div class="offer-score-mini"><b>8,6</b><span>/10</span></div><div class="offer-buy"><a href="/go/qonto-tpe" class="btn-green" target="_blank" rel="sponsored nofollow noopener">Voir l'offre →</a><a class="card-bonus" href="/code-promo/qonto.html" title="Offre de bienvenue Qonto">🎁 Offre de bienvenue</a></div>
        </div>'''
m = re.search(r'<div class="offers-list">(.*?)</div>\n      (?=<h2)', t, re.S); assert m
blk = m.group(1)
i = blk.index('<div class="offer-card">'); assert '<div class="offer-rank">2</div>' in blk[i:i + 120]
suite = blk[i:]
for a, b in ((4, 5), (3, 4), (2, 3)):
    assert suite.count('<div class="offer-rank">%d</div>' % a) == 1
    suite = suite.replace('<div class="offer-rank">%d</div>' % a, '<div class="offer-rank">%d</div>' % b)
note = ('\n      <p class="rank-note" style="font-size:.85rem;color:var(--gray-500);margin-top:12px;">Qonto et Zettle ont la même note (8,6). Qonto passe devant : '
        "c'est le moins cher dès 5 000 € encaissés par mois (44 € contre 87,50 €, voir la simulation), à condition d'avoir un compte pro Qonto.</p>")
t = t[:m.start(1)] + blk[:i] + CARTE + suite + t[m.end(1):]
k = t.index('</div>\n      ', t.index(CARTE) + len(CARTE) + len(suite) - 20)
t = t[:k + 6] + note + t[k + 6:]
# En bref
eb = re.search(r'(<tr><td><strong>1</strong></td><td><strong>SumUp</strong></td>.*?</tr>)(<tr><td><strong>2</strong></td><td><strong>Zettle</strong>.*?)(</tbody>)', t, re.S); assert eb
reste = eb.group(2)
for a, b in ((4, 5), (3, 4), (2, 3)):
    reste = reste.replace('<tr><td><strong>%d</strong></td>' % a, '<tr><td><strong>%d</strong></td>' % b)
ligne = '<tr><td><strong>2</strong></td><td><strong>Qonto</strong></td><td>8,6/10</td><td>Le terminal le moins cher dès 5 000 € encaissés par mois, pour les titulaires d\'un compte pro Qonto.</td></tr>'
t = t[:eb.start(2)] + ligne + reste + t[eb.end(2):]
for a, b in (
    ('Pour <strong>les pros</strong> : myPOS. Pour <strong>la mobilité</strong> : SumUp.</p>', 'Pour <strong>les volumes réguliers avec un compte pro</strong> : Qonto. Pour <strong>le versement instantané</strong> : myPOS. Pour <strong>la mobilité</strong> : SumUp.</p>'),
    ('<li><strong>Les pros</strong> → myPOS</li>', '<li><strong>Volumes réguliers, compte pro</strong> → Qonto</li><li><strong>Versement instantané</strong> → myPOS</li>'),
    ('Nous avons comparé SumUp, Zettle, myPOS et Flatpay sur les frais', 'Nous avons comparé SumUp, Qonto, Zettle, myPOS et Flatpay sur les frais'),
    ('pour les petits volumes, myPOS pour le versement instantané', "pour les petits volumes, Qonto pour les volumes réguliers quand on a déjà un compte pro Qonto, myPOS pour le versement instantané"),
    ('<div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum peut percevoir une commission si vous souscrivez via nos liens. Cela ne biaise pas nos recommandations.</div>',
     '<div class="affiliate-notice">ℹ️ <strong>Transparence :</strong> Selectum est rémunéré par certaines des marques présentées, sous forme de commission ou de partenariat commercial. Les notes sont établies selon notre <a href="/methodologie.html">méthodologie</a>.</div>'),
    ('🗓️ Mis à jour le 9 décembre 2026 — Vérifié par notre équipe éditoriale', '🗓️ Mis à jour le 21 décembre 2026 — Vérifié par notre équipe éditoriale'),
):
    assert a in t, a[:50]; t = t.replace(a, b)
t = t.replace('pour commerçants : SumUp, Zettle, myPOS, Flatpay. Frais', 'pour commerçants : SumUp, Qonto, Zettle, myPOS, Flatpay. Frais')
open(F, "w", encoding="utf-8").write(t)
print("Qonto intégré en 2e position")
