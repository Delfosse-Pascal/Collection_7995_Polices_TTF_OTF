/* =========================================================
   Atelier de Travail 2026 — comportements communs
   Écouteurs délégués sur document : menu.js (distant) réécrit
   le <header> via innerHTML, ce qui détruirait des écouteurs directs.
   ========================================================= */
(function () {
  var d = document, html = d.documentElement;
  var ROOT = html.getAttribute('data-root') || '';
  var FONTS = ['Calligraphie', 'Futura', 'Garamond', 'Pochoir', 'Machine'];

  function store(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) { return null; }
  }

  /* ---------- Libellés de la barre d'outils ---------- */
  function refreshToolbar() {
    var dark = html.getAttribute('data-theme') === 'dark';
    d.querySelectorAll('.tb-theme .tb-label').forEach(function (el) { el.textContent = dark ? 'Mode clair' : 'Mode sombre'; });
    var f = +(html.getAttribute('data-font') || 0);
    d.querySelectorAll('.tb-font .tb-label').forEach(function (el) { el.textContent = 'Police : ' + FONTS[f]; });
  }

  /* ---------- Lecteur musique : fenêtre indépendante ---------- */
  function openMusic() {
    var url = ROOT + 'musique/lecteur.html';
    var w = window.open('', 'lecteurPascal', 'width=440,height=620,resizable=yes,scrollbars=yes');
    if (!w) { location.href = url; return; } // popup bloquée : on ouvre dans l'onglet
    var fresh = false;
    // Fenêtre neuve = about:blank lisible ; fenêtre déjà chargée = autre origine (file://) → exception.
    try { fresh = !w.location.href || w.location.href === 'about:blank'; } catch (e) { fresh = false; }
    if (fresh) w.location.href = new URL(url, location.href).href; // sinon on la laisse jouer
    w.focus();
  }

  d.addEventListener('click', function (e) {
    var b = e.target.closest('[data-action]');
    if (!b) return;
    var a = b.getAttribute('data-action');
    if (a === 'music') { e.preventDefault(); openMusic(); }
    else if (a === 'theme') {
      var t = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', t); store('theme', t); refreshToolbar();
    } else if (a === 'font') {
      var f = (+(html.getAttribute('data-font') || 0) + 1) % FONTS.length;
      html.setAttribute('data-font', f); store('uifont', f); refreshToolbar();
    }
  });

  /* ---------- Polices : chargement paresseux des aperçus ---------- */
  var previewText = store('apercu') || 'The quick brown fox jumps over the lazy dog';
  var loaded = new Map();

  function loadFont(card) {
    if (loaded.has(card)) return loaded.get(card);
    var src = card.getAttribute('data-src');
    var fam = 'F_' + card.getAttribute('data-i');
    var p = new FontFace(fam, 'url("' + src + '")').load().then(function (ff) {
      d.fonts.add(ff);
      return fam;
    });
    loaded.set(card, p);
    return p;
  }

  function initFonts() {
    var cards = d.querySelectorAll('.font-card');
    if (!cards.length) return;
    function show(card) {
      var pv = card.querySelector('.font-preview');
      loadFont(card).then(function (fam) {
        pv.style.fontFamily = '"' + fam + '", sans-serif';
        pv.textContent = previewText;
      }).catch(function () {
        pv.classList.add('error');
        pv.textContent = 'Aperçu indisponible pour cette police';
      });
    }
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { io.unobserve(en.target); show(en.target); } });
      }, { rootMargin: '400px' });
      cards.forEach(function (c) { io.observe(c); });
    } else cards.forEach(show);

    var txt = d.getElementById('apercu-texte');
    if (txt) {
      txt.value = previewText;
      txt.addEventListener('input', function () {
        previewText = txt.value || 'The quick brown fox jumps over the lazy dog';
        store('apercu', previewText);
        d.querySelectorAll('.font-preview:not(.error)').forEach(function (pv) {
          if (pv.style.fontFamily) pv.textContent = previewText;
        });
      });
    }
    var size = d.getElementById('apercu-taille');
    if (size) {
      size.value = store('apercuTaille') || 30;
      var apply = function () { html.style.setProperty('--preview-size', size.value + 'px'); store('apercuTaille', size.value); };
      size.addEventListener('input', apply); apply();
    }
  }

  /* ---------- Filtre sur la page ---------- */
  function initFilter() {
    var q = d.getElementById('filtre');
    if (!q) return;
    q.addEventListener('input', function () {
      var v = q.value.trim().toLowerCase();
      d.querySelectorAll('[data-name]').forEach(function (c) {
        c.style.display = c.getAttribute('data-name').toLowerCase().indexOf(v) === -1 ? 'none' : '';
      });
    });
  }

  /* ---------- Métadonnées médias (dimensions, durée) ---------- */
  function fmtTime(s) {
    if (!isFinite(s)) return '';
    s = Math.round(s);
    return Math.floor(s / 60) + ' min ' + String(s % 60).padStart(2, '0') + ' s';
  }
  function initMedia() {
    d.querySelectorAll('.media-card').forEach(function (c) {
      var out = c.querySelector('.dims');
      var img = c.querySelector('img'), vid = c.querySelector('video'), aud = c.querySelector('audio');
      if (!out) return;
      if (img) {
        var setI = function () { out.textContent = img.naturalWidth + ' × ' + img.naturalHeight + ' px'; };
        img.complete && img.naturalWidth ? setI() : img.addEventListener('load', setI);
      } else if (vid) {
        vid.addEventListener('loadedmetadata', function () {
          out.textContent = vid.videoWidth + ' × ' + vid.videoHeight + ' px · ' + fmtTime(vid.duration);
        });
      } else if (aud) {
        aud.addEventListener('loadedmetadata', function () { out.textContent = 'Durée : ' + fmtTime(aud.duration); });
      }
    });
  }

  /* ---------- Lightbox ---------- */
  var lb, lbBody, lbCap, items = [], cur = 0;
  function buildLightbox() {
    lb = d.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<button type="button" class="lb-btn lb-close" aria-label="Fermer">✕</button>' +
      '<button type="button" class="lb-btn lb-prev" aria-label="Précédent">‹</button>' +
      '<button type="button" class="lb-btn lb-next" aria-label="Suivant">›</button>' +
      '<div class="lb-body"><div class="lb-content"></div><div class="lb-caption"></div></div>';
    d.body.appendChild(lb);
    lbBody = lb.querySelector('.lb-content');
    lbCap = lb.querySelector('.lb-caption');
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.closest('.lb-close')) close();
      else if (e.target.closest('.lb-prev')) step(-1);
      else if (e.target.closest('.lb-next')) step(1);
    });
  }
  function render() {
    var el = items[cur];
    var name = el.getAttribute('data-name');
    var href = el.getAttribute('data-src') || el.getAttribute('src');
    lbBody.innerHTML = '';
    if (el.classList.contains('font-card')) {
      var box = d.createElement('div');
      box.className = 'lb-specimen';
      box.innerHTML = '<div class="big"></div><div class="glyphs">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz<br>0123456789 àéèêçùœ &amp;?!«»€</div>';
      box.querySelector('.big').textContent = previewText;
      lbBody.appendChild(box);
      loadFont(el).then(function (fam) { box.style.fontFamily = '"' + fam + '", sans-serif'; })
        .catch(function () { box.textContent = 'Aperçu indisponible pour cette police'; });
    } else {
      var im = d.createElement('img');
      im.src = href; im.alt = name;
      lbBody.appendChild(im);
    }
    lbCap.innerHTML = '';
    var a = d.createElement('a');
    a.href = href; a.textContent = name; a.setAttribute('download', '');
    lbCap.append((cur + 1) + ' / ' + items.length + ' — ', a);
  }
  function open(el) {
    items = Array.prototype.filter.call(d.querySelectorAll('[data-lb]'), function (x) { return x.offsetParent !== null; });
    cur = Math.max(0, items.indexOf(el));
    render();
    lb.classList.add('open');
    lb.querySelector('.lb-close').focus();
  }
  function close() { lb.classList.remove('open'); lbBody.innerHTML = ''; }
  function step(n) { cur = (cur + n + items.length) % items.length; render(); }

  function initLightbox() {
    if (!d.querySelector('[data-lb]')) return;
    buildLightbox();
    d.addEventListener('click', function (e) {
      var t = e.target.closest('.font-preview, .media-card img');
      if (!t) return;
      open(t.closest('[data-lb]') || t);
    });
    d.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowLeft') step(-1);
      else if (e.key === 'ArrowRight') step(1);
    });
  }

  /* ---------- Pagination : saut direct ---------- */
  function initJump() {
    d.addEventListener('change', function (e) {
      if (e.target.matches('.pager select')) location.href = e.target.value;
    });
  }

  function start() {
    refreshToolbar();
    initFonts(); initFilter(); initMedia(); initLightbox(); initJump();
    // menu.js réécrit le header au DOMContentLoaded : on remet les libellés juste après.
    d.addEventListener('DOMContentLoaded', function () { setTimeout(refreshToolbar, 0); });
  }
  // Script placé en fin de <body> : le DOM est prêt. Ne pas attendre DOMContentLoaded,
  // qui reste bloqué tant que menu.js (distant, defer) n'a pas répondu.
  start();
})();
