/* 临岚市图书馆 · 夜间声讯引擎（全 Web Audio 合成，无外部音频文件）
 * 对外接口：window.LINLAN_AUDIO（见 docs/build-contract.md）。
 * 浏览器分支之外的 Node 分支只提供纯函数与可注入的 createAudio()，加载时不会碰 AudioContext。
 * 状态：getState() / onStateChange(fn) / DOM CustomEvent('linlan:audio-state'，别名为 'linlan:audio')。
 */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    var content = null;
    try { content = require('./content.js'); } catch (e) { content = null; }
    module.exports = factory(root, content, true);
  } else {
    root.LINLAN_AUDIO = factory(root, root.LINLAN_CONTENT || null, false);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function (root, content, isNode) {
  'use strict';

  var STORAGE_KEY = 'linlan-sound';
  var STORAGE_OFF = 'off';
  var EVENT_NAME = 'linlan:audio-state';
  var EVENT_ALIAS = 'linlan:audio';

  var FALLBACK_MORSE = {
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.'
  };
  var FALLBACK_NOTES = ['mi', 'do', 'sol', 're', 'fa'];
  var SCALE_NOTES = ['do', 're', 'mi', 'fa', 'sol'];
  var NOTE_FREQ = { do: 261.63, re: 293.66, mi: 329.63, fa: 349.23, sol: 392.00 };
  var NOTE_NUMBER = { do: 1, re: 2, mi: 3, fa: 4, sol: 5 };

  /* 全部时长单位：毫秒。闭馆音乐为 5 个单音（约 5.4 秒），音阶约 3.36 秒。
   * 值班铃：点 120ms、划 360ms（3u）、组内间隔 120ms（1u）、组间 840ms（7u）、
   * 起铃前留 1000ms、尾留 700ms；2741 共 20 声，总时长 10940ms。 */
  var TIMING = {
    leadInMs: 80,
    tailMs: 200,
    scaleNoteMs: 520,
    scaleGapMs: 120,
    closingNoteMs: 800,
    closingGapMs: 280,
    bellLeadMs: 1000,
    bellTailMs: 700,
    bellUnitMs: 120,
    bellDashMs: 360,
    bellSymbolGapMs: 120,
    bellGroupGapMs: 840,
    ambienceFadeMs: 1800
  };

  var PITCHED_PARTIALS = [
    { ratio: 1, gain: 1, type: 'sine' },
    { ratio: 2, gain: 0.18, type: 'sine' },
    { ratio: 3, gain: 0.045, type: 'sine' }
  ];
  var BELL_PARTIALS = [
    { ratio: 1, gain: 1, type: 'sine' },
    { ratio: 2, gain: 0.22, type: 'sine' },
    { ratio: 3.01, gain: 0.06, type: 'sine' }
  ];
  var PITCHED_PEAK = 0.14;   // 旋律主音峰值（-17 dBFS 左右，安静）
  var BELL_PEAK = 0.12;      // 值班铃主音峰值
  var BELL_FREQ = 880;       // 值班铃基频：与 do–sol 音阶分开，不干扰听音高
  var AMBIENCE_LEVEL = 0.05; // 归一化后的噪声床增益：整段 RMS 约 0.01（极轻）
  var AMBIENCE_RMS = 0.2;
  var AMBIENCE_SECONDS = 4;
  var AMBIENCE_CROSSFADE_SECONDS = 0.6;

  function normalizeMorse(src) {
    var out = {};
    if (!src || typeof src !== 'object') return null;
    for (var i = 0; i <= 9; i++) {
      var k = String(i);
      var v = src[k];
      if (typeof v !== 'string' || !/^[.-]{5}$/.test(v)) return null;
      out[k] = v;
    }
    return out;
  }

  function normalizeClosingNotes(src) {
    if (!Array.isArray(src) || src.length !== 5) return FALLBACK_NOTES.slice();
    var out = [];
    for (var i = 0; i < src.length; i++) {
      var n = String(src[i]).toLowerCase();
      if (!Object.prototype.hasOwnProperty.call(NOTE_FREQ, n)) return FALLBACK_NOTES.slice();
      out.push(n);
    }
    return out;
  }

  function copyOwn(obj) {
    var out = {};
    Object.keys(obj || {}).forEach(function (k) { out[k] = obj[k]; });
    return out;
  }

  var rawContent = (content && typeof content === 'object') ? content : {};
  var morseDigits = normalizeMorse(rawContent.morseDigits) || normalizeMorse(FALLBACK_MORSE);
  var closingNotes = normalizeClosingNotes(rawContent.closingNotes);
  var closingNumbers = closingNotes.map(function (n) { return NOTE_NUMBER[n]; });
  var rawCode = rawContent.code == null ? '' : String(rawContent.code);
  var bellCode = /^[0-9]{4}$/.test(rawCode) ? rawCode : '2741';

  function buildNotePlan(notes, noteMs, gapMs) {
    var cursor = TIMING.leadInMs;
    var list = [];
    for (var i = 0; i < notes.length; i++) {
      var note = notes[i];
      list.push({
        index: i,
        note: note,
        number: NOTE_NUMBER[note] || null,
        freq: NOTE_FREQ[note] || 0,
        startMs: cursor,
        durationMs: noteMs
      });
      cursor += noteMs;
      if (i < notes.length - 1) cursor += gapMs;
    }
    return { notes: list, totalMs: cursor + TIMING.tailMs };
  }

  function buildScalePlan() {
    return buildNotePlan(SCALE_NOTES, TIMING.scaleNoteMs, TIMING.scaleGapMs);
  }

  function buildClosingPlan() {
    return buildNotePlan(closingNotes, TIMING.closingNoteMs, TIMING.closingGapMs);
  }

  /* 把四位数字展开成四组点划事件（毫秒时间轴）。不发声，供排程与单测共用。
   * 一组（一个数字）= 5 个符号之间各隔 1u；下一组之前留 7u 静默（与组内 1u 明显区分）。
   * 以 2741 为例：..--- / --... / ....- / .----，共 20 声。 */
  function buildBellPlan(code, table, unitMs) {
    code = (code === undefined || code === null) ? bellCode : String(code);
    table = table || morseDigits;
    var unit = Number(unitMs);
    if (!isFinite(unit) || unit <= 0) unit = TIMING.bellUnitMs;
    var dash = unit * 3;
    var symbolGap = unit;
    var groupGap = unit * 7;
    var cursor = TIMING.bellLeadMs;
    var groups = [];
    var events = [];
    for (var g = 0; g < code.length; g++) {
      var digit = code.charAt(g);
      var pattern = table[digit];
      if (typeof pattern !== 'string' || !/^[.-]+$/.test(pattern)) return null;
      var group = { index: g, digit: digit, pattern: pattern, startMs: cursor, endMs: 0, events: [] };
      for (var i = 0; i < pattern.length; i++) {
        var sym = pattern.charAt(i);
        var dur = sym === '.' ? unit : dash;
        var ev = {
          groupIndex: g, symbolIndex: i, symbol: sym,
          startMs: cursor, durationMs: dur, endMs: cursor + dur
        };
        group.events.push(ev);
        events.push(ev);
        cursor += dur;
        if (i < pattern.length - 1) cursor += symbolGap;
      }
      group.endMs = cursor;
      if (g < code.length - 1) cursor += groupGap;
      groups.push(group);
    }
    return {
      code: code, unitMs: unit, dashMs: dash, symbolGapMs: symbolGap, groupGapMs: groupGap,
      groups: groups, events: events, totalMs: cursor + TIMING.bellTailMs
    };
  }

  var scalePlan = buildScalePlan();
  var closingPlan = buildClosingPlan();
  var bellPlan = buildBellPlan();

  var DEBUG = {
    closingNumbers: closingNumbers.slice(),
    closingNotes: closingNotes.slice(),
    closingFrequencies: closingNotes.map(function (n) { return NOTE_FREQ[n]; }),
    scaleNotes: SCALE_NOTES.slice(),
    scaleFrequencies: SCALE_NOTES.map(function (n) { return NOTE_FREQ[n]; }),
    bellCode: bellCode,             // 字符串 '2741'（契约占位符为带引号字符串）
    bellCodeNumber: Number(bellCode),
    bellGroups: bellPlan ? bellPlan.groups.map(function (g) { return g.pattern; }) : [],
    morseDigits: copyOwn(morseDigits),
    timing: copyOwn(TIMING),
    totals: {
      scaleMs: scalePlan.totalMs,
      closingMs: closingPlan.totalMs,
      bellMs: bellPlan ? bellPlan.totalMs : 0
    }
  };

  var INTERNALS = {
    buildNotePlan: buildNotePlan,
    buildScalePlan: buildScalePlan,
    buildClosingPlan: buildClosingPlan,
    buildBellPlan: buildBellPlan,
    normalizeMorse: normalizeMorse
  };

  /* 播放 Promise 的约定：正常播完 → resolve({ ok:true, completed:true, ... })；
   * 被停止、被替换、被禁用、无音频支持而未能播完 → reject(LinlanAudioError)。
   * app.js 的 runAudio 以 .then(ended, aborted) 消费，因此中止时会显示「播放中止」。 */
  function audioError(result) {
    var err = new Error('LINLAN_AUDIO ' + result.cue + ': ' + result.reason);
    err.name = 'LinlanAudioError';
    err.ok = false;
    err.cue = result.cue;
    err.durationMs = result.durationMs;
    err.completed = false;
    err.reason = result.reason;
    return err;
  }

  function safeGetStorage(win) {
    try { return win && win.localStorage ? win.localStorage : null; } catch (e) { return null; }
  }

  function createAudio(env) {
    env = env || {};
    var win = env.window || {};
    var doc = env.document !== undefined ? env.document : (win.document || null);
    var storage = Object.prototype.hasOwnProperty.call(env, 'storage') ? env.storage : safeGetStorage(win);
    var Ctor = env.AudioContext || win.AudioContext || win.webkitAudioContext || null;
    var setT = env.setTimeout || (typeof win.setTimeout === 'function'
      ? function (fn, ms) { return win.setTimeout(fn, ms); }
      : function (fn, ms) { return setTimeout(fn, ms); });
    var clearT = env.clearTimeout || (typeof win.clearTimeout === 'function'
      ? function (id) { return win.clearTimeout(id); }
      : function (id) { return clearTimeout(id); });
    var rng = typeof env.random === 'function' ? env.random : Math.random;

    var enabled = readStoredEnabled();
    var ctx = null;
    var ambienceBuffer = null;
    var ambience = null;
    var ambienceOn = false;
    var activeCue = null;
    var cueSeq = 0;
    var listeners = [];
    var lastStateJson = null;

    function readStoredEnabled() {
      try {
        if (storage && typeof storage.getItem === 'function' && storage.getItem(STORAGE_KEY) === STORAGE_OFF) return false;
      } catch (e) {}
      return true;
    }

    function persistOff() {
      try { if (storage && typeof storage.setItem === 'function') storage.setItem(STORAGE_KEY, STORAGE_OFF); } catch (e) {}
    }

    function removePersistedOff() {
      try { if (storage && typeof storage.removeItem === 'function') storage.removeItem(STORAGE_KEY); } catch (e) {}
    }

    function contextRunning() {
      return !!ctx && (ctx.state === 'running' || typeof ctx.state === 'undefined');
    }

    function snapshot() {
      return {
        enabled: !!enabled,
        unlocked: contextRunning(),
        contextState: ctx ? String(ctx.state || 'unknown') : 'none',
        ambience: !!ambienceOn,
        cue: activeCue ? activeCue.cue : null,
        playing: !!activeCue,
        durationMs: activeCue ? activeCue.durationMs : 0
      };
    }

    function emitDom(detail) {
      var target = doc || win;
      if (!target || typeof target.dispatchEvent !== 'function') return;
      var CE = win.CustomEvent || (typeof CustomEvent !== 'undefined' ? CustomEvent : null);
      if (!CE) return;
      try { target.dispatchEvent(new CE(EVENT_NAME, { detail: detail, bubbles: true })); } catch (e) {}
      try { target.dispatchEvent(new CE(EVENT_ALIAS, { detail: detail, bubbles: true })); } catch (e) {}
    }

    function notify(force) {
      var snap = snapshot();
      var json = null;
      try { json = JSON.stringify(snap); } catch (e) {}
      if (!force && json !== null && json === lastStateJson) return;
      lastStateJson = json;
      var list = listeners.slice();
      for (var i = 0; i < list.length; i++) {
        try { list[i](snap); } catch (e) {}
      }
      emitDom(snap);
    }

    function onStateChange(fn) {
      if (typeof fn !== 'function') return function () {};
      listeners.push(fn);
      try { fn(snapshot()); } catch (e) {}
      return function () {
        var i = listeners.indexOf(fn);
        if (i !== -1) listeners.splice(i, 1);
      };
    }

    function getState() { return snapshot(); }

    function ensureContext() {
      if (ctx) return ctx;
      if (typeof Ctor !== 'function') return null;
      try {
        try { ctx = new Ctor({ latencyHint: 'interactive' }); } catch (e1) { ctx = new Ctor(); }
      } catch (e2) { ctx = null; return null; }
      if (!ctx) return null;
      try { ctx.onstatechange = function () { notify(); }; } catch (e3) {}
      return ctx;
    }

    function resumeContext() {
      var c = ensureContext();
      if (!c) return Promise.resolve(false);
      if (contextRunning()) return Promise.resolve(true);
      var r;
      try { r = c.resume(); } catch (e) { return Promise.resolve(false); }
      if (!r || typeof r.then !== 'function') return Promise.resolve(contextRunning());
      return r.then(function () { return contextRunning(); }, function () { return false; });
    }

    /* ---------- 环境声：极轻的带气声棕色噪声床，交叉淡化后无缝循环 ---------- */
    function buildAmbienceBuffer() {
      var sr = Math.max(8000, Math.floor(Number(ctx.sampleRate) || 44100));
      var n = Math.max(1, Math.floor(sr * AMBIENCE_SECONDS));
      var c = Math.min(Math.floor(sr * AMBIENCE_CROSSFADE_SECONDS), Math.floor(n / 2));
      var total = n + c;
      var raw = new Float32Array(total);
      var lastBrown = 0;
      var air = 0;
      for (var i = 0; i < total; i++) {
        var white = rng() * 2 - 1;
        lastBrown = (lastBrown + 0.02 * white) / 1.02;
        air += 0.08 * (white - air);
        raw[i] = lastBrown * 1.2 + air * 0.55;
      }
      var out = new Float32Array(n);
      for (var j = 0; j < n; j++) {
        if (j < c) {
          var mix = j / c;
          out[j] = raw[j] * mix + raw[j + n] * (1 - mix);
        } else {
          out[j] = raw[j];
        }
      }
      var sum = 0;
      for (var k = 0; k < n; k++) sum += out[k] * out[k];
      var rms = Math.sqrt(sum / n) || 1;
      var scale = AMBIENCE_RMS / rms;
      for (var q = 0; q < n; q++) out[q] *= scale;
      var buf = ctx.createBuffer(1, n, sr);
      var data = buf.getChannelData(0);
      for (var m = 0; m < n; m++) data[m] = out[m];
      return buf;
    }

    function startAmbienceInternal() {
      if (!enabled || !contextRunning() || ambienceOn) return ambienceOn;
      var src = null;
      var g = null;
      try {
        if (!ambienceBuffer) ambienceBuffer = buildAmbienceBuffer();
        src = ctx.createBufferSource();
        src.buffer = ambienceBuffer;
        src.loop = true;
        g = ctx.createGain();
        var now = Number(ctx.currentTime) || 0;
        var p = g.gain;
        if (typeof p.cancelScheduledValues === 'function') p.cancelScheduledValues(now);
        p.setValueAtTime(0.0001, now);
        if (typeof p.exponentialRampToValueAtTime === 'function') {
          p.exponentialRampToValueAtTime(AMBIENCE_LEVEL, now + TIMING.ambienceFadeMs / 1000);
        } else {
          p.value = AMBIENCE_LEVEL;
        }
        src.connect(g);
        g.connect(ctx.destination);
        src.start(now);
        ambience = { source: src, gain: g };
        ambienceOn = true;
        return true;
      } catch (e) {
        try { if (src && src.stop) src.stop(0); } catch (e1) {}
        try { if (src) src.disconnect(); } catch (e2) {}
        try { if (g) g.disconnect(); } catch (e3) {}
        ambience = null;
        ambienceOn = false;
        return false;
      }
    }

    function stopAmbienceInternal() {
      var a = ambience;
      ambience = null;
      ambienceOn = false;
      if (!a) return;
      try { a.source.stop(0); } catch (e) {}
      try { a.source.disconnect(); } catch (e2) {}
      try { a.gain.disconnect(); } catch (e3) {}
    }

    /* ---------- 音色 ---------- */
    function schedulePitchedNote(freq, when, dur, token) {
      for (var i = 0; i < PITCHED_PARTIALS.length; i++) {
        var part = PITCHED_PARTIALS[i];
        var osc = ctx.createOscillator();
        var g = ctx.createGain();
        osc.type = part.type;
        osc.frequency.setValueAtTime(freq * part.ratio, when);
        var top = PITCHED_PEAK * part.gain;
        var atk = Math.min(0.025, dur * 0.2);
        g.gain.setValueAtTime(0.0001, when);
        g.gain.exponentialRampToValueAtTime(top, when + atk);
        g.gain.exponentialRampToValueAtTime(Math.max(0.0001, top * 0.62), when + dur * 0.55);
        g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
        g.gain.setValueAtTime(0, when + dur + 0.001);
        osc.connect(g);
        g.connect(ctx.destination);
        osc.start(when);
        osc.stop(when + dur + 0.03);
        token.oscs.push(osc);
        token.nodes.push(osc);
        token.nodes.push(g);
      }
    }

    function scheduleBellTick(when, dur, token) {
      for (var i = 0; i < BELL_PARTIALS.length; i++) {
        var part = BELL_PARTIALS[i];
        var osc = ctx.createOscillator();
        var g = ctx.createGain();
        osc.type = part.type;
        osc.frequency.setValueAtTime(BELL_FREQ * part.ratio, when);
        var top = BELL_PEAK * part.gain;
        g.gain.setValueAtTime(0.0001, when);
        g.gain.exponentialRampToValueAtTime(top, when + 0.004);
        g.gain.exponentialRampToValueAtTime(Math.max(0.0001, top * 0.66), when + Math.max(0.02, dur * 0.7));
        g.gain.exponentialRampToValueAtTime(0.0001, when + dur);
        g.gain.setValueAtTime(0, when + dur + 0.001);
        osc.connect(g);
        g.connect(ctx.destination);
        osc.start(when);
        osc.stop(when + dur + 0.02);
        token.oscs.push(osc);
        token.nodes.push(osc);
        token.nodes.push(g);
      }
    }

    function scheduleNotePlan(plan, token) {
      var base = Number(ctx.currentTime) || 0;
      for (var i = 0; i < plan.notes.length; i++) {
        var n = plan.notes[i];
        if (!n.freq) continue;
        schedulePitchedNote(n.freq, base + n.startMs / 1000, n.durationMs / 1000, token);
      }
    }

    function scheduleBellPlan(plan, token) {
      var base = Number(ctx.currentTime) || 0;
      for (var i = 0; i < plan.events.length; i++) {
        var ev = plan.events[i];
        scheduleBellTick(base + ev.startMs / 1000, ev.durationMs / 1000, token);
      }
    }

    /* ---------- 线索播放 ---------- */
    function failure(name, reason) {
      return { ok: false, cue: name, durationMs: 0, completed: false, reason: reason };
    }

    function settleToken(token, result) {
      if (token.settled) return;
      token.settled = true;
      if (result && result.ok && result.completed) {
        try { token.resolve(result); } catch (e) {}
      } else {
        try { token.reject(audioError(result)); } catch (e2) {}
      }
    }

    function disconnectTokenNodes(token) {
      for (var i = 0; i < token.nodes.length; i++) {
        try { token.nodes[i].disconnect(); } catch (e) {}
      }
      token.nodes = [];
    }

    function cancelActiveCue(reason) {
      var token = activeCue;
      if (!token) return false;
      activeCue = null;
      if (token.timer !== null && token.timer !== undefined) {
        try { clearT(token.timer); } catch (e) {}
        token.timer = null;
      }
      for (var i = 0; i < token.oscs.length; i++) {
        try { token.oscs[i].stop(0); } catch (e1) {}
      }
      disconnectTokenNodes(token);
      settleToken(token, {
        ok: true, cue: token.cue, durationMs: token.durationMs,
        completed: false, reason: reason || 'stopped'
      });
      return true;
    }

    function finishCue(token) {
      if (activeCue !== token) return;
      activeCue = null;
      token.timer = null;
      disconnectTokenNodes(token);
      settleToken(token, {
        ok: true, cue: token.cue, durationMs: token.durationMs,
        completed: true, reason: 'ended'
      });
      notify();
    }

    function startCue(name, plan) {
      if (activeCue) cancelActiveCue('replaced');
      var token = {
        id: ++cueSeq, cue: name, durationMs: plan.totalMs, timer: null,
        oscs: [], nodes: [], settled: false, resolve: null, reject: null, promise: null
      };
      token.promise = new Promise(function (resolve, reject) { token.resolve = resolve; token.reject = reject; });
      try {
        if (name === 'scale' || name === 'closing') scheduleNotePlan(plan, token);
        else if (name === 'bell') scheduleBellPlan(plan, token);
        else throw new Error('unknown cue: ' + name);
      } catch (e) {
        for (var i = 0; i < token.oscs.length; i++) { try { token.oscs[i].stop(0); } catch (e1) {} }
        disconnectTokenNodes(token);
        notify();
        settleToken(token, failure(name, 'error'));
        return token.promise;
      }
      activeCue = token;
      try {
        token.timer = setT(function () { finishCue(token); }, plan.totalMs);
      } catch (e2) {
        try { for (var j = 0; j < token.oscs.length; j++) token.oscs[j].stop(0); } catch (e3) {}
        disconnectTokenNodes(token);
        notify();
        settleToken(token, failure(name, 'error'));
        return token.promise;
      }
      notify();
      return token.promise;
    }

    function prepareCue(name, plan) {
      if (!enabled) return Promise.reject(audioError(failure(name, 'disabled')));
      if (!ensureContext()) return Promise.reject(audioError(failure(name, 'unavailable')));
      if (contextRunning()) {
        if (!ambienceOn) startAmbienceInternal();
        return startCue(name, plan);
      }
      return resumeContext().then(function (ok) {
        if (!ok) { notify(); throw audioError(failure(name, 'blocked')); }
        if (!enabled) { notify(); throw audioError(failure(name, 'disabled')); }
        if (!ambienceOn) startAmbienceInternal();
        return startCue(name, plan);
      });
    }

    function playScale() { return prepareCue('scale', scalePlan); }
    function playClosingMusic() { return prepareCue('closing', closingPlan); }
    function playBell() {
      if (!bellPlan) return Promise.reject(audioError(failure('bell', 'unavailable')));
      return prepareCue('bell', bellPlan);
    }

    /* ---------- 开关 / 解锁 / 环境声对外接口 ---------- */
    function unlock() {
      if (!enabled) return Promise.resolve(false);
      return resumeContext().then(function (ok) {
        if (!ok) { notify(); return false; }
        if (!enabled) { notify(); return false; }
        if (!ambienceOn) startAmbienceInternal();
        notify();
        return true;
      });
    }

    function startAmbience() {
      if (!enabled) return Promise.resolve(false);
      if (ambienceOn) return Promise.resolve(true);
      if (contextRunning()) {
        var started = startAmbienceInternal();
        if (started) notify();
        return Promise.resolve(started);
      }
      return resumeContext().then(function (ok) {
        if (!ok || !enabled) { notify(); return false; }
        var s = startAmbienceInternal();
        if (s) notify();
        return s;
      });
    }

    function stopAmbience() {
      if (!ambienceOn && !ambience) return false;
      stopAmbienceInternal();
      notify();
      return true;
    }

    function stopAll() {
      var changed = false;
      if (activeCue) { cancelActiveCue('stopped'); changed = true; }
      if (ambienceOn || ambience) { stopAmbienceInternal(); changed = true; }
      if (changed) notify();
      return snapshot();
    }

    function isEnabled() { return enabled; }

    function setEnabled(value) {
      var next = !!value;
      if (next === enabled) return enabled;
      enabled = next;
      if (!enabled) {
        cancelActiveCue('stopped');
        stopAmbienceInternal();
        persistOff();
        notify();
        return false;
      }
      removePersistedOff();
      notify();
      if (ctx && contextRunning()) {
        if (!ambienceOn) { if (startAmbienceInternal()) notify(); }
        return true;
      }
      resumeContext().then(function (ok) {
        if (!enabled) return;
        if (ok) { if (!ambienceOn) startAmbienceInternal(); notify(); }
      });
      return true;
    }

    function toggle() {
      setEnabled(!enabled);
      return enabled;
    }

    return {
      isEnabled: isEnabled,
      setEnabled: setEnabled,
      toggle: toggle,
      unlock: unlock,
      startAmbience: startAmbience,
      stopAmbience: stopAmbience,
      playScale: playScale,
      playClosingMusic: playClosingMusic,
      playBell: playBell,
      stopAll: stopAll,
      getState: getState,
      onStateChange: onStateChange,
      subscribe: onStateChange,
      DEBUG: DEBUG
    };
  }

  /* 第一次 pointerdown / keydown / touchstart（以及无障碍 click）时解锁 Web Audio。
   * app.js 也可以显式调用 unlock()；这里是幂等兜底。若声音已被用户关闭则不算成功，下一次手势再试。 */
  function attachGestureUnlock(api, win, doc) {
    if (!doc || typeof doc.addEventListener !== 'function') return function () {};
    var events = ['pointerdown', 'keydown', 'touchstart', 'click'];
    var fired = false;
    var removed = false;
    function cleanup() {
      if (removed) return;
      removed = true;
      for (var i = 0; i < events.length; i++) {
        try { doc.removeEventListener(events[i], onGesture, { passive: true }); } catch (e1) {}
        try { doc.removeEventListener(events[i], onGesture, false); } catch (e2) {}
      }
    }
    function onGesture() {
      if (fired) return;
      fired = true;
      var result;
      try { result = api.unlock(); } catch (e) { result = null; }
      Promise.resolve(result).then(function (ok) {
        if (ok) cleanup();
        else fired = false;
      }, function () { fired = false; });
    }
    for (var i = 0; i < events.length; i++) {
      try { doc.addEventListener(events[i], onGesture, { passive: true }); }
      catch (e) { try { doc.addEventListener(events[i], onGesture, false); } catch (e2) {} }
    }
    return cleanup;
  }

  var defaultDoc = (typeof document !== 'undefined') ? document : null;
  var defaultEnv = { window: root, document: defaultDoc };
  if (isNode) defaultEnv.storage = null;
  var api = createAudio(defaultEnv);
  api.createAudio = createAudio;
  api._internals = INTERNALS;
  api.EVENT_NAME = EVENT_NAME;
  api.EVENT_ALIAS = EVENT_ALIAS;
  if (!isNode && defaultDoc) attachGestureUnlock(api, root, defaultDoc);
  return api;
});
