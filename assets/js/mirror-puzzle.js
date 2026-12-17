/* 对页馆的出口答案：一道数字题，唯一答案 3（号椅）。纯逻辑，供页面与单测。 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LINLAN_MIRROR = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var ANSWER = '3';
  function normalizeAnswer(raw) {
    var s = raw == null ? '' : String(raw);
    try { s = s.normalize('NFKC'); } catch (e) {}
    s = s.trim().replace(/\s+/g, '').replace(/[，,。、！!？?]/g, '');
    s = s.replace(/^(请问|回答|答案|我是)/, '');
    s = s.replace(/^第/, '');
    s = s.replace(/(号椅子|号椅|号位|号|把椅子|把椅|把|椅子|椅|位|张)$/, '');
    if (s === '三' || s === '叁') return ANSWER;
    if (/^[0-9]+(?:\.[0-9]+)?$/.test(s)) {
      var n = Number(s);
      return n === 3 ? ANSWER : String(n);
    }
    return s;
  }
  function isCorrect(raw) { return normalizeAnswer(raw) === ANSWER; }
  return { ANSWER: ANSWER, normalizeAnswer: normalizeAnswer, isCorrect: isCorrect };
});
