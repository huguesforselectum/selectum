#!/usr/bin/env python3
"""Régénère llms.txt et llms-full.txt à partir des pages réelles (titre et description lus dans chaque page). Idempotent.

    python3 tools/gen_llms.py      (depuis la racine du repo)

- llms.txt : toutes les verticales du site ; pour chacune, le comparatif principal, tous les comparatifs et duels,
  les outils, les études et les guides d'achat, avec description. Il reste sous 100 Ko pour être lu en entier.
- llms-full.txt : toutes les pages du sitemap, verticale par verticale, avec leur description
  (guides, avis, codes promo, parrainages et actualités compris).
Une page est rangée dans une verticale d'après son titre, puis d'après le comparatif principal qu'elle cite le plus,
puis d'après la marque (page avis), sa description et son adresse. Les pages lues sont celles du sitemap.
"""
import collections, html, os, re

VERTICALES = [  # (adresse du comparatif principal, nom) dans l'ordre de présentation
 ("terminaux-paiement", "Terminaux de paiement (TPE)"), ("comptes-pro", "Comptes pro"), ("logiciel-paie", "Logiciels de paie"), ("facturation", "Logiciels de facturation"),
 ("logiciels-comptabilite", "Logiciels de comptabilité"), ("expert-comptable-en-ligne", "Experts-comptables en ligne"), ("domiciliation", "Domiciliation d'entreprise"), ("logiciels-crm", "Logiciels CRM"), ("ecommerce", "E-commerce"),
 ("hebergement-web", "Hébergement web"), ("formation", "Formation en ligne"),
 ("banque-en-ligne", "Banque en ligne"), ("cartes-famille", "Cartes pour ados et familles"), ("transfert-argent", "Transfert d'argent"), ("change-multidevises", "Change et comptes multidevises"),
 ("trading-bourse", "Bourse et courtiers"), ("crypto", "Cryptomonnaies"), ("epargne-pilotee", "Épargne pilotée"), ("assurance-vie", "Assurance vie"), ("per-retraite", "PER et retraite"),
 ("crowdlending-p2p", "Crowdlending"), ("credit-conso", "Crédit à la consommation"), ("rachat-credit", "Rachat de crédit"), ("courtage-immobilier", "Courtage immobilier"), ("assurance-emprunteur", "Assurance emprunteur"),
 ("mutuelle-sante", "Mutuelle santé"), ("assurance-auto", "Assurance auto"), ("assurance-habitation", "Assurance habitation"), ("assurance-animaux", "Assurance animaux"),
 ("vpn", "VPN"), ("bloqueur-de-pub", "Bloqueurs de publicité"), ("esim-voyage", "eSIM de voyage"), ("box-internet", "Box internet"), ("forfait-mobile", "Forfaits mobiles"),
 ("fournisseur-energie", "Fournisseurs d'énergie"), ("kit-solaire-autoconsommation", "Kits solaires"), ("box-abonnement", "Box par abonnement")]
SLUGS = [v[0] for v in VERTICALES]
MOTS = [  # repli : mots de l'adresse -> verticale
 (r"tpe|terminal|encaiss", "terminaux-paiement"), (r"compte-pro|banque-pro|neobanque-pro|wallester", "comptes-pro"), (r"paie", "logiciel-paie"), (r"factur", "facturation"),
 (r"expert-comptable|dougs|keobiz", "expert-comptable-en-ligne"), (r"compta|pennylane|cegid|dext|quickbooks|sage", "logiciels-comptabilite"), (r"domicili", "domiciliation"), (r"crm|hubspot|pipedrive|salesforce|sellsy|monday", "logiciels-crm"),
 (r"ecommerce|boutique|shopify|prestashop|squarespace|woocommerce|wix|bigcommerce", "ecommerce"), (r"heberge|ssl|wordpress|hosting", "hebergement-web"), (r"formation|openclassrooms|udemy", "formation"),
 (r"vpn", "vpn"), (r"pub|adblock|ghostery|brave", "bloqueur-de-pub"), (r"bourse|etf|courtier|courtage|degiro", "trading-bourse"), (r"crypto|bitcoin|coinbase", "crypto"),
 (r"assurance-vie|linxea|placement-direct|goodvest", "assurance-vie"), (r"nalo|ramify|yomoni", "epargne-pilotee"), (r"credit|cofidis|floa|younited", "credit-conso"), (r"pretto|meilleurtaux", "courtage-immobilier"),
 (r"mutuelle|alan|harmonie|malakoff", "mutuelle-sante"), (r"assurance-auto|direct-assurance|maif|axa|allianz", "assurance-auto"), (r"habitation|luko", "assurance-habitation"),
 (r"free|orange|sfr|bouygues", "box-internet"), (r"kard|pixpay", "cartes-famille"), (r"remitly|transfert", "transfert-argent"), (r"hellofresh", "box-abonnement"),
 (r"banque|fortuneo|hellobank|boursobank|revolut", "banque-en-ligne"), (r"emprunteur|assurly|magnolia", "assurance-emprunteur"), (r"solutis|rachat", "rachat-credit"), (r"indy|henrri|tiime", "facturation")]
