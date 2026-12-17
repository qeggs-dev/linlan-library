/* 对页馆的子页：报告当前 view、处理回对页馆，不把回程当成从馆外回主页。 */
(function () {
  'use strict';
  function postView() {
    try {
      if (window.parent !== window) {
        window.parent.postMessage({ type: 'linlan-view', view: 'mirror-' + document.body.getAttribute('data-mirror-room') }, '*');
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
  var links = document.querySelectorAll('[data-mirror-back]');
  for (var i = 0; i < links.length; i++) links[i].addEventListener('click', leave);
})();
