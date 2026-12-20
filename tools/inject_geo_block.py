#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Injecte un bloc GEO "En bref" (verdict direct + tableau recap citable + meilleur par profil)
en tete du classement d'un comparatif. N'utilise QUE les donnees deja presentes sur la page
(noms, notes, taglines) : rien n'est invente. Idempotent (marque id="en-bref").

Usage : python3 tools/inject_geo_block.py comparatifs/xxx.html [...]
        python3 tools/inject_geo_block.py --all     # tous les comparatifs avec un classement
"""
import os, sys, re, glob

PROFILS=[
 (("budget","pas cher","moins cher","rapport qualit","économique","economique","petit prix","gratuit"),"Petit budget"),
 (("débutant","debutant","simple","facile","intuiti"),"Débuter"),
 (("famille","illimité","illimite","plusieurs appareils","multi"),"Plusieurs appareils"),
 (("vie privée","vie privee","confidentialit","privacy","anonym","no-log","no log"),"Vie privée"),
 (("streaming","netflix"),"Streaming"),
 (("rapide","vitesse","performance","record"),"Vitesse"),
 (("pro","entreprise","société","societe","indépendant","independant","auto-entrepreneur","business"),"Les pros"),
 (("mobil","itinér","itiner","terrain","nomade"),"La mobilité"),
 (("complet","tout-en-un","tout en un","all-in-one","polyvalent"),"Un usage complet"),
 (("sécur","secur","protection"),"La sécurité"),
 (("wordpress",),"WordPress"),
 (("etf","long terme","passif","diversif"),"Investir long terme"),
]

def parse(t):
    names=re.findall(r'class="(?:tp-name|offer-name)">([^<]+)<',t)
    tags=re.findall(r'class="(?:tp-tagline|offer-desc)">([^<]+)<',t)
    scores=re.findall(r'class="(?:tp-score|offer-score-mini)"><b>([^<]+)</b>',t)
    return names,tags,scores

def build_block(names,tags,scores):
    n=min(len(names),len(tags),len(scores))
    names,tags,scores=names[:n],tags[:n],scores[:n]
    rows="".join(
        f'<tr><td><strong>{i+1}</strong></td><td><strong>{names[i]}</strong></td>'
        f'<td>{scores[i]}/10</td><td>{tags[i]}</td></tr>'
        for i in range(n))
    # meilleur par profil (a partir des taglines) — un produit par profil, sans doublon
    picks=[]; used_prod=set()
    for kws,label in PROFILS:
        for i in range(n):
            low=tags[i].lower()
            if any(k in low for k in kws) and names[i] not in used_prod:
                picks.append((label,names[i])); used_prod.add(names[i]); break
        if len(picks)>=4: break
    inline=" ".join(f"Pour <strong>{l.lower()}</strong> : {nm}." for l,nm in picks)
    verdict=(f'<p style="margin:0 0 12px;"><strong>Notre choix global : {names[0]} ({scores[0]}/10)</strong>'
             f'{" — "+tags[0].rstrip(".") if tags else ""}. {inline}</p>') if n else ""
    plist=""
    if picks:
        plist=('<div style="margin-top:12px;"><strong>🎯 Le meilleur selon votre profil</strong>'
               +"<ul style=\"margin:6px 0 0;\">"
               +"".join(f'<li><strong>{l}</strong> → {nm}</li>' for l,nm in picks)+"</ul></div>")
    return (f'<div id="en-bref" class="intro-box" style="background:#f0f6ff;border:1px solid #d6e4ff;'
            f'border-radius:14px;padding:18px 20px;margin:18px 0;">'
            f'<h2 style="margin-top:0;">⚡ En bref</h2>{verdict}'
            f'<div class="comparison-table-wrap"><table class="comparison-table">'
            f'<thead><tr><th>#</th><th>Solution</th><th>Note</th><th>Idéal pour</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>{plist}</div>')

def inject(path):
    t=open(path,encoding="utf-8").read()
    if 'id="en-bref"' in t: return "déjà"
    if '<h2 id="classement"' not in t: return "pas de classement"
    names,tags,scores=parse(t)
    if min(len(names),len(tags),len(scores))<3: return f"parsing insuffisant (n={len(names)}/{len(tags)}/{len(scores)})"
    block=build_block(names,tags,scores)
    t2=re.sub(r'(<h2 id="classement"[^>]*>)', block+r'\1', t, count=1)
    if t2==t: return "insertion échouée"
    open(path,"w",encoding="utf-8").write(t2)
    return "OK"

if __name__=="__main__":
    args=sys.argv[1:]
    if args==["--all"]:
        files=[f for f in glob.glob("comparatifs/*.html") if '<h2 id="classement"' in open(f,encoding="utf-8").read()]
    else:
        files=args
    ok=skip=err=0
    for f in files:
        r=inject(f)
        if r=="OK": ok+=1
        elif r=="déjà": skip+=1
        else: err+=1; print(f"  ! {f} : {r}")
    print(f"injectés: {ok} | déjà présents: {skip} | ignorés: {err} | total: {len(files)}")
