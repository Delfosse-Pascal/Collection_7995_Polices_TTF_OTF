# Atelier de Travail 2026 — site statique local

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « Collection_7995_Polices_TTF_OTF »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Collection_7995_Polices_TTF_OTF/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · code : 1 · sous-dossiers (non versionnés) : 4 |
| `assets/` | code : 2 |
| `musique/` | HTML : 2 · audio : 7 |
| `OTF/` | HTML : 120 · polices : 5978 |
| `TTF/` | HTML : 41 · polices : 2015 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Inventaire navigable des dossiers de travail de Pascal : polices OTF et TTF, musique.
Le site est en HTML, CSS et JavaScript purs, sans framework. Il s'ouvre directement depuis le disque
(`file://`) et fonctionne **sans connexion Internet**.

---

## 1. Ouvrir le site

1. Double-cliquer sur **`index.html`** à la racine du dossier `Atelier_De_Travail_2026`.
2. Le site s'ouvre dans le navigateur par défaut (Chrome, Firefox ou Edge récents).

Aucun serveur ni installation n'est nécessaire.

> Firefox : les aperçus de polices et la musique se chargent normalement, car chaque page est dans
> le même dossier que ses fichiers. En revanche, Firefox bloque en `file://` les polices situées
> dans un dossier voisin. Sur les pages `TTF/` et `musique/`, les 5 polices d'interface (rangées
> dans `OTF/`) sont donc remplacées par des polices système proches (Segoe Script, Arial, Georgia…).
> Chrome et Edge ne sont pas concernés.

---

## 2. Structure

```
Atelier_De_Travail_2026/
├── index.html            ← accueil (point d'entrée)
├── README.md             ← ce fichier
├── generer_site.py       ← script qui (re)génère toutes les pages
├── assets/
│   ├── site.css          ← charte visuelle, thèmes clair/sombre, polices de l'interface
│   └── site.js           ← barre d'outils, lightbox, aperçus de polices, lecteur
├── OTF/
│   ├── index.html        ← page 1 (polices 1 à 50)
│   ├── page-2.html … page-120.html
│   └── *.otf             ← 5 978 polices
├── TTF/
│   ├── index.html        ← page 1
│   ├── page-2.html … page-41.html
│   └── *.ttf             ← 2 015 polices
└── musique/
    ├── index.html        ← galerie d'écoute (7 pistes)
    ├── lecteur.html      ← lecteur indépendant (fenêtre à part)
    └── *.mp3
```

**Pagination :** 50 éléments par page. Chaque page a des liens *Précédent / Suivant*, des numéros
de page et une liste déroulante « Aller à la page ». Celle-ci indique pour chaque page la première
et la dernière police (par exemple `Page 7 · Archer Hairline → Arno Pro Bold`), ce qui permet de
sauter à une lettre.

---

## 3. Fonctionnalités

### Barre d'outils (en haut de toutes les pages, centrée, sur une seule ligne)

| Bouton | Effet |
|---|---|
| **♫ Musique** (multicolore) | Ouvre le lecteur dans une **fenêtre indépendante**. La musique continue pendant la navigation. Un nouveau clic ramène la fenêtre au premier plan sans couper la lecture. |
| **Aa Police** | Fait défiler 5 polices pour l'interface : **Calligraphie** (Black Chancery, par défaut), Futura, Garamond, Pochoir (Conga Brava Stencil) et Machine (Boulder Mono). Ce sont des fichiers locaux du dossier `OTF/`. |
| **⌂ Accueil** | Retour à `index.html`. |
| **◐ Mode clair / sombre** | Change le thème. |

Le choix de thème et de police est **mémorisé** dans le navigateur (localStorage) et s'applique à
toutes les pages.
Sur un écran étroit (moins de 560 px), seules les icônes restent visibles : la barre tient toujours
sur une ligne.

### Accueil
- Bandeau camouflage avec une silhouette d'architecture (bâtiments, fenêtres bleues, pelouse, petits personnages).
- Présentation du site.
- Une case par dossier, chacune avec sa forme : losange, trapèze, rond, rectangle. Les cases de
  polices affichent « Aa » dans la première police du dossier.
- Une case « Lecteur indépendant ».

### Pages de polices (OTF, TTF)
Elles reprennent le système d'origine : le nom du fichier en lien, puis la phrase
*The quick brown fox jumps over the lazy dog* écrite dans la police. S'y ajoutent :
- **Texte d'aperçu modifiable** : il s'applique à toute la page et reste mémorisé.
- **Curseur de taille** (14 à 80 px).
- **Filtre** par nom de police, sur la page en cours.
- **Taille du fichier** (Ko/Mo) et numéro d'ordre de chaque police.
- **Lightbox** : un clic sur un aperçu l'affiche en plein écran, avec l'alphabet complet, les
  chiffres et les accents. Échap ou un clic à côté la ferme. ← et → passent à la police
  précédente ou suivante. Le nom en bas permet de télécharger la police.
