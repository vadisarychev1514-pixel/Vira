<script>
(function () {
  var root = document.documentElement;
  var live = document.getElementById('live-status');
  function announce(msg) {
    if (!live) return;
    live.textContent = '';
    setTimeout(function () { live.textContent = msg; }, 10);
  }

  /* Theme toggle */
  var themeBtn = document.getElementById('theme-toggle');
  function currentTheme() {
    var attr = root.getAttribute('data-theme');
    if (attr === 'light' || attr === 'dark') return attr;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('vira-theme', next); } catch (e) {}
      announce(next === 'dark' ? 'Включена тёмная тема' : 'Включена светлая тема');
    });
  }

  /* Reading progress bar */
  var pb = document.querySelector('.read-progress');
  if (pb) {
    var ticking = false;
    function updateProgress() {
      var h = document.documentElement;
      var max = h.scrollHeight - h.clientHeight;
      var p = max > 0 ? Math.min(1, Math.max(0, h.scrollTop / max)) : 0;
      pb.style.transform = 'scaleX(' + p + ')';
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(updateProgress);
      }
    }, { passive: true });
    updateProgress();
  }

  /* Active navigation item */
  var path = location.pathname;
  var navLinks = document.querySelectorAll('.nav-links a[href]');
  for (var i = 0; i < navLinks.length; i++) {
    var href = navLinks[i].getAttribute('href') || '';
    if (href.indexOf('wiki/') !== -1 && path.indexOf('/wiki/') !== -1) {
      navLinks[i].classList.add('active');
    } else if (href.indexOf('olymp/') !== -1 && path.indexOf('/olymp/') !== -1) {
      navLinks[i].classList.add('active');
    } else if (href.indexOf('#book') !== -1 && (path.indexOf('/book/') !== -1 || /\/(index\.html)?$/.test(path))) {
      navLinks[i].classList.add('active');
    }
  }

  /* Enhance code blocks with language header and copy button */
  var pres = document.querySelectorAll('main pre');
  for (var j = 0; j < pres.length; j++) {
    var pre = pres[j];
    if (pre.closest('.code-wrap')) continue;
    var code = pre.querySelector('code');
    var lang = '';
    if (code && code.className) {
      var m = /(?:language-|sourceCode\s+)([a-zA-Z0-9_+-]+)/.exec(code.className);
      if (m && m[1] !== 'sourceCode') lang = m[1];
    }
    var wrap = document.createElement('div');
    wrap.className = 'code-wrap';
    var bar = document.createElement('div');
    bar.className = 'code-bar';
    var label = document.createElement('span');
    label.className = 'code-lang';
    label.setAttribute('translate', 'no');
    label.textContent = lang || 'code';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy-btn';
    btn.setAttribute('aria-label', 'Скопировать код');
    btn.textContent = 'Копировать';
    (function (targetPre, button) {
      var timer = null;
      button.addEventListener('click', function () {
        var text = targetPre.textContent || '';
        function done() {
          button.textContent = 'Скопировано';
          button.classList.add('copied');
          announce('Код скопирован');
          if (timer) clearTimeout(timer);
          timer = setTimeout(function () {
            button.textContent = 'Копировать';
            button.classList.remove('copied');
          }, 1600);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, fallback);
        } else {
          fallback();
        }
        function fallback() {
          var ta = document.createElement('textarea');
          ta.value = text;
          ta.setAttribute('readonly', '');
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); done(); } catch (e) {}
          document.body.removeChild(ta);
        }
      });
    })(pre, btn);
    bar.appendChild(label);
    bar.appendChild(btn);
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(bar);
    wrap.appendChild(pre);
  }

  /* Home page search/filter */
  var filterInput = document.getElementById('card-filter');
  if (filterInput) {
    var emptyMsg = document.getElementById('filter-empty');
    var items = document.querySelectorAll('main .cards li');
    function applyFilter() {
      var q = filterInput.value.trim().toLowerCase();
      var visible = 0;
      for (var k = 0; k < items.length; k++) {
        var txt = (items[k].textContent || '').toLowerCase();
        var match = !q || txt.indexOf(q) !== -1;
        items[k].classList.toggle('hidden-by-filter', !match);
        if (match) visible++;
      }
      var headings = document.querySelectorAll('main .cards');
      for (var h = 0; h < headings.length; h++) {
        var list = headings[h];
        var anyVis = list.querySelector('li:not(.hidden-by-filter)') !== null;
        var prev = list.previousElementSibling;
        if (prev && prev.tagName === 'H2') prev.style.display = anyVis || !q ? '' : 'none';
        if (prev && prev.tagName === 'P' && prev.classList.contains('lede')) {
          prev.style.display = anyVis || !q ? '' : 'none';
          var pp = prev.previousElementSibling;
          if (pp && pp.tagName === 'H2') pp.style.display = anyVis || !q ? '' : 'none';
        }
        list.style.display = anyVis || !q ? '' : 'none';
      }
      if (emptyMsg) emptyMsg.style.display = visible === 0 && q ? 'block' : 'none';
    }
    filterInput.addEventListener('input', applyFilter);
    filterInput.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && filterInput.value) {
        filterInput.value = '';
        applyFilter();
      }
    });
  }
})();
</script>
