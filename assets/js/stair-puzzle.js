/* 夹层的出口答案：一道数字题，唯一答案 35（秒）。纯逻辑，供单测。 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.LINLAN_STAIR = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var ANSWER = '35';
  function normalizeAnswer(raw) {
    var s = raw == null ? '' : String(raw);
    try { s = s.normalize('NFKC'); } catch (e) {}
    s = s.trim().replace(/\s+/g, '').replace(/[秒sS]$/, '').replace(/[，,。.、！!？?]/g, '');
    if (s === '三十五') return '35';
    return s;
  }
  function isCorrect(raw) { return normalizeAnswer(raw) === ANSWER; }
  return { ANSWER: ANSWER, normalizeAnswer: normalizeAnswer, isCorrect: isCorrect };
});
