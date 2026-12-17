/* 夹层的子页：报告当前 view、处理回楼梯，不把回程当成从馆外回主页。 */
(function () {
  'use strict';
  function postView() {
    try {
      if (window.parent !== window) {
        window.parent.postMessage({ type: 'linlan-view', view: 'stair-' + document.body.getAttribute('data-stair-room') }, '*');
        window.parent.postMessage({ type: 'linlan-title', title: document.title }, '*');
      }
    } catch (e) {}
  }
  function leave() {
    document.body.setAttribute('data-leaving', '1');
    try { sessionStorage.removeItem('linlan-rift'); } catch (e) {}
  }
  postView();
  window.addEventListener('pageshow', postView);
  var links = document.querySelectorAll('[data-stair-back]');
  for (var i = 0; i < links.length; i++) links[i].addEventListener('click', leave);
})();