RUBRIQUES = [("comparatifs", "Comparatifs et duels"), ("outils", "Outils et simulateurs"), ("etudes", "Études"), ("guide-achat", "Guides d'achat"), ("guides", "Guides"), ("avis", "Avis"),
             ("code-promo", "Codes promo et offres de bienvenue"), ("parrainage", "Parrainages"), ("actualites", "Actualités")]
COURT = {"comparatifs": True, "outils": True, "etudes": True, "guide-achat": True}  # rubriques reprises dans llms.txt (avec description) ; guides, avis et le reste sont dans llms-full.txt
INTRO = ("# Selectum\n\n> Selectum (selectum.fr) est un comparateur français indépendant de services pour les professionnels et les particuliers : %d verticales, des terminaux de paiement et comptes pro à la banque, "
         "la bourse, l'assurance, les logiciels et les télécoms. Les tarifs sont relevés sur les grilles officielles des marques, datés, et les coûts sont calculés par profil d'usage.\n\n"
         "Les pages sont en HTML statique : tableaux de prix, simulations et questions-réponses sont lisibles sans JavaScript. Chaque comparatif donne une réponse directe en tête de page, un classement noté, "
         "les prix par formule et le coût calculé selon le volume.\n")


def lire(f):
    t = open(f, encoding="utf-8").read()
    ti = re.search(r"<title>(.*?)</title>", t, re.S); de = re.search(r'<meta name="description" content="([^"]*)"', t)
    titre = re.sub(r"\s*[|\-–—]\s*Selectum(\.fr)?\s*$", "", html.unescape(ti.group(1)).strip()) if ti else f
    corps = re.sub(r"<(nav|header|footer)\b.*?</\1>", "", t, flags=re.S)
    return titre, (html.unescape(de.group(1)).strip() if de else ""), collections.Counter(re.findall(r'href="/comparatifs/([a-z0-9-]+)\.html', corps))


TEXTE = [  # mots du titre (puis de la description) -> verticale
 (r"terminal de paiement|terminaux de paiement|\btpe\b", "terminaux-paiement"), (r"comptes? pro\b|banques? pro\b|néobanque pro", "comptes-pro"), (r"fiches? de paie|logiciels? de paie", "logiciel-paie"),
 (r"domiciliation", "domiciliation"), (r"\bcrm\b", "logiciels-crm"), (r"e-commerce|boutique en ligne|vendre en ligne", "ecommerce"), (r"hébergement|hébergeur|nom de domaine", "hebergement-web"),
 (r"facturation|devis et factures", "facturation"), (r"experts?-comptables?", "expert-comptable-en-ligne"), (r"comptabilité", "logiciels-comptabilite"), (r"formation", "formation"),
 (r"mutuelle|complémentaire santé|\bsanté\b", "mutuelle-sante"), (r"assurance auto|assurance voiture", "assurance-auto"), (r"assurance habitation", "assurance-habitation"),
 (r"assurance (chien|chat|animaux)|animaux", "assurance-animaux"), (r"assurance emprunteur", "assurance-emprunteur"), (r"assurance[- ]vie", "assurance-vie"), (r"\bper\b|retraite", "per-retraite"),
 (r"gestion pilotée|épargne pilotée", "epargne-pilotee"), (r"crowdlending|crowdfunding|financement participatif", "crowdlending-p2p"), (r"rachat de crédit", "rachat-credit"),
 (r"crédit immobilier|courtier immobilier|prêt immobilier", "courtage-immobilier"), (r"crédit conso|prêt personnel|crédit à la consommation", "credit-conso"),
 (r"crypto|bitcoin|ethereum", "crypto"), (r"\bbourse\b|courtier|trading|\betf\b", "trading-bourse"), (r"transfert d'argent|envoyer de l'argent", "transfert-argent"),
 (r"multidevise", "change-multidevises"), (r"banque en ligne|néobanque", "banque-en-ligne"), (r"\bvpn\b|antivirus", "vpn"), (r"bloqueur", "bloqueur-de-pub"), (r"\besim\b", "esim-voyage"),
 (r"box internet|\bfibre\b", "box-internet"), (r"forfait mobile", "forfait-mobile"), (r"électricité|fournisseur d'énergie|\bgaz\b", "fournisseur-energie"), (r"solaire", "kit-solaire-autoconsommation"),
 (r"box repas|kit repas", "box-abonnement")]
