/* 食书层的门：第一口咽下的字，一共几画。纯逻辑，供单测。 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LINLAN_FLESH = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var ANSWER = '11';
  function normalizeAnswer(raw) {
    var s = raw == null ? '' : String(raw);
    try { s = s.normalize('NFKC'); } catch (e) {}
    s = s.replace(/[\s\u200b\ufeff]+/g, '').replace(/[，,。.、！!？?]/g, '');
    s = s.replace(/画$/, '');
    if (s === '十一') return '11';
    if (/^[+]?[0-9]+(?:\.[0-9]+)?$/.test(s)) return String(Number(s));
    return s;
  }
  function isCorrect(raw) { return normalizeAnswer(raw) === ANSWER; }
  return { ANSWER: ANSWER, normalizeAnswer: normalizeAnswer, isCorrect: isCorrect };
});
