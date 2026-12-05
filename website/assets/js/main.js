/* ============================================================
   屿汀 OS · 官网脚本
   零依赖，原生 JS
   ============================================================ */
(function () {
  'use strict';

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ------------------------------------------------------------
     1. 顶栏状态 + 滚动进度
     ------------------------------------------------------------ */
  var topbar = document.getElementById('topbar');
  var line = document.getElementById('scrollLine');
  var ticking = false;

  function updateChrome() {
    var y = window.scrollY || window.pageYOffset;
    var max = document.documentElement.scrollHeight - window.innerHeight;

    if (topbar) topbar.classList.toggle('is-stuck', y > 16);
    if (line) line.style.width = (max > 0 ? Math.min(y / max, 1) * 100 : 0) + '%';
  }

  function onScroll() {
    updateChrome();
    spy();
    ticking = false;
  }

  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });

  /* ------------------------------------------------------------
     2. 导航胶囊
     ------------------------------------------------------------ */
  var menu = document.getElementById('menu');
  var pill = document.getElementById('pill');
  var pillIn = document.getElementById('pillIn');
  var links = menu ? Array.prototype.slice.call(menu.querySelectorAll('.menu__link')) : [];
  var sections = links.map(function (a) {
    return document.querySelector(a.getAttribute('href'));
  });

  var pillX = null;
  var current = null;
  var stretchTimer = 0;
  var spyLock = 0;

  /* 把胶囊放到第 el 个链接下面 */
  function placePill(el, animate) {
    if (!menu || !pill || !el) return;

    var mRect = menu.getBoundingClientRect();
    var r = el.getBoundingClientRect();
    var x = r.left - mRect.left + menu.scrollLeft;
    var w = r.width;

    /* 首次、无动画、或系统要求减弱动效 —— 直接落位 */
    if (!animate || pillX === null) {
      pill.style.transition = 'none';
      pillIn.style.transition = 'none';
      pill.style.transform = 'translate3d(' + x + 'px,0,0)';
      pill.style.width = w + 'px';
      pill.classList.add('is-on');

      /* 强制一次回流，再恢复过渡，避免下一次切换从 0 宽度展开 */
      void pill.offsetWidth;
      requestAnimationFrame(function () {
        pill.style.transition = '';
        pillIn.style.transition = '';
      });

      pillX = x;
      return;
    }

    var dx = x - pillX;
    var dir = dx > 0 ? 1 : (dx < 0 ? -1 : 0);

    /* 沿运动方向拉长：向右移动锚在左端，向左移动锚在右端，
       于是「前缘」先冲出去，到位后回弹。 */
    if (dir !== 0) {
      pillIn.style.transformOrigin = dir > 0 ? 'left center' : 'right center';
      pillIn.classList.add('is-stretch');
      clearTimeout(stretchTimer);
      stretchTimer = setTimeout(function () {
        pillIn.classList.remove('is-stretch');
      }, 165);
    }

    pill.style.transform = 'translate3d(' + x + 'px,0,0)';
    pill.style.width = w + 'px';
    pill.classList.add('is-on');
    pillX = x;
  }

  function setActive(el, animate) {
    if (!el) return;
    links.forEach(function (l) { l.classList.toggle('is-active', l === el); });
    if (el !== current) {
      current = el;
      placePill(el, animate !== false && !reduce);
    }
  }

  /* 点击 / 键盘聚焦：立即切换，并临时锁住滚动侦测，避免途中来回跳 */
  links.forEach(function (a) {
    a.addEventListener('click', function () {
      setActive(a, true);
      spyLock = performance.now() + 1100;
    });
    a.addEventListener('focus', function () {
      if (a !== current) setActive(a, true);
    });
  });

  /* 滚动到哪个区块，胶囊跟到哪 */
  function spy() {
    if (!links.length || performance.now() < spyLock) return;

    var probe = window.innerHeight * 0.34;
    var idx = 0;
    var found = false;

    for (var i = 0; i < sections.length; i++) {
      var s = sections[i];
      if (s && s.getBoundingClientRect().top <= probe) { idx = i; found = true; }
    }

    /* 滚到底部时强制选最后一项 */
    if (window.innerHeight + (window.scrollY || 0) >= document.documentElement.scrollHeight - 6) {
      idx = links.length - 1;
      found = true;
    }

    /* 还在首屏、没进入任何区块时，保持第一项高亮 */
    setActive(links[found ? idx : 0], true);
  }

  /* 初始化 */
  function initMenu() {
    if (!menu || !links.length) return;

    var hash = window.location.hash;
    var byHash = links.filter(function (a) { return a.getAttribute('href') === hash; })[0];
    var first = byHash || links[0];

    current = first;
    first.classList.add('is-active');

    /* 带锚点进来时，浏览器还要滚一下；先锁住滚动侦测，别把胶囊拽回第一项 */
    if (byHash) spyLock = performance.now() + 700;

    /* 等首帧渲染完再落位，避免胶囊从左上角滑过来 */
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        placePill(first, false);
        spy();
      });
    });
  }

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(function () { placePill(current, false); });
  }

  window.addEventListener('resize', function () {
    placePill(current, false);
  }, { passive: true });

  /* ------------------------------------------------------------
     3. 滚动入场
     ------------------------------------------------------------ */
  var reveals = document.querySelectorAll('[data-reveal]');

  function countUp(el) {
    var target = parseInt(el.getAttribute('data-count'), 10) || 0;
    var suffix = el.getAttribute('data-suffix') || '';

    if (reduce) {
      el.textContent = target.toLocaleString('en-US') + suffix;
      return;
    }

    var dur = 1500;
    var t0 = performance.now();

    function tick(t) {
      var p = Math.min((t - t0) / dur, 1);
      var e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(target * e).toLocaleString('en-US') + suffix;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('is-in');

        var num = en.target.querySelector ? en.target.querySelector('[data-count]') : null;
        if (num && !num.dataset.done) {
          num.dataset.done = '1';
          countUp(num);
        }
        io.unobserve(en.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });

    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ------------------------------------------------------------
     4. 卡片跟随光斑
     ------------------------------------------------------------ */
  document.querySelectorAll('.card').forEach(function (card) {
    var raf = 0;
    card.addEventListener('pointermove', function (e) {
      if (reduce || raf) return;
      raf = requestAnimationFrame(function () {
        var r = card.getBoundingClientRect();
        card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        card.style.setProperty('--my', (e.clientY - r.top) + 'px');
        raf = 0;
      });
    });
    card.addEventListener('pointerleave', function () {
      card.style.setProperty('--mx', '50%');
      card.style.setProperty('--my', '0%');
    });
  });

  /* ------------------------------------------------------------
     5. 首屏视差
     ------------------------------------------------------------ */
  var mock = document.getElementById('mock');
  if (mock && !reduce && window.matchMedia('(pointer: fine)').matches) {
    var tx = 0, ty = 0, cx = 0, cy = 0, running = false, live = false;

    /* 入场动画走完再接管，别打断它 */
    setTimeout(function () { live = true; }, 1400);

    function loop() {
      cx += (tx - cx) * 0.07;
      cy += (ty - cy) * 0.07;

      mock.style.transform =
        'perspective(1400px) rotateY(' + (-4 + cx * 3.6).toFixed(2) + 'deg)' +
        ' rotateX(' + (1.5 + cy * 2.4).toFixed(2) + 'deg)' +
        ' translate3d(' + (cx * 7).toFixed(2) + 'px,' + (cy * 5).toFixed(2) + 'px,0)';

      if (Math.abs(tx - cx) > 0.0015 || Math.abs(ty - cy) > 0.0015) {
        requestAnimationFrame(loop);
      } else {
        running = false;
      }
    }

    window.addEventListener('pointermove', function (e) {
      if (!live) return;
      tx = (e.clientX / window.innerWidth - 0.5) * 2;
      ty = (e.clientY / window.innerHeight - 0.5) * 2;
      if (!running) { running = true; requestAnimationFrame(loop); }
    }, { passive: true });
  }

  /* ------------------------------------------------------------
     6. 壁纸灯箱
     ------------------------------------------------------------ */
  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lbImg');
  var lbCap = document.getElementById('lbCap');
  var lbClose = document.getElementById('lbClose');

  function closeLb() {
    if (!lb) return;
    lb.classList.remove('is-open');
    lb.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.shot').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (!lb || !lbImg) return;
      lbImg.src = btn.getAttribute('data-src');
      lbImg.alt = btn.getAttribute('data-name') || '';
      if (lbCap) lbCap.textContent = btn.getAttribute('data-name') || '';
      lb.classList.add('is-open');
      lb.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
      if (lbClose) lbClose.focus();
    });
  });

  if (lbClose) lbClose.addEventListener('click', closeLb);
  if (lb) {
    lb.addEventListener('click', function (e) {
      if (e.target === lb) closeLb();
    });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeLb();
  });

  /* ------------------------------------------------------------
     6.5 仓库链接提示（地址未填时给出反馈，避免像坏链接）
     ------------------------------------------------------------ */
  var toastEl = null;
  var toastTimer = null;

  function getToast() {
    if (toastEl) return toastEl;
    toastEl = document.createElement('div');
    toastEl.className = 'toast';
    toastEl.setAttribute('role', 'status');
    toastEl.setAttribute('aria-live', 'polite');
    document.body.appendChild(toastEl);
    return toastEl;
  }

  function toast(msg) {
    var el = getToast();
    el.textContent = msg;
    el.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('is-on'); }, 2600);
  }

  Array.prototype.forEach.call(document.querySelectorAll('.js-repo'), function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var where = a.getAttribute('data-where') || '仓库';
      toast(where + ' 仓库即将公开，镜像发布后会挂在那里');
    });
  });

  /* ------------------------------------------------------------
     7. 启动
     ------------------------------------------------------------ */
  function boot() {
    updateChrome();
    initMenu();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