- **Chargement à la demande** : une police n'est chargée qu'à l'approche de l'écran, ce qui garde les pages rapides.
- Deux mises en page différentes :
  - **OTF** : « plaques métalliques » rivetées, en liste centrée (fidèle à l'ancienne page) ;
  - **TTF** : « affiches papier » scotchées, en grille.
- La couleur d'accent et le motif du bandeau varient d'une page à l'autre.

### Page musique
- Une carte par piste : lecteur HTML5, nom, taille, **durée** et lien de téléchargement.
- Bouton « Ouvrir le lecteur indépendant ».
- Rien ne démarre tout seul.

### Lecteur indépendant (`musique/lecteur.html`)
Il contient la liste des pistes et les boutons Précédente / Suivante. À la fin d'une piste, la
suivante enchaîne. Il suit le thème et la police choisis.
Si le navigateur bloque les fenêtres pop-up, le lecteur s'ouvre dans l'onglet courant. Il vaut
mieux autoriser les pop-up pour ce site, sinon la musique s'arrête quand on change de page.

---

## 4. Ressources externes

Chaque page charge des fichiers hébergés sur `filedn.eu` : favicon, `style.css`, `basedusite.css`,
`script.js` et `menu.js`.

- **Avec Internet :**
  - `menu.js` ajoute le menu principal du site (Accueil, Menu Rapide, Aléatoire…) au-dessus de la barre d'outils ;
  - `script.js` ajoute les icônes au menu des réseaux sociaux (Pinterest, Flickr, Tumblr, X, YouTube).
- **Sans Internet :** ces fichiers ne se chargent pas, sans rien casser.
  - Le menu des réseaux sociaux garde un style local (fond bleu, centré).
  - Le menu principal n'apparaît pas.
  - Tout le reste fonctionne : barre d'outils, polices, musique, lightbox, thème.
- **Couleurs protégées :** les couleurs de lisibilité sont verrouillées dans `assets/site.css`.
  Les feuilles distantes ne peuvent donc pas créer de texte illisible (par exemple blanc sur blanc).
- **`couleurs.js` n'est plus chargé :** les anciennes pages l'utilisaient, mais il change la couleur
  du fond toutes les 2 secondes, ce qui casse le mode sombre.
- **Écouteurs des boutons :** `menu.js` réécrit le contenu du `<header>`. Les boutons de la barre
  d'outils sont donc gérés par délégation d'événements et continuent de fonctionner après cette réécriture.

---

## 5. Curseurs

Ce dossier ne contient pas encore de curseurs. Si vous ajoutez un dossier de fichiers `.cur` ou
`.ani` puis relancez le script (section 6), une page dédiée sera créée. Elle contiendra la liste
des curseurs et les instructions d'installation sous Windows :
**Paramètres → Périphériques → Souris → Paramètres de souris supplémentaires → onglet Pointeurs**,
puis Parcourir. Pour télécharger un curseur : **clic droit → Enregistrer sous**.

---

## 6. Mettre à jour le site après un ajout de fichiers

Les pages sont produites par `generer_site.py` (Python 3, sans dépendance). Après avoir ajouté ou
supprimé des fichiers, ou créé un nouveau dossier :

```
python generer_site.py
```

Le script :
- parcourt chaque sous-dossier et détecte le type majoritaire (polices, audio, images, vidéos, curseurs) ;
- régénère les pages de chaque dossier, découpées par 50 ;
- supprime les pages de pagination devenues inutiles ;
- crée `lecteur.html` pour le dossier `musique` ;
- refait l'accueil avec une case par dossier.

Les images et les vidéos sont aussi prises en charge : grille, dimensions et lightbox pour les images.

Les fichiers `assets/site.css` et `assets/site.js` sont écrits à la main : le script ne les modifie pas.

---

## 7. Contrôles effectués

Tests réalisés dans Chrome en `file://`, avec et sans Internet :

- Menu des réseaux sociaux, menu principal (`menu.js`) et barre d'outils centrés, à 1280 px comme
  à 375 px. Barre sur une seule ligne, aucun débordement horizontal.
- Boutons Musique, Police (5 polices en boucle), Accueil et Thème fonctionnels. Thème mémorisé d'une page à l'autre.
- Lightbox : ouverture, flèches ← →, fermeture par Échap.
- Musique : la piste continue après un changement de page et un nouveau clic sur « Musique ».
- 164 pages, 0 lien cassé, 0 page orpheline, 0 erreur JavaScript.
- Contraste texte/fond (WCAG) d'au moins 5,2:1 sur toutes les paires principales, en clair et en sombre.
- Non testés : Firefox et Edge (pas d'automatisation disponible), et l'affichage réel de chaque
  police. Quelques polices anciennes ou abîmées peuvent afficher « Aperçu indisponible ».