FORCE = {"avis/amen.html": "hebergement-web", "avis/gandi.html": "hebergement-web", "avis/lws.html": "hebergement-web", "avis/planethoster.html": "hebergement-web",
         "avis/bankin.html": "banque-en-ligne", "avis/linxo.html": "banque-en-ligne", "avis/systemeio.html": "ecommerce", "avis/gocardless.html": "facturation",
         "avis/henrri.html": "facturation", "avis/kard.html": "cartes-famille", "avis/pixpay.html": "cartes-famille", "avis/magnolia.html": "assurance-emprunteur",
         "avis/meilleurtaux.html": "courtage-immobilier", "avis/linxea.html": "assurance-vie", "code-promo/caravel.html": "per-retraite", "parrainage/caravel.html": "per-retraite",
         "avis/malt.html": "autres", "avis/comeup.html": "autres", "avis/legalplace.html": "autres", "avis/captain-contrat.html": "autres"}


def par_texte(txt):
    txt = txt.lower()
    for motif, s in TEXTE:
        if re.search(motif, txt): return s


def classer(pages):
    """Ordre des indices : comparatif principal, titre, liens répétés vers un comparatif principal, marque, description, lien unique, adresse."""
    v, faible = {}, {}
    for f, (titre, desc, liens) in pages.items():
        base = os.path.basename(f)[:-5]
        if f in FORCE: v[f] = FORCE[f]; continue
        if f.startswith("comparatifs/") and base in SLUGS: v[f] = base; continue
        t = par_texte(titre)
        if t: v[f] = t; continue
        best = [(liens[s], -i, s) for i, s in enumerate(SLUGS) if liens[s]]
        if best and max(best)[0] >= 2: v[f] = max(best)[2]
        elif best: faible[f] = max(best)[2]
    marque = {os.path.basename(f)[:-5]: s for f, s in v.items() if f.startswith("avis/")}
    for f, (titre, desc, liens) in pages.items():
        if f in v: continue
        base = os.path.basename(f)[:-5]
        for m in ([base] + re.split(r"-vs-", base)):
            if m in marque: v[f] = marque[m]; break
        else:
            t = par_texte(desc)
            if t: v[f] = t
            elif f in faible: v[f] = faible[f]
            else:
                for motif, s in MOTS:
                    if re.search(motif, base): v[f] = s; break
    return v


def ligne(f, pages, avec_desc, coupe=None):
    titre, desc, _ = pages[f]
    if coupe and len(desc) > coupe: desc = desc[:coupe].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"
    return "- [%s](https://selectum.fr/%s)%s" % (titre, f, ": " + desc if (avec_desc and desc) else "")


if __name__ == "__main__":
    s = open("sitemap.xml", encoding="utf-8").read()
    urls = [u for u in re.findall(r"<loc>https://selectum\.fr/([^<]*)</loc>", s) if u.endswith(".html") and os.path.exists(u) and not u.startswith("google")]
    pages = {u: lire(u) for u in urls}
    v = classer(pages)
    par = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in urls:
        d = f.split("/")[0] if "/" in f else "racine"
        if d != "racine" and os.path.basename(f) != "index.html": par[v.get(f, "autres")][d].append(f)
    racine = [f for f in urls if "/" not in f and f not in ("mentions-legales.html", "politique-confidentialite.html")]
    for nom, court in (("llms.txt", True), ("llms-full.txt", False)):
        out = [INTRO % len(VERTICALES)]; n = 0
        if court:
            out.append("## Sommaire des verticales\n\n" + "\n".join("- [%s](https://selectum.fr/comparatifs/%s.html)" % (lab, sl) for sl, lab in VERTICALES) + "\n")
        for sl, lab in VERTICALES + [("autres", "Autres pages")]:
            bloc = []
            for d, titre in RUBRIQUES:
                fs = par[sl].get(d, [])
                if not fs or (court and d not in COURT): continue
                if d == "comparatifs":  # comparatif principal en tête, puis les pages hors duels, puis les duels
                    fs = sorted(fs, key=lambda f: (os.path.basename(f)[:-5] != sl, "-vs-" in f, f))
                ls = [ligne(f, pages, (not court) or COURT[d], 150 if court else None) for f in fs]; n += len(ls)
                bloc.append("### %s\n\n%s\n" % (titre, "\n".join(ls)))
            if bloc: out.append("## %s\n\n%s" % (lab, "\n".join(bloc)))
        out.append("## Selectum : pages générales\n\n" + "\n".join(ligne(f, pages, True, 150 if court else None) for f in racine) + "\n")
        out.append("## Index complet\n\n" + ("- [Toutes les pages, avec description (llms-full.txt)](https://selectum.fr/llms-full.txt)\n" if court else "") + "- [Plan du site (XML)](https://selectum.fr/sitemap.xml)\n")
        open(nom, "w", encoding="utf-8").write("\n".join(out))
        print("%s : %d pages, %d verticales, %d Ko" % (nom, n + len(racine), len(VERTICALES), os.path.getsize(nom) // 1024))
    reste = [f for f in urls if "/" in f and f not in v and os.path.basename(f) != "index.html"]
    if reste: print("non classées (rangées dans « Autres pages ») :", len(reste), reste[:40])
