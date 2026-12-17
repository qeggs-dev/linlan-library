/* 临岚市图书馆 · 页面运行时（lead 集成） */
(function () {
  'use strict';

  var C = window.LINLAN_CONTENT;
  var core = window.LINLAN_CORE;
  var audio = window.LINLAN_AUDIO || null;
  var rift = window.LINLAN_RIFT || null;
  if (!C || !core) { console.error('LINLAN: content.js / core.js missing'); return; }

  function $(id) { return document.getElementById(id); }
  function all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(s) { return core.esc(s); }
  function setText(id, text) { var n = $(id); if (n) n.textContent = text; }
  function lsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }
  function reduceMotion() { try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } }

  /* 刷新，就是门：先看上一屏留下的位置是否属于「本馆无法管理之地」。 */
  if (rift) {
    var pendingRift = null;
    try { pendingRift = window.sessionStorage.getItem(rift.KEYS.rift); } catch (e0) {}
    if (pendingRift) {
      var riftTarget = rift.getRift(pendingRift);
      try { window.sessionStorage.removeItem(rift.KEYS.rift); } catch (e1) {}
      if (riftTarget) {
        // 直连 home.html 的开发路径也遵守同一规则：跨页进入零位/夹层即重置该题进度（不能吃旧解锁跳关）。
        try { if (riftTarget.progressKeys) { for (var pk = 0; pk < riftTarget.progressKeys.length; pk++) window.localStorage.removeItem(riftTarget.progressKeys[pk]); } } catch (eReset) {}
        window.location.replace(riftTarget.page); return;
      }
    }
  }

  /* ---------- 版次选择 ---------- */
  var forced = core.parseEditionParam(window.location.search);
  var prev = parseInt(lsGet('linlan-edition') || '0', 10);
  var editionNo = forced || core.nextEdition(prev);
  if (!forced) lsSet('linlan-edition', String(editionNo));
  var edition = core.getEdition(C, editionNo) || C.editions[0];

  /* 阅览痕迹：只在您自己的浏览器里。本馆不记录。 */
  var traceSeen = [];
  var traceHeard = [];
  var traceStatusText = '';
  var fromRiftReturn = false;
  if (rift) {
    traceSeen = rift.addSeen(rift.safeJsonParse(lsGet(rift.KEYS.seen) || '[]', []), edition.no);
    traceHeard = rift.normalizeHeard(rift.safeJsonParse(lsGet(rift.KEYS.heard) || '[]', []));
    lsSet(rift.KEYS.seen, JSON.stringify(traceSeen));
    try {
      if (window.sessionStorage.getItem(rift.KEYS.returned) === '1') {
        fromRiftReturn = true;
        window.sessionStorage.removeItem(rift.KEYS.returned);
      }
    } catch (e2) {}
  }

  document.documentElement.setAttribute('data-edition', String(edition.no));
  document.body.setAttribute('data-edition', String(edition.no));
  document.title = '临岚市图书馆 · 第 ' + edition.no + ' 版（0 人在读）';

  /* ---------- 渲染：五版差异 ---------- */
  function renderEdition() {
    setText('heroTitle', edition.heroTitle);
    setText('heroSub', edition.heroSub);
    setText('editionNo', String(edition.no));
    setText('heroEditionNo', String(edition.no));
    all('.edition-word').forEach(function (n) { n.textContent = edition.word; });

    setText('leadChar', edition.lead.first);
    setText('leadRest', edition.lead.rest);
    setText('leadMeta', '发布时间：' + edition.lead.date + '　·　来源：' + edition.lead.source + '　·　阅读：0');
    var leadBody = $('leadBody');
    if (leadBody) {
      leadBody.innerHTML = edition.lead.body.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('');
    }
    var noticeList = $('noticeList');
    if (noticeList) {
      noticeList.innerHTML = edition.notices.map(function (n) {
        return '<li class="notice-item"><details><summary>' +
          '<time class="notice-date">' + esc(n.date) + '</time>' +
          '<span class="notice-title">' + esc(n.title) + '</span>' +
          '<span class="chev" aria-hidden="true">＋</span>' +
          '</summary><div class="notice-body"><p>' + esc(n.body) + '</p></div></details></li>';
      }).join('');
    }
    var bookGrid = $('bookGrid');
    if (bookGrid) {
      bookGrid.innerHTML = edition.books.map(function (b, i) {
        var series = '临图荐读 · ' + ('0' + (i + 1)).slice(-2);
        return '<article class="book-card" data-tone="' + esc(b.tone || 'pine') + '">' +
          '<div class="book-cover" aria-hidden="true">' +
            '<span class="book-cover-series">' + esc(series) + '</span>' +
            '<span class="book-cover-title">' + esc(b.title) + '</span>' +
            '<span class="book-cover-author">' + esc(b.author) + '</span>' +
          '</div>' +
          '<div class="book-info">' +
            '<p class="book-callno">馆藏 · ' + esc(b.callNo) + '</p>' +
            '<h3 class="book-title">' + esc(b.title) + '</h3>' +
            '<p class="book-author">' + esc(b.author) + '</p>' +
            '<p class="book-blurb">' + esc(b.blurb) + '</p>' +
            '<p class="book-status">在馆 · 可阅览</p>' +
          '</div></article>';
      }).join('');
    }
    setText('editionQuote', edition.quote.text);
    setText('editionQuoteSource', edition.quote.source);

    setText('dutyTitle', edition.dutyLog.label);
    var dutyLog = $('dutyLog');
    if (dutyLog) {
      dutyLog.innerHTML = edition.dutyLog.lines.map(function (ln) {
        return '<p class="duty-line"><time>' + esc(ln[0]) + '</time><span>' + esc(ln[1]) + '</span></p>';
      }).join('');
    }
  }

  /* ---------- 渲染：公共部分 ---------- */
  function renderShared() {
    var statsGrid = $('statsGrid');
    if (statsGrid) {
      statsGrid.innerHTML = C.stats.map(function (s) {
        return '<div class="stat"><span class="stat-label">' + esc(s.label) + '</span>' +
          '<span class="stat-figure"><strong class="stat-number">' + esc(s.value) + '</strong>' +
          '<span class="stat-unit">' + esc(s.unit) + '</span></span></div>';
      }).join('');
    }
    var statsNote = $('statsNote');
    if (statsNote) statsNote.innerHTML = C.statsNote.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('');

    var hoursSteps = $('hoursSteps');
    if (hoursSteps) {
      hoursSteps.innerHTML = C.hours.map(function (hr, i) {
        return '<div class="hours-step" id="hourStep' + i + '" data-i="' + i + '">' +
          '<span class="hours-step-time">' + esc(hr.time) + '</span>' +
          '<span class="hours-step-title">' + esc(hr.title) + '</span>' +
          '<span class="hours-step-line">' + esc(hr.line) + '</span></div>';
      }).join('');
    }
    var hoursDots = $('hoursDots');
    if (hoursDots) {
      hoursDots.innerHTML = C.hours.map(function () { return '<span class="hours-dot"></span>'; }).join('');
    }

    var cn = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '十二'];
    var ruleList = $('ruleList');
    if (ruleList) {
      ruleList.innerHTML = C.rules.slice(0, C.ruleExcerptCount || 4).map(function (r, i) {
        return '<li class="rule-item"><span class="rule-no">' + cn[i] + '</span><p class="rule-text">' + esc(r) + '</p></li>';
      }).join('');
      setText('rulesFooter', C.rulesFooter || '');
    }

    var faqList = $('faqList');
    if (faqList) {
      faqList.innerHTML = C.faqs.map(function (f) {
        return '<details class="faq-item"><summary>' +
          '<span class="faq-mark">问</span><span class="faq-q">' + esc(f.q) + '</span>' +
          '<span class="chev" aria-hidden="true">＋</span></summary>' +
          '<div class="faq-a"><span class="faq-a-mark">答</span><p class="faq-a-text">' + esc(f.a) + '</p></div></details>';
      }).join('');
    }

    var morseTable = $('morseTable');
    if (morseTable) {
      var rows = '';
      var digits = '0123456789';
      for (var i = 0; i < digits.length; i++) {
        var d = digits.charAt(i);
        var raw = C.morseDigits[d] || '';
        var pretty = raw.replace(/\./g, '·').replace(/-/g, '—').split('').join(' ');
        rows += '<div class="morse-row"><span class="morse-digit">' + d + '</span><span class="morse-code">' + esc(pretty) + '</span></div>';
      }
      morseTable.innerHTML = rows;
    }

    var endingBody = $('endingBody');
    if (endingBody) {
      var eb = '<div class="ending-rules">';
      C.ending.body.forEach(function (line) { eb += '<p class="ending-rule">' + esc(line) + '</p>'; });
      eb += '</div>';
      if (C.ending.coda && C.ending.coda.length) {
        eb += '<div class="ending-coda-wrap">';
        C.ending.coda.forEach(function (line, i) {
          eb += '<p class="' + (i === 0 ? 'ending-coda' : 'ending-coda-line') + '">' + esc(line) + '</p>';
        });
        eb += '</div>';
      }
      if (C.ending.foot) eb += '<p class="ending-foot">' + esc(C.ending.foot) + '</p>';
      endingBody.innerHTML = eb;
    }
  }


  /* ---------- 阅览痕迹与抹除 ---------- */
  var TRACE_HEARD_NAMES = { scale: '音阶', closing: '闭馆音乐', bell: '值班铃' };
  var traceErasedNo = null;

  function renderTrace() {
    var host = $('traceSeals');
    if (!host) return;
    var out = '';
    for (var i = 1; i <= 5; i++) {
      if (traceSeen.indexOf(i) === -1) continue;
      out += '<span class="trace-seal is-seen" data-no="' + i + '">' +
        '<b>' + esc(C.editions[i - 1].lead.first) + '</b>' +
        '<span>第 ' + i + ' 版</span></span>';
    }
    if (traceErasedNo !== null && traceSeen.indexOf(traceErasedNo) === -1) {
      out += '<span class="trace-seal is-erased" data-no="' + traceErasedNo + '"><b>□</b><span>淡了</span></span>';
    }
    if (!out) out = '<p class="trace-empty">还没有留下字迹。</p>';
    host.innerHTML = out;
    var hd = $('traceHeard');
    if (hd) {
      var hn = ['scale', 'closing', 'bell'].filter(function (k) { return traceHeard.indexOf(k) !== -1; })
        .map(function (k) { return TRACE_HEARD_NAMES[k]; });
      hd.textContent = hn.length ? '听过的回声：' + hn.join('、') : '还没有听见什么。';
    }
    setText('traceStatus', traceStatusText);
  }

  function recordHeard(kind) {
    if (!rift || ['scale', 'closing', 'bell'].indexOf(kind) === -1) return;
    traceHeard = rift.addHeard(traceHeard, kind);
    lsSet(rift.KEYS.heard, JSON.stringify(traceHeard));
    renderTrace();
  }


  function eraseTrace(reason) {
    if (!rift) return null;
    var seed = (Date.now() + edition.no * 13 + traceSeen.length * 7) | 0;
    var result = rift.eraseFromTrace({ seen: traceSeen, heard: traceHeard }, seed);
    if (!result.erased) return null;
    traceSeen = result.trace.seen;
    traceHeard = result.trace.heard;
    lsSet(rift.KEYS.seen, JSON.stringify(traceSeen));
    lsSet(rift.KEYS.heard, JSON.stringify(traceHeard));
    var label = result.erased.label;
    traceErasedNo = (result.erased.kind === 'seen') ? result.erased.value : null;
    if (reason === 'return') {
      traceStatusText = '从馆外回来以后，' + label + '淡了。它跟着您回来了。';
    } else {
      var how = result.erased.kind === 'seen' ? '再翻到那一版，字会回来。' : '再听一遍，声音会回来。';
      traceStatusText = '有一条不属于本馆的东西经过了。它没有看见您。' + label + '淡了——您抄下的那句话，缺了一角。' + how;
    }
    renderTrace();
    document.body.setAttribute('data-trace-erased', '1');
    return result.erased;
  }

  function maybeScheduleErasure() {
    if (!rift) return;
    if (fromRiftReturn) {
      if (rift.isComplete({ seen: traceSeen }) && lsGet(rift.KEYS.erased) !== '1') lsSet(rift.KEYS.erased, '1');
      window.setTimeout(function () { if (traceSeen.length || traceHeard.length) eraseTrace('return'); }, 900);
      return;
    }
    if (rift.isComplete({ seen: traceSeen }) && lsGet(rift.KEYS.erased) !== '1') {
      window.setTimeout(function () {
        if (lsGet(rift.KEYS.erased) === '1') return;
        lsSet(rift.KEYS.erased, '1');
        eraseTrace('complete');
      }, 1500);
    }
  }

  /* ---------- 滚动：阅读进度、章节、时间轴 ---------- */
  var hoursState = -1;
  var hourSteps = [];
  var hourDots = [];
  var chapterIds = ['hero', 'notices', 'stats', 'books', 'night', 'rules', 'faq', 'contact', 'colophon', 'editorial'];
  var chapterEls = [];

  function setHours(index) {
    if (index === hoursState) return;
    hoursState = index;
    var h = C.hours[index];
    if (!h) return;
    setText('hoursClock', h.time);
    setText('hoursLine', h.title + '。' + h.line);
    hourSteps.forEach(function (el, i) {
      el.classList.toggle('is-active', i === index);
      el.classList.toggle('is-past', i < index);
    });
    hourDots.forEach(function (el, i) {
      el.classList.toggle('is-active', i === index);
      el.classList.toggle('is-past', i < index);
    });
  }

  function computeHours() {
    if (!hourSteps.length) return;
    var mid = window.innerHeight * 0.5;
    var best = 0, bestDist = Infinity;
    for (var i = 0; i < hourSteps.length; i++) {
      var r = hourSteps[i].getBoundingClientRect();
      var c = r.top + r.height / 2;
      var d = Math.abs(c - mid);
      if (d < bestDist) { bestDist = d; best = i; }
    }
    setHours(best);
  }


  var lastRiftZone = null;
  function setRiftZone(id) {
    if (id === lastRiftZone) return;
    lastRiftZone = id;
    document.body.setAttribute('data-rift-zone', id || '');
    try {
      if (id && rift) window.sessionStorage.setItem(rift.KEYS.rift, id);
      else window.sessionStorage.removeItem('linlan-rift');
    } catch (e) {}
  }

  function computeRiftZone() {
    if (!rift) return;
    var mid = window.innerHeight * 0.5;
    var inPuzzle = false, inEditorial = false, inContact = false, inStats = false;
    var bandTop = window.innerHeight * 0.25, bandBottom = window.innerHeight * 0.75;
    var pz = $('puzzle');
    if (pz) { var pr = pz.getBoundingClientRect(); inPuzzle = pr.top <= bandBottom && pr.bottom >= bandTop; }
    var ed = $('editorial');
    if (ed) { var er = ed.getBoundingClientRect(); inEditorial = er.top <= bandBottom && er.bottom >= bandTop; }
    var ct = $('contact');
    if (ct) { var cr = ct.getBoundingClientRect(); inContact = cr.top <= bandBottom && cr.bottom >= bandTop; }
    var st = $('stats');
    if (st) { var sr = st.getBoundingClientRect(); inStats = sr.top <= bandBottom && sr.bottom >= bandTop; }
    var id = rift.riftAtState({ hoursActive: hoursState, inPuzzle: inPuzzle, inEditorial: inEditorial, inContact: inContact, inStats: inStats });
    setRiftZone(id);
  }

  var scrollPending = false;
  function updateScroll() {
    scrollPending = false;
    var doc = document.documentElement;
    var max = Math.max(1, doc.scrollHeight - window.innerHeight);
    var p = Math.min(1, Math.max(0, (window.pageYOffset || doc.scrollTop || 0) / max));
    void p;
    var line = window.innerHeight * 0.34;
    var current = 'hero';
    for (var i = 0; i < chapterEls.length; i++) {
      var el = chapterEls[i];
      if (!el) continue;
      var top = el.getBoundingClientRect().top;
      if (top <= line) current = chapterIds[i];
    }
    document.body.setAttribute('data-chapter', current);
    computeHours();
    computeRiftZone();
  }
  function queueScroll() {
    if (scrollPending) return;
    scrollPending = true;
    window.requestAnimationFrame(updateScroll);
  }

  /* ---------- 站内检索 ---------- */
  var searchIndex = core.buildSearchIndex(C, edition);
  function closeSearch() {
    var panel = $('searchPanel');
    if (panel) { panel.hidden = true; panel.classList.remove('is-open'); }
  }
  function runSearch() {
    var input = $('searchInput');
    var panel = $('searchPanel');
    var resultsEl = $('searchResults');
    var noteEl = $('searchNote');
    var heading = $('searchHeading');
    if (!input || !panel || !resultsEl) return;
    var q = input.value.trim();
    panel.hidden = false;
    panel.classList.add('is-open');
    if (!q) {
      heading.textContent = '站内检索';
      resultsEl.innerHTML = '<p class="search-empty">请输入检索词。</p>';
      noteEl.textContent = '本次检索未被记录。';
      return;
    }
    var results = core.searchIndex(searchIndex, q);
    heading.textContent = '检索结果 · 「' + q + '」';
    if (!results.length) {
      resultsEl.innerHTML = '<p class="search-empty">未检索到相关内容。本馆没有可供查阅的更多记录。</p>';
    } else {
      resultsEl.innerHTML = results.map(function (r) {
        return '<a class="search-hit" href="' + esc(r.href) + '">' +
          '<span class="search-hit-kind">' + esc(r.kind) + '</span>' +
          '<span class="search-hit-title">' + esc(r.title) + '</span>' +
          '<span class="search-hit-text">' + esc(String(r.text).slice(0, 110)) + '</span></a>';
      }).join('');
    }
    noteEl.textContent = '共 ' + results.length + ' 条结果　·　本次检索未被记录　·　检索历史：0 条';
    try { panel.scrollIntoView({ block: 'nearest' }); } catch (e) {}
  }

  /* ---------- 意见箱 ---------- */
  function initFeedback() {
    var form = $('feedbackForm');
    if (!form) return;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var t = $('feedbackText');
      var s = $('feedbackStatus');
      var text = t ? t.value.trim() : '';
      if (!text) { if (s) s.textContent = '意见箱是空的。'; return; }
      if (t) t.value = '';
      if (s) {
        s.textContent = '已投入。该意见箱自 2003 年 10 月 1 日起不再开启，本馆不会阅读您的留言。';
        s.classList.add('is-shown');
      }
    });
  }

  /* ---------- 取书码与结局 ---------- */
  function fillEndingMeta() {
    var stamp = $('endingStamp');
    if (stamp) stamp.textContent = '第 ' + C.code + ' 号柜 · 内部资料';
    var title = $('endingTitle');
    if (title) title.textContent = C.ending.title;
    var sub = document.querySelector('.ending-sub');
    if (sub) sub.textContent = C.ending.subtitle;
  }
  function openEnding() {
    var dlg = $('endingDialog');
    if (!dlg) return;
    if (typeof dlg.showModal === 'function') {
      if (!dlg.open) dlg.showModal();
    } else {
      dlg.setAttribute('open', '');
    }
    document.documentElement.classList.add('modal-open');
    try { dlg.scrollTop = 0; } catch (e) {}
  }
  function initCode() {
    var form = $('codeForm');
    if (!form) return;
    var input = $('codeInput');
    var status = $('codeStatus');
    var receipt = $('receipt');
    var submit = $('codeSubmit');
    var endingBtn = $('openEnding');
    var dialog = $('endingDialog');
    var attempts = 0;

    input.addEventListener('input', function () {
      var clean = core.normalizeDigits(input.value).replace(/[^0-9]/g, '').slice(0, 4);
      if (input.value !== clean) input.value = clean;
      if (status) { status.textContent = ''; status.classList.remove('is-error'); }
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var val = core.normalizeDigits(input.value);
      input.value = val;
      if (!/^[0-9]{4}$/.test(val)) {
        if (status) { status.textContent = '请输入四位数字。'; status.classList.remove('is-ok'); status.classList.add('is-error'); }
        input.focus();
        return;
      }
      attempts++;
      if (core.checkCode(val, C.code)) {
        if (status) { status.textContent = '取书码正确。闭架书库第 ' + C.code + ' 号柜已打开。'; status.classList.remove('is-error'); status.classList.add('is-ok'); }
        if (receipt) {
          receipt.hidden = false;
          setText('receiptCode', C.code);
          setText('receiptTitle', '《' + C.ending.title + '》');
          receipt.classList.remove('is-shaking');
        }
        fillEndingMeta();
        document.body.classList.add('is-unlocked');
        try { receipt.scrollIntoView({ behavior: reduceMotion() ? 'auto' : 'smooth', block: 'center' }); } catch (err) {}
        if (endingBtn) window.setTimeout(function () { try { endingBtn.focus({ preventScroll: true }); } catch (err2) {} }, 450);
      } else {
        if (status) {
          status.textContent = '取书码不正确。';
          status.classList.add('is-error');
          status.classList.remove('is-ok');
        }
        if (submit) {
          submit.classList.remove('is-shaking');
          void submit.offsetWidth;
          submit.classList.add('is-shaking');
        }
        try { input.select(); } catch (err3) {}
      }
    });

    if (endingBtn) endingBtn.addEventListener('click', openEnding);
    if (dialog) {
      dialog.addEventListener('close', function () { document.documentElement.classList.remove('modal-open'); });
      dialog.addEventListener('click', function (e) { if (e.target === dialog) dialog.close(); });
    }
    var closeBtn = $('endingClose');
    if (closeBtn) closeBtn.addEventListener('click', function () { if (dialog) dialog.close(); });
  }

  /* ---------- 声音 ---------- */
  var soundFallback = true;
  var hasGesture = false;
  function audioEnabled() {
    if (audio && typeof audio.isEnabled === 'function') return !!audio.isEnabled();
    return soundFallback;
  }
  function setAudioEnabled(on) {
    if (audio && typeof audio.setEnabled === 'function') audio.setEnabled(on);
    else soundFallback = on;
  }
  function syncSoundUI() {
    var t = $('soundToggle'); var label = $('soundLabel');
    var on = audioEnabled();
    if (t) {
      t.setAttribute('aria-pressed', on ? 'true' : 'false');
      t.setAttribute('aria-label', on ? '声音：开，点击关闭' : '声音：关，点击开启');
      t.classList.toggle('is-off', !on);
    }
    if (label) label.textContent = on ? '声音：开' : '声音：关';
  }
  function tryUnlock() {
    if (!audio || typeof audio.unlock !== 'function') return;
    try { var p = audio.unlock(); if (p && typeof p.catch === 'function') p.catch(function () {}); } catch (e) {}
  }
  function onFirstGesture() {
    if (hasGesture) return;
    hasGesture = true;
    if (audioEnabled()) tryUnlock();
    syncSoundUI();
  }
  function initSound() {
    if ($('soundToggle')) {
      $('soundToggle').addEventListener('click', function () {
        hasGesture = true;
        setAudioEnabled(!audioEnabled());
        if (audioEnabled()) tryUnlock();
        syncSoundUI();
      });
    }
    window.addEventListener('pointerdown', onFirstGesture, { passive: true });
    window.addEventListener('touchstart', onFirstGesture, { passive: true });
    window.addEventListener('keydown', onFirstGesture);
    window.addEventListener('wheel', onFirstGesture, { passive: true });
    window.addEventListener('scroll', onFirstGesture, { passive: true });
    syncSoundUI();

    function statusOf(kind) { return kind === 'bell' ? $('bellStatus') : $('musicStatus'); }
    function say(kind, msg) { var n = statusOf(kind); if (n) n.textContent = msg; }
    function meter(on) { all('.audio-meter').forEach(function (m) { m.classList.toggle('is-playing', !!on); }); }
    var busyKind = null;
    var audioRun = 0; // 每次播放（或停止）递增；旧 Promise 的迟到回调不能影响新一次播放

    function runAudio(kind) {
      if (!audioEnabled()) { say(kind, '声音已关闭。'); return; }
      if (!audio) { say(kind, '音频引擎尚未载入。'); return; }
      hasGesture = true;
      tryUnlock();
      syncSoundUI();
      if (busyKind) { try { if (audio.stopAll) audio.stopAll(); } catch (e) {} }
      audioRun += 1;
      var runToken = audioRun;
      busyKind = kind;
      if (kind === 'scale') {
        say('scale', '正在播放音阶。');
        meter(true);
      } else if (kind === 'closing') {
        say('closing', '正在播放今晚的闭馆音乐。');
        meter(true);
      } else {
        say('bell', '正在播放值班铃。');
      }
      var result;
      try {
        result = kind === 'scale' ? audio.playScale() : kind === 'closing' ? audio.playClosingMusic() : audio.playBell();
      } catch (err) { busyKind = null; meter(false); say(kind, '声音播放失败。'); return; }
      var ended = function () {
        if (runToken !== audioRun || busyKind !== kind) return;
        busyKind = null;
        meter(false);
        recordHeard(kind);
        say(kind, '播放完毕。');
      };
      if (result && typeof result.then === 'function') {
        result.then(ended, function () { if (runToken !== audioRun || busyKind !== kind) return; busyKind = null; meter(false); say(kind, '播放中止。'); });
      } else {
        window.setTimeout(ended, kind === 'bell' ? 12000 : 6000);
      }
    }
    function stopAudioAll() {
      audioRun += 1;
      busyKind = null;
      meter(false);
      try { if (audio && audio.stopAll) audio.stopAll(); } catch (e) {}
      say('scale', '已停止。');
      say('closing', '已停止。');
      say('bell', '已停止。');
    }

    var pa = $('playScale'), pc = $('playClosing'), pb = $('playBell'), sa = $('stopAudio');
    if (pa) pa.addEventListener('click', function () { runAudio('scale'); });
    if (pc) pc.addEventListener('click', function () { runAudio('closing'); });
    if (pb) pb.addEventListener('click', function () { runAudio('bell'); });
    if (sa) sa.addEventListener('click', stopAudioAll);
  }

  /* ---------- 初始化 ---------- */

  function init() {
    renderShared();
    renderEdition();
    renderTrace();
    maybeScheduleErasure();

    hourSteps = all('.hours-step', $('hoursSteps') || document);
    hourDots = all('.hours-dot', $('hoursDots') || document);
    chapterEls = chapterIds.map(function (id) { return $(id); });

    var sf = $('searchForm');
    if (sf) sf.addEventListener('submit', function (e) { e.preventDefault(); runSearch(); });
    var sc = $('searchClose');
    if (sc) sc.addEventListener('click', function () { closeSearch(); var i = $('searchInput'); if (i) i.focus(); });
    var sr = $('searchResults');
    if (sr) sr.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a.search-hit') : null;
      if (a) closeSearch();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { var p = $('searchPanel'); if (p && !p.hidden) closeSearch(); }
    });

    initFeedback();
    initCode();
    initSound();

    window.addEventListener('scroll', queueScroll, { passive: true });
    window.addEventListener('resize', queueScroll);
    window.addEventListener('load', queueScroll);
    setHours(0);
    updateScroll();
    document.body.classList.add('is-ready');

    try { if (window.parent !== window) window.parent.postMessage({ type: 'linlan-view', view: 'home' }, '*'); } catch (pe) {}
    try { if (window.parent !== window) window.parent.postMessage({ type: 'linlan-title', title: document.title }, '*'); } catch (pe2) {}


    /* 夜巡附页：点地点名，把那段话滚到眼前中间；真正的门仍由刷新打开。 */
    var nightRouteLinks = document.querySelectorAll('.night-route-list a[href^="#"]');
    for (var nri = 0; nri < nightRouteLinks.length; nri++) nightRouteLinks[nri].addEventListener('click', function (ev) {
      var targetId = this.getAttribute('href');
      var target = null;
      try { target = document.querySelector(targetId); } catch (err) {}
      if (!target) return;
      ev.preventDefault();
      try { target.scrollIntoView({ block: 'center', behavior: reduceMotion() ? 'auto' : 'smooth' }); } catch (err2) { try { target.scrollIntoView(); } catch (err3) {} }
    });

    window.__LINLAN__ = {
      edition: edition.no,
      code: C.code,
      editionObj: edition,
      search: runSearch,
      openEnding: openEnding,
      getAudio: function () { return audio; },
      getTrace: function () { return { seen: traceSeen.slice(), heard: traceHeard.slice(), status: traceStatusText }; },
      getRiftZone: function () { return lastRiftZone; },
      eraseNow: function () { return eraseTrace('manual'); }
    };
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();