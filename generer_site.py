"""Génère le site statique local : index racine + index paginés par dossier média.

Usage : python generer_site.py   (depuis n'importe où ; travaille dans le dossier du script)
Relancer après tout ajout/suppression de fichiers dans les dossiers.
"""
import html
import os
import re
from pathlib import Path
from urllib.parse import quote

BASE = Path(__file__).resolve().parent
PAR_PAGE = 50
IGNORER = {"assets", ".git", ".claude"}

TYPES = {
    "police": {".otf", ".ttf", ".woff", ".woff2"},
    "audio": {".mp3", ".ogg", ".wav", ".m4a", ".flac", ".aac"},
    "image": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".avif"},
    "video": {".mp4", ".webm", ".ogv", ".mov"},
    "curseur": {".cur", ".ani"},
}
ICONES = {"police": "Aa", "audio": "♫", "image": "▣", "video": "▶", "curseur": "➶", "autre": "◇"}
LIBELLES = {"police": "polices", "audio": "pistes audio", "image": "images", "video": "vidéos",
            "curseur": "curseurs", "autre": "fichiers"}

e = html.escape


def type_de(p):
    ext = p.suffix.lower()
    return next((t for t, exts in TYPES.items() if ext in exts), "autre")


def taille(n):
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} Ko".replace(".", ",")
    return f"{n / 1024 / 1024:.2f} Mo".replace(".", ",")


