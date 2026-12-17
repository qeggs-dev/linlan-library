/* 临岚市图书馆 · 纯逻辑（可单测；无 DOM 依赖） */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LINLAN_CORE = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var EDITION_COUNT = 5;

  function normalizeDigits(input) {
    return String(input === null || input === undefined ? '' : input).normalize('NFKC').replace(/\s+/g, '');
  }

  function nextEdition(prev) {
    var n = Number(prev);
    if (!Number.isInteger(n) || n < 1 || n > EDITION_COUNT) return 1;
    return n === EDITION_COUNT ? 1 : n + 1;
  }

  function parseEditionParam(search) {
    try {
      var raw = new URLSearchParams(search || '').get('v');
      if (!raw) return null;
      var n = Number(raw);
      return Number.isInteger(n) && n >= 1 && n <= EDITION_COUNT ? n : null;
    } catch (e) { return null; }
  }

  function pickEdition(query, previous) {
    return parseEditionParam(query) || nextEdition(previous);
  }

  function getEdition(content, no) {
    var list = content && content.editions ? content.editions : [];
    for (var i = 0; i < list.length; i++) if (list[i].no === no) return list[i];
    return null;
  }

  function phraseFromEditions(editions, order) {
    return (order || []).map(function (n) {
      var e = editions[n - 1];
      return e ? String(e.lead.first) : '';
    }).join('');
  }

  function checkCode(input, code) {
    return normalizeDigits(input) === normalizeDigits(code);
  }

  function toMorse(code, table) {
    return normalizeDigits(code).split('').map(function (ch) { return table[ch] || ''; });
  }

  function decodeMorse(groups, table) {
    var inverse = {};
    Object.keys(table).forEach(function (k) { inverse[table[k]] = k; });
    return (groups || []).map(function (g) { return inverse[g] === undefined ? '?' : inverse[g]; }).join('');
  }

  function prettyMorse(code) {
    return String(code).split('').map(function (ch) { return ch === '.' ? '·' : ch === '-' ? '—' : ch; }).join(' ');
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }

  /**
   * 当前版次 + 公共内容的检索索引。不外泄其它版次；不索引结局全文。
   * @returns {{kind:string,title:string,text:string,href:string,haystack:string}[]}
   */
  function buildSearchIndex(content, edition) {
    var out = [];
    function add(kind, title, text, href) {
      out.push({ kind: kind, title: title, text: text || '', href: href, haystack: (title + ' ' + (text || '') + ' ' + kind).toLowerCase() });
    }
    add('栏目', '通知公告', '本馆重要通知与活动信息，均在本栏公布。', '#notices');
    add('栏目', '本馆数据', '今日到馆、在馆阅读、本日借出、在线咨询。', '#stats');
    add('栏目', '本期荐读', '本期由第一阅览室为各位读者选书数种。', '#books');
    add('栏目', '闭馆之后', '每天 21:00，本馆闭馆。但有一间阅览室，从 2008 年起，夜里一直开着。', '#night');
    add('栏目', '闭馆音乐', '每日 21:00 播放的提示音。音阶对照：do＝1、re＝2、mi＝3、fa＝4、sol＝5。', '#music');
    add('栏目', '值班铃', '值班室夜间联络以值班铃鸣响：短响（·）为点，长响（—）为划，一声一位数字。', '#bell');
    add('栏目', '铃语数字对照', '《馆员内务手册》附录：值班铃的摩斯数字对照表。', '#bell');
    add('栏目', '夜间阅览须知', '夜间阅览室公开节录。', '#rules');
    add('栏目', '闭架书库 · 夜间自助取书', '输入取书码，对应柜门自会打开。', '#puzzle');
    add('栏目', '常见问题', '预约、读者证、到馆人数、借阅记录、在线咨询。', '#faq');
    add('栏目', '意见箱', '意见箱自 2003 年 10 月 1 日起不再开启。', '#feedbackForm');
    add('栏目', '联系我们', '临岚市望水路 17 号。总服务台 0000-000000，值班室一楼 100 室。', '#contact');
    add('栏目', '编务手记', '《临图夜读》编辑部校样批注。第 12 期。', '#editorial');
    add('栏目', '值班日志', '夜班值守记录。', '#log');

    if (edition) {
      (edition.notices || []).forEach(function (n) { add('公告', n.title, n.body, '#notices'); });
      (edition.books || []).forEach(function (b) { add('馆藏', '《' + b.title + '》', b.author + ' · ' + b.callNo + ' · ' + b.blurb, '#books'); });
      add('公告', edition.lead.first + edition.lead.rest, edition.lead.body.join(' '), '#notices');
    }
    (content.faqs || []).forEach(function (f) { add('问答', f.q, f.a, '#faq'); });
    (content.rules || []).slice(0, content.ruleExcerptCount || 4).forEach(function (r) { add('须知', r, '夜间阅览须知 · 公开节录', '#rules'); });
    (content.hours || []).forEach(function (h) { add('时间', h.time + ' ' + h.title, h.line, '#night'); });

    return out;
  }

  function searchIndex(index, query) {
    var q = String(query || '').trim().toLowerCase();
    if (!q) return [];
    var terms = q.split(/\s+/).filter(Boolean);
    return index.filter(function (item) {
      return terms.every(function (t) { return item.haystack.indexOf(t) !== -1; });
    }).slice(0, 24);
  }

  return {
    EDITION_COUNT: EDITION_COUNT,
    normalizeDigits: normalizeDigits,
    nextEdition: nextEdition,
    parseEditionParam: parseEditionParam,
    pickEdition: pickEdition,
    getEdition: getEdition,
    phraseFromEditions: phraseFromEditions,
    checkCode: checkCode,
    toMorse: toMorse,
    decodeMorse: decodeMorse,
    prettyMorse: prettyMorse,
    esc: esc,
    buildSearchIndex: buildSearchIndex,
    searchIndex: searchIndex
  };
});
