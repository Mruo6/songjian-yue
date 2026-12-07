/* =========================================================
   松间月 · site interactions
   ========================================================= */
(function () {
  'use strict';

  var doc = document;
  var root = doc.documentElement;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- loader ---------- */
  function hideLoader() {
    doc.body.classList.add('is-loaded');
  }

  window.addEventListener('load', function () {
    window.setTimeout(hideLoader, 360);
  });
  window.setTimeout(hideLoader, 2400);

  /* ---------- theme ---------- */
  var themeBtn = doc.querySelector('.theme-toggle');
  var themeMeta = doc.querySelector('meta[name="theme-color"]');

  function currentTheme() {
    return root.getAttribute('data-theme') === 'night' ? 'night' : 'day';
  }

  function applyTheme(theme, persist) {
    root.setAttribute('data-theme', theme);
    if (themeMeta) {
      themeMeta.setAttribute('content', theme === 'night' ? '#171a17' : '#f4eee1');
    }
    if (themeBtn) {
      themeBtn.setAttribute('aria-label', theme === 'night' ? '切换日间模式' : '切换夜读模式');
      themeBtn.setAttribute('title', theme === 'night' ? '切换日间模式' : '切换夜读模式');
    }
    if (persist) {
      try {
        localStorage.setItem('songjian-theme', theme);
      } catch (e) { /* storage may be unavailable */ }
    }
  }

  applyTheme(currentTheme(), false);

  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      applyTheme(currentTheme() === 'night' ? 'day' : 'night', true);
    });
  }

  var systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
  var onSystemTheme = function (event) {
    var saved = null;
    try { saved = localStorage.getItem('songjian-theme'); } catch (e) { /* ignore */ }
    if (!saved) applyTheme(event.matches ? 'night' : 'day', false);
  };
  if (typeof systemTheme.addEventListener === 'function') {
    systemTheme.addEventListener('change', onSystemTheme);
  }

  /* ---------- header ---------- */
  var header = doc.querySelector('.site-header');

  function onScroll() {
    if (!header) return;
    header.classList.toggle('is-scrolled', window.scrollY > 36);
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- mobile menu ---------- */
  var menuBtn = doc.querySelector('.menu-btn');
  var mobileMenu = doc.querySelector('.mobile-menu');

  function setMenu(open) {
    if (!menuBtn || !mobileMenu) return;
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? '关闭菜单' : '打开菜单');
    mobileMenu.classList.toggle('is-open', open);
    mobileMenu.setAttribute('aria-hidden', String(!open));
    doc.body.classList.toggle('menu-open', open);
    if (open) {
      var first = mobileMenu.querySelector('a');
      if (first) window.setTimeout(function () { first.focus(); }, 180);
    }
  }

  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener('click', function () {
      setMenu(menuBtn.getAttribute('aria-expanded') !== 'true');
    });
    mobileMenu.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () { setMenu(false); });
    });
    doc.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && mobileMenu.classList.contains('is-open')) {
        setMenu(false);
        menuBtn.focus();
      }
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 900) setMenu(false);
    });
  }

  /* ---------- reveal on scroll ---------- */
  var revealItems = doc.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var revealObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            revealObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -36px 0px' }
    );
    revealItems.forEach(function (item) { revealObserver.observe(item); });
  } else {
    revealItems.forEach(function (item) { item.classList.add('is-visible'); });
  }

  /* ---------- hero parallax ---------- */
  var hero = doc.querySelector('.hero');
  var parallaxNodes = doc.querySelectorAll('[data-depth]');
  var pointer = { x: 0, y: 0 };
  var rafId = null;

  function renderParallax() {
    rafId = null;
    parallaxNodes.forEach(function (node) {
      var depth = parseFloat(node.getAttribute('data-depth')) || 0.02;
      node.style.transform =
        'translate3d(' + (pointer.x * depth * 460).toFixed(2) + 'px,' +
        (pointer.y * depth * 460).toFixed(2) + 'px, 0)';
    });
  }

  if (hero && parallaxNodes.length && !reduceMotion && window.matchMedia('(pointer: fine)').matches) {
    hero.addEventListener('pointermove', function (event) {
      var rect = hero.getBoundingClientRect();
      pointer.x = ((event.clientX - rect.left) / rect.width - 0.5) * 2;
      pointer.y = ((event.clientY - rect.top) / rect.height - 0.5) * 2;
      if (!rafId) rafId = window.requestAnimationFrame(renderParallax);
    });
    hero.addEventListener('pointerleave', function () {
      pointer.x = 0;
      pointer.y = 0;
      if (!rafId) rafId = window.requestAnimationFrame(renderParallax);
    });
  }

  /* ---------- drifting petals ---------- */
  var canvas = doc.getElementById('petals');
  if (canvas && !reduceMotion && window.innerWidth > 720) {
    var ctx = canvas.getContext('2d');
    var petals = [];
    var width = 0;
    var height = 0;
    var lastTime = 0;
    var petalColors = ['rgba(156,59,46,', 'rgba(190,128,108,', 'rgba(224,201,170,'];

    function sizeCanvas() {
      var rect = canvas.getBoundingClientRect();
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function makePetal(initial) {
      return {
        x: Math.random() * width,
        y: initial ? Math.random() * height : -20,
        size: 2 + Math.random() * 3.6,
        speed: 7 + Math.random() * 13,
        sway: 10 + Math.random() * 26,
        phase: Math.random() * Math.PI * 2,
        spin: (Math.random() - 0.5) * 0.6,
        angle: Math.random() * Math.PI,
        color: petalColors[Math.floor(Math.random() * petalColors.length)],
        alpha: 0.2 + Math.random() * 0.4
      };
    }

    function initPetals() {
      sizeCanvas();
      var count = Math.max(10, Math.min(26, Math.round(width / 58)));
      petals = [];
      for (var i = 0; i < count; i += 1) petals.push(makePetal(true));
    }

    function drawPetals(time) {
      var delta = Math.min((time - lastTime) / 1000 || 0, 0.05);
      lastTime = time;
      ctx.clearRect(0, 0, width, height);

      petals.forEach(function (petal) {
        petal.y += petal.speed * delta;
        petal.angle += petal.spin * delta;
        var x = petal.x + Math.sin(time / 2600 + petal.phase) * petal.sway;
        if (petal.y > height + 24) {
          petal.y = -18;
          petal.x = Math.random() * width;
        }
        ctx.save();
        ctx.translate(x, petal.y);
        ctx.rotate(petal.angle);
        ctx.beginPath();
        ctx.ellipse(0, 0, petal.size, petal.size * 0.55, 0, 0, Math.PI * 2);
        ctx.fillStyle = petal.color + petal.alpha + ')';
        ctx.fill();
        ctx.restore();
      });
      window.requestAnimationFrame(drawPetals);
    }

    initPetals();
    window.requestAnimationFrame(function (time) {
      lastTime = time;
      drawPetals(time);
    });
    window.addEventListener('resize', initPetals);
  }

  /* ---------- archive filter + search ---------- */
  var archiveList = doc.getElementById('archiveList');
  if (archiveList) {
    var filterButtons = Array.prototype.slice.call(doc.querySelectorAll('[data-filter]'));
    var searchInput = doc.getElementById('archiveSearch');
    var countEl = doc.getElementById('archiveCount');
    var emptyEl = doc.getElementById('archiveEmpty');
    var items = Array.prototype.slice.call(archiveList.querySelectorAll('.archive-item'));
    var activeFilter = '全部';

    function applyFilters() {
      var term = (searchInput ? searchInput.value : '').trim().toLowerCase();
      var visible = 0;

      items.forEach(function (item) {
        var category = item.getAttribute('data-category') || '';
        var haystack = [
          item.getAttribute('data-title') || '',
          item.getAttribute('data-excerpt') || '',
          category
        ].join(' ').toLowerCase();
        var categoryMatch = activeFilter === '全部' || category === activeFilter;
        var termMatch = !term || haystack.indexOf(term) !== -1;
        var show = categoryMatch && termMatch;
        item.classList.toggle('is-hidden', !show);
        if (show) visible += 1;
      });

      if (countEl) {
        countEl.textContent = term || activeFilter !== '全部' ? '寻得 ' + visible + ' 篇' : '共 ' + items.length + ' 篇';
      }
      if (emptyEl) emptyEl.classList.toggle('is-hidden', visible !== 0);
    }

    filterButtons.forEach(function (button) {
      button.addEventListener('click', function () {
        activeFilter = button.getAttribute('data-filter') || '全部';
        filterButtons.forEach(function (btn) {
          var active = btn === button;
          btn.classList.toggle('is-active', active);
          btn.setAttribute('aria-pressed', String(active));
        });
        applyFilters();
      });
    });

    if (searchInput) {
      searchInput.addEventListener('input', applyFilters);
      searchInput.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
          searchInput.value = '';
          applyFilters();
          searchInput.blur();
        }
      });
    }

    applyFilters();
  }

  /* ---------- copy link ---------- */
  var copyBtn = doc.querySelector('[data-copy]');
  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var label = copyBtn.querySelector('span');
      var done = function () {
        if (!label) return;
        var original = label.textContent;
        label.textContent = '已复制';
        copyBtn.classList.add('is-done');
        window.setTimeout(function () {
          label.textContent = original;
          copyBtn.classList.remove('is-done');
        }, 1800);
      };

      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(window.location.href).then(done).catch(function () {});
      } else {
        var area = doc.createElement('textarea');
        area.value = window.location.href;
        area.setAttribute('readonly', '');
        area.style.position = 'fixed';
        area.style.opacity = '0';
        doc.body.appendChild(area);
        area.select();
        try { doc.execCommand('copy'); done(); } catch (e) { /* ignore */ }
        doc.body.removeChild(area);
      }
    });
  }

  /* ---------- reading font size ---------- */
  var fontBtn = doc.querySelector('[data-fontsize]');
  if (fontBtn) {
    var articleBody = doc.getElementById('articleBody');
    var sizes = ['1.1rem', '1.18rem', '1.26rem'];
    var labels = ['字号 · 中', '字号 · 大', '字号 · 特大'];
    var sizeIndex = 0;
    try {
      var savedSize = parseInt(localStorage.getItem('songjian-fontsize') || '0', 10);
      if (savedSize >= 0 && savedSize < sizes.length) sizeIndex = savedSize;
    } catch (e) { /* ignore */ }

    var applySize = function () {
      if (articleBody) articleBody.style.setProperty('--reading-size', sizes[sizeIndex]);
      var text = fontBtn.querySelector('span');
      if (text) text.textContent = labels[sizeIndex];
    };
    applySize();

    fontBtn.addEventListener('click', function () {
      sizeIndex = (sizeIndex + 1) % sizes.length;
      try { localStorage.setItem('songjian-fontsize', String(sizeIndex)); } catch (e) { /* ignore */ }
      applySize();
    });
  }

  doc.documentElement.classList.add('is-ready');
})();
