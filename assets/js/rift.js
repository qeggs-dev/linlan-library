/* 临岚市图书馆 · 位面与阅览痕迹的纯逻辑（可单测） */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LINLAN_RIFT = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  var RIFTS = [
    {
      id: 'zero',
      name: '0 位读者',
      place: '00:00 · 今日到馆 0 人',
      page: 'planes/zero.html',
      theme: '存在 / 数字',
      progressKeys: ['linlan-zero-awake', 'linlan-zero-named', 'linlan-zero-solved']
    },
    {
      id: 'flesh',
      name: '食书层',
      place: '闭架书库 · 夜间自助取书',
      page: 'planes/flesh.html',
      theme: '血肉 / 身体',
      progressKeys: ['linlan-flesh-awake', 'linlan-flesh-solved']
    },
    {
      id: 'mirror',
      name: '对页馆',
      place: '页脚以下 · 校样批注与编务手记',
      page: 'planes/mirror.html',
      theme: '镜像 / 被注视',
      progressKeys: ['linlan-mirror-awake', 'linlan-mirror-solved']
    },
    {
      id: 'echo',
      name: '总机',
      place: '联系我们 · 0000-000000',
      page: 'planes/echo.html',
      theme: '声音 / 回声'
    },
    {
      id: 'stair',
      name: '夹层',
      place: '本馆数据 · 楼层之间',
      page: 'planes/stair.html',
      theme: '空间 / 阈限',
      progressKeys: ['linlan-stair-awake', 'linlan-stair-solved']
    }
  ];
  var BY_ID = {};
  RIFTS.forEach(function (r) { BY_ID[r.id] = r; });

  var KEYS = {
    rift: 'linlan-rift',            // sessionStorage：当前位置属于哪个位面入口
    returned: 'linlan-returned',    // sessionStorage：刚从位面回来
    seen: 'linlan-seen',            // localStorage：看过的版次 [1..5]
    heard: 'linlan-heard',          // localStorage：听完的声讯 ['scale','closing','bell']
    erased: 'linlan-erasure-done'   // localStorage：第一次集齐后的抹除是否发生过
  };

  function getRift(id) { return BY_ID[id] || null; }

  /** seen：去重、只保留 1–5、升序。 */
  function normalizeSeen(list) {
    var out = [];
    (list || []).forEach(function (n) {
      n = Number(n);
      if (Number.isInteger(n) && n >= 1 && n <= 5 && out.indexOf(n) === -1) out.push(n);
    });
    return out.sort(function (a, b) { return a - b; });
  }

  function addSeen(list, no) {
    var out = normalizeSeen(list);
    no = Number(no);
    if (Number.isInteger(no) && no >= 1 && no <= 5 && out.indexOf(no) === -1) out.push(no);
    return out.sort(function (a, b) { return a - b; });
  }

  function normalizeHeard(list) {
    var allowed = ['scale', 'closing', 'bell'];
    var out = [];
    (list || []).forEach(function (v) { if (allowed.indexOf(v) !== -1 && out.indexOf(v) === -1) out.push(v); });
    return out;
  }

  function addHeard(list, cue) {
    var out = normalizeHeard(list);
    if (out.indexOf(cue) === -1 && ['scale', 'closing', 'bell'].indexOf(cue) !== -1) out.push(cue);
    return out;
  }

  function isComplete(trace) {
    return normalizeSeen(trace && trace.seen).length === 5;
  }

  /**
   * 抹除一条痕迹。优先抹“版次首字”（线索失效），没有版次痕迹时抹声讯。
   * 纯函数：同样的 seed 给出同样结果，便于测试。
   */
  function eraseFromTrace(trace, seed) {
    var seen = normalizeSeen(trace && trace.seen);
    var heard = normalizeHeard(trace && trace.heard);
    if (seen.length) {
      var i = Math.abs(Math.floor(Number(seed) || 0)) % seen.length;
      var value = seen[i];
      var newSeen = seen.slice(0, i).concat(seen.slice(i + 1));
      return {
        trace: { seen: newSeen, heard: heard },
        erased: { kind: 'seen', value: value, label: '第 ' + value + ' 版的刊头字' }
      };
    }
    if (heard.length) {
      var j = Math.abs(Math.floor(Number(seed) || 0)) % heard.length;
      var cue = heard[j];
      var names = { scale: '音阶', closing: '闭馆音乐', bell: '值班铃' };
      var newHeard = heard.slice(0, j).concat(heard.slice(j + 1));
      return {
        trace: { seen: seen, heard: newHeard },
        erased: { kind: 'heard', value: cue, label: names[cue] || cue }
      };
    }
    return { trace: { seen: seen, heard: heard }, erased: null };
  }

  /** 当前位置有没有资格进入位面。hoursActive 是 0–6 的步骤序号（4 = 00:00）。 */
  function riftAtState(state) {
    state = state || {};
    if (state.inEditorial) return 'mirror';
    if (state.inPuzzle) return 'flesh';
    if (state.inContact) return 'echo';
    if (state.inStats) return 'stair';
    if (state.hoursActive === 4) return 'zero';
    return null;
  }

  function safeJsonParse(text, fallback) {
    try { var v = JSON.parse(text); return v === null || v === undefined ? fallback : v; }
    catch (e) { return fallback; }
  }

  return {
    RIFTS: RIFTS,
    BY_ID: BY_ID,
    KEYS: KEYS,
    getRift: getRift,
    normalizeSeen: normalizeSeen,
    addSeen: addSeen,
    normalizeHeard: normalizeHeard,
    addHeard: addHeard,
    isComplete: isComplete,
    eraseFromTrace: eraseFromTrace,
    riftAtState: riftAtState,
    safeJsonParse: safeJsonParse
  };
});
