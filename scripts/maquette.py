# Version « maquette » des deux sites, pour les artefacts claude.ai :
# bandeau « Ceci n'est pas le site officiel » en haut, formulaire en démo (rien n'est envoyé),
# images AVIF retirées, liens croisés vers les artefacts.
# Usage : sh scripts/build.sh && python3 scripts/maquette.py dist dist-maquette <URL-hangar> <URL-casse-croute>
# La version officielle reste celle de scripts/build.sh, sans bandeau.
import sys, os, re, shutil, glob
src, out, hangar_url, cc_url = sys.argv[1:5]
shutil.rmtree(out, ignore_errors=True)
for name, d in (("hangar","hangar"),("cc","casse-croute")):
    dst = f"{out}/{name}"; shutil.copytree(f"{src}/{d}", dst)
    for f in ("_headers","_redirects","robots.txt","sitemap.xml","404.html"):
        p=f"{dst}/{f}"; os.path.exists(p) and os.remove(p)
    for p in glob.glob(f"{dst}/**/*.avif", recursive=True): os.remove(p)
    biz = "au Hangar Fumoir" if name=="hangar" else "au Casse-Croûte du Hangar"
    search = ("Maquette de site web proposée " + biz + " : présentation du commerce, menu et prix, heures, avis clients et coordonnées. "
              "Page de démonstration bilingue français-anglais, ce n'est pas le site officiel du commerce.")
    nom = "du Hangar Fumoir" if name=="hangar" else "du Casse-Croûte du Hangar"
    banner_css = ("<style>.maquette{position:fixed;left:0;right:0;top:0;z-index:90;height:28px;display:flex;align-items:center;"
        "justify-content:center;padding:0 12px;background:#1A1613;color:#F3EADB;font:500 12.5px/1.2 system-ui,sans-serif;"
        "text-align:center;border-bottom:1px solid rgba(243,234,219,.18);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
        ".maquette b{color:#FF6B6F;font-weight:700;margin-right:6px}body{padding-top:28px}html{scroll-padding-top:calc(var(--header-h,72px) + 28px)}"
        ".header{top:28px}.tabs{top:calc(var(--header-h) + 28px)}"
        "@media(max-width:900px){.nav{top:calc(var(--header-h) + 28px)}}</style>")
    banner = f'<div class="maquette" role="note"><b>Maquette</b> Ceci n\'est pas le site officiel {nom}</div>'
    for html in glob.glob(f"{dst}/*.html"):
        s = open(html, encoding="utf-8").read()
        s = re.sub(r'<source type="image/avif"[^>]*>', '', s)
        s = re.sub(r'(<title>)(.*?)(</title>)', lambda m: m.group(1)+"Maquette · "+m.group(2)+m.group(3)+
                   f'\n  <meta name="claude:search" content="{search}">\n  <meta name="robots" content="noindex">', s, count=1)
        s = s.replace("</head>", banner_css + "\n</head>", 1)
        s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + "\n  " + banner, s, count=1)
        s = re.sub(r'action="mailto:[^"]*"', 'action="#"', s)
        s = s.replace('<a class="map-facade" ', '<a class="map-facade" target="_blank" rel="noopener" ')
        s = s.replace("https://casse-croute-hangar.netlify.app/", cc_url).replace("https://hangar-le-fumoir.netlify.app/", hangar_url)
        open(html, "w", encoding="utf-8").write(s)
    js = f"{dst}/assets/js/main.js"; s = open(js, encoding="utf-8").read()
    a = s.index('      window.location.href = "mailto:"'); b = s.index("return;", a)
    s = s[:a] + ('      form.reset();\n      setStatus(lang === "en" ? "Demo: on the live site, this request would be sent to the business. Nothing was sent."'
                 ' : "Démo : sur le vrai site, cette demande serait envoyée au commerce. Rien n\'a été envoyé.", "ok");\n      ') + s[b:]
    s = s.replace('$$(".map-facade").forEach', '$$(".map-facade[data-iframe]").forEach')
    open(js, "w", encoding="utf-8").write(s)
print("ok")
