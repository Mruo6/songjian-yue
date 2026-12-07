/* =========================================================
   松间月 · reading progress + table of contents
   ========================================================= */
(function () {
  'use strict';

  var doc = document;
  var bar = doc.getElementById('readingBar');
  var body = doc.getElementById('articleBody');
  var tocLinks = Array.prototype.slice.call(doc.querySelectorAll('.article-toc a'));
  var tocProgress = doc.getElementById('tocProgress');

  if (!body) return;

  var ticking = false;

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function updateProgress() {
    ticking = false;

    var rect = body.getBoundingClientRect();
    var viewport = window.innerHeight || 1;
    var total = rect.height - viewport + 220;
    var scrolled = -rect.top + 180;
    var ratio = total > 0 ? clamp(scrolled / total, 0, 1) : 0;

    if (bar) bar.style.width = (ratio * 100).toFixed(2) + '%';
    if (tocProgress) tocProgress.textContent = '读至 ' + Math.round(ratio * 100) + '%';
  }

  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(updateProgress);
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  updateProgress();

  /* ---------- active TOC heading ---------- */
  if (tocLinks.length && 'IntersectionObserver' in window) {
    var headings = tocLinks
      .map(function (link) {
        var id = decodeURIComponent(link.getAttribute('href').slice(1));
        return doc.getElementById(id);
      })
      .filter(Boolean);

    var setActive = function (id) {
      tocLinks.forEach(function (link) {
        link.classList.toggle('is-active', link.getAttribute('href') === '#' + id);
      });
    };

    var observer = new IntersectionObserver(
      function (entries) {
        var visible = entries
          .filter(function (entry) { return entry.isIntersecting; })
          .sort(function (a, b) { return a.boundingClientRect.top - b.boundingClientRect.top; });
        if (visible.length) setActive(visible[0].target.id);
      },
      { rootMargin: '-18% 0px -62% 0px', threshold: 0 }
    );

    headings.forEach(function (heading) { observer.observe(heading); });

    tocLinks.forEach(function (link) {
      link.addEventListener('click', function () {
        setActive(link.getAttribute('href').slice(1));
      });
    });
  }
})();
