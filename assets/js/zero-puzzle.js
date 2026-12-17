/* 0 位读者的出口答案：只认「38」的若干等价写法。纯逻辑，供单测。 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LINLAN_ZERO = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var ANSWER = 38;
  function normalizeAnswer(raw) {
    var s = raw == null ? '' : String(raw);
    try { s = s.normalize('NFKC'); } catch (e) {}
    s = s.trim().replace(/\s+/g, '').replace(/[，,。.、！!？?]/g, '');
    s = s.replace(/^(请问|回答|答案|我是)/, '');
    s = s.replace(/^第/, '');
    s = s.replace(/(位读者|位|号|名)$/, '');
    if (/^[0-9]+$/.test(s)) return Number(s) === ANSWER ? String(ANSWER) : s;
    if (s === '三十八') return '38';
    return s;
  }
  function isCorrect(raw) { return normalizeAnswer(raw) === '38'; }
  return { ANSWER: ANSWER, normalizeAnswer: normalizeAnswer, isCorrect: isCorrect };
});
