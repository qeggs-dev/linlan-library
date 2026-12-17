/* 总机两个子页：报告当前 view、回总机；回馆等于挂断，随时可走。 */
(function () {
  'use strict';
  function postView() {
    try {
      if (window.parent !== window) {
        window.parent.postMessage({ type: 'linlan-view', view: 'echo-' + document.body.getAttribute('data-echo-room') }, '*');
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
  var backs = document.querySelectorAll('[data-echo-back]');
  for (var i = 0; i < backs.length; i++) backs[i].addEventListener('click', leave);
  var returns = document.querySelectorAll('[data-return]');
  for (var j = 0; j < returns.length; j++) returns[j].addEventListener('click', function () {
    leave();
    try { sessionStorage.setItem('linlan-returned', '1'); sessionStorage.removeItem('linlan-echo-called'); } catch (e2) {}
  });
})();