def tri_naturel(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def head(titre, root):
    return f"""<!DOCTYPE html>
<html lang="fr" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(titre)}</title>
<script>try{{var d=document.documentElement;d.setAttribute('data-theme',localStorage.getItem('theme')||'light');d.setAttribute('data-font',localStorage.getItem('uifont')||'0')}}catch(x){{}}</script>
<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" type="text/css" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js"></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<link rel="stylesheet" href="{root}assets/site.css">
</head>"""


def haut(root):
    return f"""<nav class="social-menu">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank">YouTube</a></li>
  </ul>
</nav>
<header>
  <div class="toolbar" role="toolbar" aria-label="Barre d'outils">
    <button type="button" class="tb-btn tb-music" data-action="music" title="Ouvrir le lecteur dans une fenêtre indépendante">♫ <span class="tb-label">Musique</span></button>
    <button type="button" class="tb-btn tb-font" data-action="font" title="Changer la police de l'interface">Aa <span class="tb-label">Police : Calligraphie</span></button>
    <a class="tb-btn tb-home" href="{root}index.html" title="Retour à l'accueil">⌂ <span class="tb-label">Accueil</span></a>
    <button type="button" class="tb-btn tb-theme" data-action="theme" title="Basculer clair / sombre">◐ <span class="tb-label">Mode sombre</span></button>
  </div>
</header>"""


def bas(root):
    return f'<script src="{root}assets/site.js"></script>\n</body>\n</html>\n'


def nom_page(i):
    return "index.html" if i == 1 else f"page-{i}.html"


def pager(i, n, fichiers_par_page):
    if n == 1:
        return ""
    nums = sorted({1, n, *range(max(1, i - 2), min(n, i + 2) + 1)})
    out, prec = [], 0
    if i > 1:
        out.append(f'<a href="{nom_page(i - 1)}" rel="prev">‹ Précédent</a>')
    for k in nums:
        if k - prec > 1:
            out.append('<span class="gap">…</span>')
        out.append(f'<span class="current" aria-current="page">{k}</span>' if k == i
                   else f'<a href="{nom_page(k)}">{k}</a>')
        prec = k
    if i < n:
        out.append(f'<a href="{nom_page(i + 1)}" rel="next">Suivant ›</a>')
    opts = "".join(
        f'<option value="{nom_page(k)}"{" selected" if k == i else ""}>Page {k} · '
        f'{e(grp[0].stem[:14])} → {e(grp[-1].stem[:14])}</option>'
        for k, grp in enumerate(fichiers_par_page, 1))
    out.append(f'<select aria-label="Aller à la page">{opts}</select>')
    return f'<nav class="pager" aria-label="Pagination">{"".join(out)}</nav>'


def carte(f, t, num):
    src = quote(f.name)
    nom = e(f.name)
    meta = f'{taille(f.stat().st_size)}'
    if t == "police":
        return (f'<article class="font-card" data-lb data-i="{num}" data-name="{nom}" data-src="{src}">'
                f'<span class="font-num">N° {num}</span>'
                f'<div class="font-head"><h3 class="font-name"><a href="{src}" target="_blank">{nom}</a></h3>'
                f'<div class="font-meta">{meta}</div></div>'
                f'<div class="font-preview" title="Cliquer pour agrandir">Chargement…</div></article>')
    if t == "image":
        media = f'<img src="{src}" alt="{nom}" loading="lazy" data-lb data-name="{nom}">'
    elif t == "video":
        media = f'<video src="{src}" controls preload="metadata"></video>'
    else:
        media = f'<div class="disc" aria-hidden="true"><span>♫</span></div><audio src="{src}" controls preload="metadata"></audio>'
    return (f'<article class="media-card" data-name="{nom}">{media}'
            f'<strong>{nom}</strong><span class="font-meta">{meta} · <span class="dims">…</span></span>'
            f'<a class="font-meta" href="{src}" download>Télécharger</a></article>')


INTROS = {
    "police": "Planche d'essai des polices du dossier « {d} ». Chaque police est chargée à la volée "
              "dans votre navigateur : modifiez le texte d'aperçu et sa taille, filtrez la page, "
              "cliquez un aperçu pour l'agrandir avec l'alphabet complet (Échap pour fermer, ← → pour naviguer). "
              "Le nom de fichier ouvre ou télécharge la police.",
    "audio": "Les pistes du dossier « {d} ». Écoutez-les ici, ou ouvrez le lecteur indépendant "
             "(bouton Musique) : il continue de jouer pendant que vous naviguez dans le site.",
    "image": "Galerie du dossier « {d} ». Cliquez une image pour l'agrandir (Échap pour fermer, ← → pour naviguer).",
    "video": "Vidéos du dossier « {d} », lisibles directement dans la page.",
    "autre": "Contenu du dossier « {d} ».",
}


def page_dossier(dossier, fichiers, t):
    nom = dossier.name
    paquets = [fichiers[k:k + PAR_PAGE] for k in range(0, len(fichiers), PAR_PAGE)]
    n = len(paquets)
    layout = {"police": "layout-plates" if nom.upper() != "TTF" else "layout-posters",
              "audio": "layout-tracks"}.get(t, "layout-grid")
    for i, grp in enumerate(paquets, 1):
        debut = (i - 1) * PAR_PAGE
        if t == "police":
            controles = ('<div class="controls">'
                         '<label>Texte d\'aperçu <input type="text" id="apercu-texte"></label>'
                         '<label>Taille <input type="range" id="apercu-taille" min="14" max="80"></label>'
                         '<label>Filtrer <input type="search" id="filtre" placeholder="nom de police"></label></div>')
            corps = f'<section class="font-list">{"".join(carte(f, t, debut + k + 1) for k, f in enumerate(grp))}</section>'
        elif t == "curseur":
            controles = ""
            corps = ('<ol class="cursor-steps">'
                     '<li>Pour télécharger un curseur : <strong>clic droit → Enregistrer sous</strong> sur son nom.</li>'
                     '<li>Ouvrez <strong>Paramètres Windows → Périphériques → Souris → Paramètres de souris supplémentaires</strong> '
                     '(ou Panneau de configuration → Souris), onglet <strong>Pointeurs</strong>.</li>'
                     '<li>Sélectionnez un rôle (Sélection normale, Occupé…), cliquez <strong>Parcourir</strong> et choisissez le fichier .cur / .ani.</li>'
                     '<li>Cliquez <strong>Appliquer</strong>. Pour garder l\'ensemble : <strong>Enregistrer sous</strong> un nouveau modèle.</li>'
                     '<li>Utilisation : le curseur remplace immédiatement le pointeur ; revenez au modèle « Windows par défaut » pour annuler.</li></ol>'
                     f'<ul class="cursor-list">{"".join(f"<li><a href={chr(34)}{quote(f.name)}{chr(34)}>{e(f.name)}</a> — {taille(f.stat().st_size)}</li>" for f in grp)}</ul>')
        elif t in ("audio", "image", "video"):
            controles = '<div class="controls"><label>Filtrer <input type="search" id="filtre" placeholder="nom de fichier"></label>'
            if t == "audio":
                controles += '<button type="button" class="btn" data-action="music">Ouvrir le lecteur indépendant</button>'
            controles += "</div>"
            corps = f'<section class="media-grid">{"".join(carte(f, t, debut + k + 1) for k, f in enumerate(grp))}</section>'
        else:
            controles = ""
            corps = '<ul class="cursor-list">' + "".join(
                f'<li><a href="{quote(f.name)}">{e(f.name)}</a> — {taille(f.stat().st_size)}</li>' for f in grp) + "</ul>"
        pg = pager(i, n, paquets)
        intro = INTROS.get(t, INTROS["autre"]).format(d=e(nom))
        doc = (head(f"{nom} — page {i}/{n} — Atelier de Travail 2026", "../")
               + f'\n<body class="{layout} v{(i - 1) % 4}">\n{haut("../")}\n<main>\n'
               f'<div class="band"><span class="tag">DOSSIER {e(nom.upper())}</span>'
               f'<h1>{e(nom)}</h1><p>{len(fichiers)} {LIBELLES[t]} · page {i} sur {n} · '
               f'n° {debut + 1} à {debut + len(grp)}</p></div>\n'
               f'<p class="intro">{intro}</p>\n{controles}\n{pg}\n{corps}\n{pg}\n</main>\n' + bas("../"))
        (dossier / nom_page(i)).write_text(doc, encoding="utf-8")
    # supprime les anciennes pages en trop (si le dossier a rétréci)
    for vieux in dossier.glob("page-*.html"):
        m = re.fullmatch(r"page-(\d+)\.html", vieux.name)
        if m and int(m.group(1)) > n:
            vieux.unlink()
    return n


def lecteur(dossier, pistes):
    liste = "".join(f'<li><button type="button" data-src="{quote(p.name)}">{e(p.stem)}</button></li>' for p in pistes)
    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lecteur — Atelier de Travail 2026</title>
<script>try{{var d=document.documentElement;d.setAttribute('data-theme',localStorage.getItem('theme')||'light');d.setAttribute('data-font',localStorage.getItem('uifont')||'0')}}catch(x){{}}</script>
<link rel="stylesheet" href="../assets/site.css">
<style>
  body {{ padding: 16px; }}
  .player {{ max-width: 420px; margin: 0 auto; padding: 16px; background: var(--card) !important; color: var(--ink) !important; border: 2px solid var(--ink); border-radius: 10px; }}
  .player h1 {{ margin: 0 0 4px; font-size: 1.5rem; text-align: center; }}
  #titre {{ text-align: center; font-family: Arial, sans-serif; font-weight: bold; }}
  audio {{ width: 100%; margin: 10px 0; }}
  .nav {{ display: flex; justify-content: center; gap: 8px; }}
  ol {{ padding-left: 24px; font-family: Arial, sans-serif; }}
  ol button {{ margin: 2px 0 !important; padding: 4px 8px !important; width: 100%; text-align: left; border: 1px solid var(--line) !important; border-radius: 4px !important; background: var(--bg2) !important; color: var(--ink) !important; font: inherit !important; cursor: pointer; }}
  ol button.on {{ background: var(--olive) !important; color: var(--on-accent) !important; }}
</style>
</head>
<body>
<div class="player">
  <h1>♫ Lecteur</h1>
  <p class="font-meta" style="text-align:center">Cette fenêtre reste ouverte : la musique continue pendant la navigation.</p>
  <div id="titre">Choisissez une piste</div>
  <audio id="audio" controls preload="none"></audio>
  <div class="nav"><button type="button" class="btn" id="prec">‹ Précédente</button><button type="button" class="btn" id="suiv">Suivante ›</button></div>
  <ol id="liste">{liste}</ol>
</div>
<script>
(function () {{
  var a = document.getElementById('audio'), btns = [].slice.call(document.querySelectorAll('#liste button')), i = -1;
  function jouer(k) {{
    if (!btns.length) return;
    i = (k + btns.length) % btns.length;
    btns.forEach(function (b, j) {{ b.classList.toggle('on', j === i); }});
    a.src = btns[i].getAttribute('data-src');
    document.getElementById('titre').textContent = btns[i].textContent;
    a.play().catch(function () {{}});
  }}
  btns.forEach(function (b, j) {{ b.addEventListener('click', function () {{ jouer(j); }}); }});
  document.getElementById('prec').addEventListener('click', function () {{ jouer(i - 1); }});
  document.getElementById('suiv').addEventListener('click', function () {{ jouer(i + 1); }});
  a.addEventListener('ended', function () {{ jouer(i + 1); }});
}})();
</script>
</body>
</html>
"""
    (dossier / "lecteur.html").write_text(doc, encoding="utf-8")


FORMES = ["diamond", "trap", "round", "square", "rect"]


def accueil(sections):
    tuiles = []
    for k, (d, t, nb, pages, premier) in enumerate(sections):
        forme = FORMES[k % len(FORMES)]
        if t == "image" and premier:
            visuel = f'<img src="{quote(d)}/{quote(premier)}" alt="" style="width:100%;height:100%;object-fit:cover">'
        elif t == "police" and premier:
            visuel = f'<span class="tile-font" data-font-src="{quote(d)}/{quote(premier)}">Aa</span>'
        else:
            visuel = ICONES[t]
        tuiles.append(
            f'<a class="tile" href="{quote(d)}/index.html"><span class="shape {forme}">{visuel}</span>'
            f'<span class="title">{e(d)}</span>'
            f'<span class="sub">{nb} {LIBELLES[t]} · {pages} page{"s" if pages > 1 else ""}</span></a>')
    tuiles.append('<a class="tile" href="musique/lecteur.html" data-action="music"><span class="shape rect">♫</span>'
                  '<span class="title">Lecteur indépendant</span><span class="sub">fenêtre musicale persistante</span></a>')
    total = sum(s[2] for s in sections)
    doc = (head("Atelier de Travail 2026 — Accueil", "")
           + f'\n<body class="v0">\n{haut("")}\n<main>\n'
           '<div class="band hero"><span class="tag">ATELIER · 2026</span>'
           '<h1>L\'Atelier de Travail de Pascal</h1>'
           f'<p>{total} fichiers rangés dans {len(sections)} dossiers — polices, musique et plus.</p>'
           '<svg viewBox="0 0 600 90" preserveAspectRatio="none" aria-hidden="true">'
           '<rect x="0" y="80" width="600" height="10" fill="#3d7a1f"/>'
           '<rect x="40" y="20" width="120" height="60" fill="#d6d4cc"/><rect x="180" y="34" width="90" height="46" fill="#9a3b26"/>'
           '<rect x="300" y="8" width="140" height="72" fill="#d6d4cc"/><rect x="460" y="28" width="100" height="52" fill="#bdb08a"/>'
           + "".join(f'<rect x="{x}" y="{y}" width="12" height="10" fill="#2c5a85"/>'
                     for x in (52, 76, 100, 124, 316, 340, 364, 388, 412) for y in (30, 50))
           + "".join(f'<g fill="#1c2113"><circle cx="{x}" cy="70" r="2.4"/><rect x="{x - 2}" y="72" width="4" height="8"/></g>'
                     for x in (172, 178, 286, 292, 298, 450, 575))
           + '</svg></div>\n'
           '<p class="intro">Bienvenue dans l\'atelier : un inventaire navigable, entièrement hors-ligne, de mes tiroirs '
           'de travail. Chaque dossier a sa propre page — planches d\'essai pour les polices OTF et TTF, '
           'galerie d\'écoute pour la musique. Le bouton <strong>Musique</strong> ouvre un lecteur dans une fenêtre à part '
           'qui continue de jouer quand vous changez de page. Thème clair/sombre et police de l\'interface se règlent '
           'dans la barre d\'outils et sont mémorisés.</p>\n'
           f'<section class="tiles">{"".join(tuiles)}</section>\n</main>\n'
           '<script>document.querySelectorAll("[data-font-src]").forEach(function(s,i){'
           'new FontFace("T"+i,"url(\\""+s.getAttribute("data-font-src")+"\\")").load()'
           '.then(function(f){document.fonts.add(f);s.style.fontFamily="T"+i}).catch(function(){})})</script>\n'
           + bas(""))
    (BASE / "index.html").write_text(doc, encoding="utf-8")


def main():
    sections = []
    for d in sorted(p for p in BASE.iterdir() if p.is_dir() and p.name not in IGNORER and not p.name.startswith(".")):
        fichiers = sorted((f for f in d.iterdir() if f.is_file() and type_de(f) != "autre"), key=tri_naturel)
        if not fichiers:
            continue
        compte = {}
        for f in fichiers:
            compte[type_de(f)] = compte.get(type_de(f), 0) + 1
        t = max(compte, key=compte.get)  # type dominant du dossier
        fichiers = [f for f in fichiers if type_de(f) == t]
        pages = page_dossier(d, fichiers, t)
        if t == "audio":
            lecteur(d, fichiers)
        sections.append((d.name, t, len(fichiers), pages, fichiers[0].name))
        print(f"{d.name}: {len(fichiers)} {LIBELLES[t]} -> {pages} page(s)")
    if not any(s[0] == "musique" and s[1] == "audio" for s in sections):
        raise SystemExit("Dossier 'musique' (mp3) introuvable : le bouton Musique n'aurait pas de cible.")
    accueil(sections)
    print("index.html racine généré.")


if __name__ == "__main__":
    os.chdir(BASE)
    main()
