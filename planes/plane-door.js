/* 位面里的「另一页」：一句话进入视野时，刷新就会翻过去。没有提示条也没有按钮。 */
(function () {
  'use strict';
  function pick() {
    if (document.body && document.body.getAttribute('data-leaving') === '1') return null;
    var doors = document.querySelectorAll('[data-next-world], [data-inplane-world]');
    var h = window.innerHeight || document.documentElement.clientHeight || 0;
    var best = null, bestD = Infinity;
    var top = h * 0.25, bottom = h * 0.75;
    for (var i = 0; i < doors.length; i++) {
      var el = doors[i];
      if (el.hidden) continue;
      var r = el.getBoundingClientRect();
      if (r.bottom <= top || r.top >= bottom) continue;
      var target = el.getAttribute('data-next-world') || el.getAttribute('data-inplane-world');
      if (!target) continue;
      var c = (Math.max(r.top, top) + Math.min(r.bottom, bottom)) / 2;
      var d = Math.abs(c - h / 2);
      if (d < bestD) { bestD = d; best = target; }
    }
    return best;
  }
  function update() {
    var active = pick();
    try {
      if (active) sessionStorage.setItem('linlan-rift', active);
      else sessionStorage.removeItem('linlan-rift');
    } catch (e) {}
  }
  window.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update);
  window.setInterval(update, 350);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', update); else update();
})();
