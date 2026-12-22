#!/usr/bin/env python3
"""Zettle s'appelle désormais PayPal POS : renommage dans tout le site (décision de Hugues, 22/12/2026). Idempotent.

    python3 tools/renommer_zettle.py      (depuis la racine du repo)

À relancer après tout ancien générateur TPE qui écrirait encore « Zettle ».
Règles, appliquées au texte visible, aux attributs alt/title/content/aria-label et aux données structurées :
- « PayPal Zettle », « Zettle (PayPal) », « Zettle by PayPal » -> « PayPal POS (ex-Zettle) » ;
- « lecteur Zettle » -> « lecteur PayPal Reader », « terminal Zettle » -> « PayPal Terminal », « compte Zettle » -> « compte PayPal POS » ;
- « Zettle » seul : « PayPal POS (ex-Zettle) » dans un nom isolé (carte, cellule, titre), à la première mention d'une page,
  dans le titre, le h1 et la description ; « PayPal POS » ensuite.
Ne sont pas touchés : les adresses (/avis/zettle.html, /go/zettle, zettle.com), « iZettle », les blocs vidéo
(titres réels des vidéos YouTube) et les phrases qui expliquent le changement de nom.
"""
import glob, json, re

PP = "PayPal POS (ex-Zettle)"
COURT = "PayPal POS"
GARDE = ("renomm", "existe-t-il encore", "anciennement", "s'appelle désormais", "s'appelait", "nouveau nom", "sous un autre nom")
NU = re.compile(r"(?<![\w\-/.])Zettle(?!\w|\.[a-z])")
VARIANTES = re.compile(r"Zettle \(by PayPal\)|Zettle by PayPal|Zettle \(PayPal\)|PayPal Zettle")
DECOUPE = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--video-yt-->.*?<!--/video-yt-->|<!--.*?-->|<[^>]+>)", re.S)
ATTR = re.compile(r'\b(alt|title|content|aria-label)="([^"]*)"')


def texte(s, etat):
    """etat["vu"] : la forme complète a déjà été écrite dans ce contexte."""
    if "Zettle" not in s:
        return s
    s2 = VARIANTES.sub(PP, s)
    if PP in s2:
        etat["vu"] = True
    if any(g in s2 for g in GARDE):
        return s2
    s2 = s2.replace("lecteur Zettle", "lecteur PayPal Reader").replace("terminal Zettle", "PayPal Terminal").replace("Terminal Zettle", "PayPal Terminal").replace("compte Zettle", "compte PayPal POS")
    if s2.strip() == "Zettle":
        etat["vu"] = True
        return s2.replace("Zettle", PP)

    def un(m):
        if etat["vu"]:
            return COURT
        etat["vu"] = True
        return PP
    return NU.sub(un, s2)


def json_ld(x):
    def marche(o):
        if isinstance(o, str): return texte(o, {"vu": False})
        if isinstance(o, list): return [marche(i) for i in o]
        if isinstance(o, dict): return {k: (v if k in ("url", "@id", "item", "image", "logo", "sameAs", "embedUrl", "contentUrl", "thumbnailUrl") and isinstance(v, str) else marche(v)) for k, v in o.items()}
        return o
    m = re.match(r"(<script[^>]*>)(.*)(</script>)", x, re.S)
    try: d = json.loads(m.group(2))
    except Exception: return x
    d2 = marche(d)
    return x if d2 == d else m.group(1) + json.dumps(d2, ensure_ascii=False) + m.group(3)


def page(t):
    if "Zettle" not in t:
        return t
    out = []; corps = {"vu": False}; contexte = None
    for tok in DECOUPE.split(t):
        if not tok:
            continue
        if tok.startswith("<script"):
            out.append(json_ld(tok) if "application/ld+json" in tok[:80] else VARIANTES.sub(PP, tok))
        elif tok.startswith(("<style", "<!--")):
            out.append(tok)
        elif tok.startswith("<"):
            nom = re.match(r"</?\s*([a-zA-Z0-9]+)", tok)
            nom = nom.group(1).lower() if nom else ""
            if nom in ("title", "h1"):
                contexte = None if tok.startswith("</") else {"vu": False}
            out.append(ATTR.sub(lambda m: '%s="%s"' % (m.group(1), texte(m.group(2), {"vu": False})), tok) if "Zettle" in tok else tok)
        else:
            out.append(texte(tok, contexte if contexte is not None else corps))
    return "".join(out)


if __name__ == "__main__":
    n = 0
    for f in sorted(glob.glob("**/*.html", recursive=True)):
        if f.startswith(("prospection/", "youtube/", "node_modules/")):
            continue
        t = open(f, encoding="utf-8").read(); t2 = page(t)
        if t2 != t:
            open(f, "w", encoding="utf-8").write(t2); n += 1
    print("Zettle -> PayPal POS : %d pages modifiées" % n)
