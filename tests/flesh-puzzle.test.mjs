import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import vm from 'node:vm';

const require = createRequire(import.meta.url);
const F = require('../assets/js/flesh-puzzle.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = p => readFileSync(path.join(root, p), 'utf8');
const HTML = read('planes/flesh.html');
const BODY_MARKUP = HTML.slice(0, HTML.indexOf('<script'));
const NO_SCRIPT_STYLE = HTML.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
const INLINE_SCRIPT = (() => {
  const matches = [...HTML.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)];
  assert.ok(matches.length >= 1, 'flesh.html 应含内联脚本');
  return matches[matches.length - 1][1];
})();

test('食书层谜题逻辑：ANSWER=11；空白、全角与画字归一，只有 11 算对', () => {
  assert.equal(F.ANSWER, '11');
  for (const ok of ['11', ' 11 ', '　１１　', '11画', '十一', '十一画', '011', 11]) {
    assert.equal(F.isCorrect(ok), true, String(ok));
    assert.equal(F.normalizeAnswer(ok), '11', String(ok));
  }
  for (const no of ['', ' ', null, undefined, '10', '12', '111', '112', '1', '11.5', '111 画', '一十一', '十二', 'ABC', '11a']) {
    assert.equal(F.isCorrect(no), false, String(no));
  }
  assert.equal(F.normalizeAnswer(' １２ '), '12');
});

test('flesh-puzzle UMD 在浏览器全局挂到 LINLAN_FLESH', () => {
  const sandbox = {};
  vm.runInNewContext(read('assets/js/flesh-puzzle.js'), sandbox);
  assert.ok(sandbox.LINLAN_FLESH, '应挂到 globalThis.LINLAN_FLESH');
  assert.equal(sandbox.LINLAN_FLESH.ANSWER, '11');
  assert.equal(sandbox.LINLAN_FLESH.isCorrect('１１'), true);
  assert.equal(sandbox.LINLAN_FLESH.isCorrect('12'), false);
});

const hiddenInHtml = id => {
  const tag = BODY_MARKUP.match(new RegExp('<[^>]*\\bid="' + id + '"[^>]*>'));
  assert.ok(tag, '缺少 id=' + id);
  return /\shidden(?:\s|>)/.test(tag[0]);
};

test('食书层 HTML：数字门、题面、必需 id 与默认 hidden', () => {
  assert.ok(hiddenInHtml('fleshGate'), '#fleshGate 默认 hidden');
  assert.match(BODY_MARKUP, /id="fleshGateTitle">第一口，几画？<\/h2>/);
  const inputTag = BODY_MARKUP.match(/<input[^>]*id="fleshGateAnswer"[^>]*>/)[0];
  for (const attr of ['type="number"', 'inputmode="numeric"', 'min="0"', 'max="999"', 'step="1"', 'placeholder="画数"', 'aria-describedby="fleshGateOut"']) {
    assert.ok(inputTag.includes(attr), 'input 应有 ' + attr);
  }
  assert.ok(!inputTag.includes('type="text"'), '不用自由文本输入框');
  assert.ok(!/<select\b|<textarea\b|type="radio"|type="checkbox"/.test(BODY_MARKUP), '不设选项 / 下拉 / 自由文本');
  const outTag = BODY_MARKUP.match(/<p[^>]*id="fleshGateOut"[^>]*>/)[0];
  assert.ok(outTag.includes('aria-live="polite"') && outTag.includes('role="status"'));
  assert.match(BODY_MARKUP, /<p[^>]*id="fleshGateOut"[^>]*>\s*<\/p>/, '解前 #fleshGateOut 为空，不预放答案');
  const gateAt = BODY_MARKUP.indexOf('id="fleshGate"');
  const formAt = BODY_MARKUP.indexOf('id="fleshGateForm"');
  const answerAt = BODY_MARKUP.indexOf('id="fleshGateAnswer"');
  const doorAt = BODY_MARKUP.indexOf('id="fleshDoor"');
  assert.ok(gateAt > 0 && gateAt < formAt && formAt < answerAt && answerAt < doorAt, '门 → 表单 → 输入 → 结局顺序');
  assert.ok(BODY_MARKUP.indexOf('id="fleshGateOut"') < doorAt, '结局在反馈之后');
  assert.ok(hiddenInHtml('fleshDoor'), '#fleshDoor 默认 hidden');
  assert.ok(!HTML.includes('data-next-world'), '食书层是独立小故事：全文无 data-next-world');
  assert.ok(!HTML.includes('「回」字之外，还有一页'), '旧跨位面邀请文案不再用');
  assert.ok(BODY_MARKUP.includes('id="fleshDoor"') && /它把「回」留给您/.test(BODY_MARKUP) && BODY_MARKUP.includes('想让您自己回去'));
  assert.ok(hiddenInHtml('climbBack'), '#climbBack 解前 hidden');
  assert.ok(hiddenInHtml('fleshBack'), '#fleshBack 解前 hidden');
  const backTag = BODY_MARKUP.match(/<a[^>]*id="fleshBack"[^>]*>/)[0];
  assert.ok(backTag.includes('class="backlink"') && backTag.includes('data-return') && backTag.includes('href="../home.html"'));
  assert.match(HTML, /\[hidden\]\s*\{\s*display\s*:\s*none\s*!important/);
  assert.ok(HTML.includes('<script src="../assets/js/flesh-puzzle.js"></script>'), '加载纯逻辑模块');
});

test('四个同篇邀请：class、hidden、data-inplane-world 与地点 + 再翻一次', () => {
  const invites = [
    ['biteInvite', 'flesh-bite', '咬痕廊'],
    ['panInvite', 'flesh-pan', '反刍盆'],
    ['tubeInvite', 'flesh-tube', '听胃管'],
    ['sewInvite', 'flesh-sew', '缝字台'],
  ];
  for (const [id, view, place] of invites) {
    const tag = BODY_MARKUP.match(new RegExp('<p[^>]*id="' + id + '"[^>]*>'))[0];
    assert.ok(tag.includes('class="flesh-invite"'), id + ' class');
    assert.ok(tag.includes('data-inplane-world="' + view + '"'), id + ' → ' + view);
    assert.ok(/\shidden(?:\s|>)/.test(tag), id + ' 默认 hidden');
    const text = BODY_MARKUP.match(new RegExp('id="' + id + '"[^>]*>([\\s\\S]*?)<\\/p>'))[1].replace(/<[^>]+>/g, '');
    assert.ok(text.includes(place), id + ' 写清地点 ' + place);
    assert.ok(text.includes('把这一页再翻一次'), id + ' 写清再翻一次');
  }
});

test('解前正文不泄答案；原 7 页书文与末页「回」仍在', () => {
  const visiblePreSolve = NO_SCRIPT_STYLE.replace(/<[^>]+>/g, ' ');
  assert.ok(!/啃|十一|11/.test(visiblePreSolve), '解前正文不能出现答案字 / 数字或中间量');
  assert.ok(!visiblePreSolve.includes('11 画') && !visiblePreSolve.includes('八加三'));
  const pages = [
    ['纸是温的。字迹有点湿。您以为那是墨水。', '——尝起来像刚写好的。'],
    ['书脊上有一条脉搏。和您的一模一样。', '——它数了您半分钟。'],
    ['不要往后翻。', '——这一行是刚刚才出现的。'],
    ['您翻页的右手食指被书页含住了。它没有用力。它在尝。', '——您的左手还可以翻。它知道。'],
    ['这一页写着您小时候的名字。您从没告诉过任何人。', '——别问它怎么知道。'],
    ['它开始读您了。从最后一页往前读。', '——它读得很慢。它有耐心。'],
    ['「回」这个字还在。它还没有被嚼碎。', '——往回爬。趁它还在嚼别的。'],
  ];
  for (const [text, small] of pages) {
    assert.ok(INLINE_SCRIPT.includes("text:'" + text + "'"), '原页文：' + text);
    assert.ok(INLINE_SCRIPT.includes("small:'" + small + "'"), '原页注：' + small);
  }
  assert.ok(INLINE_SCRIPT.includes("'它还在嚼。'"), '错答句');
  assert.ok(INLINE_SCRIPT.includes("'十一画。它第一口咽下的，是「啃」。'"), '成功句');
  assert.ok(INLINE_SCRIPT.includes('linlan-flesh-awake') && INLINE_SCRIPT.includes('linlan-flesh-solved'), '两个状态键');
  assert.ok(INLINE_SCRIPT.includes("store.set('linlan-flesh-awake', '1')"));
  assert.ok(INLINE_SCRIPT.includes("store.set('linlan-flesh-solved', '1')"));
  assert.ok(INLINE_SCRIPT.includes('data-leaving') && INLINE_SCRIPT.includes("setItem('linlan-returned', '1')") && INLINE_SCRIPT.includes("removeItem('linlan-rift')"));
});

function classListOf() {
  const set = new Set();
  return {
    add: c => set.add(c),
    remove: c => set.delete(c),
    toggle: (c, on) => { if (on === undefined ? !set.has(c) : on) set.add(c); else set.delete(c); return set.has(c); },
    contains: c => set.has(c),
  };
}

function makeElement(id) {
  let text = '';
  const attrs = {};
  const listeners = new Map();
  return {
    id,
    hidden: id === 'body' || id === 'small' ? false : hiddenInHtml(id),
    disabled: false,
    value: '',
    children: [],
    classList: classListOf(),
    addEventListener(type, fn) { if (!listeners.has(type)) listeners.set(type, []); listeners.get(type).push(fn); },
    emit(type, ev = {}) { for (const fn of listeners.get(type) || []) fn(ev); },
    appendChild(child) { this.children.push(child); text += child.textContent; },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
    focus() {},
    get textContent() { return text; },
    set textContent(v) { text = String(v); this.children.length = 0; },
    get offsetWidth() { return 0; },
  };
}

function storageFor(data) {
  return {
    getItem(k) { return Object.prototype.hasOwnProperty.call(data, k) ? data[k] : null; },
    setItem(k, v) { data[k] = String(v); },
    removeItem(k) { delete data[k]; },
  };
}

function makeHarness(seed = {}) {
  const ids = ['pageNo', 'pageText', 'bookPage', 'nextPage', 'climbBack', 'afterword', 'fleshGate', 'fleshGateForm', 'fleshGateAnswer', 'fleshGateOut', 'fleshDoor', 'fleshBack', 'biteInvite', 'panInvite', 'tubeInvite', 'sewInvite'];
  const els = {};
  for (const id of ids) els[id] = makeElement(id);
  const body = makeElement('body');
  const localData = { ...(seed.local || {}) };
  const sessionData = { ...(seed.session || {}) };
  const document = {
    body,
    getElementById: id => els[id] || null,
    createElement: () => makeElement('small'),
    querySelectorAll(sel) {
      if (sel === '[data-return]') return [els.climbBack, els.fleshBack];
      if (sel === '.flesh-invite') return [els.biteInvite, els.panInvite, els.tubeInvite, els.sewInvite];
      return [];
    },
  };
  const window = { parent: null, addEventListener() {}, LINLAN_FLESH: F };
  window.parent = window;
  vm.runInNewContext(INLINE_SCRIPT, {
    window,
    document,
    localStorage: storageFor(localData),
    sessionStorage: storageFor(sessionData),
  }, { filename: 'flesh.html-inline.js' });
  const event = () => ({ defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } });
  return {
    els, body, localData, sessionData,
    click(id) { const ev = event(); els[id].emit('click', ev); return ev; },
    submit(value) { els.fleshGateAnswer.value = value; const ev = event(); els.fleshGateForm.emit('submit', ev); return ev; },
    clickReturn(id) { const ev = event(); els[id].emit('click', ev); return ev; },
  };
}

const INVITES = ['biteInvite', 'panInvite', 'tubeInvite', 'sewInvite'];
const SUCCESS = '十一画。它第一口咽下的，是「啃」。';

test('食书层行为：7 次翻页才 awake；错答/空答只回「它还在嚼。」且仍锁；刷新保留可重答', () => {
  const first = makeHarness();
  assert.equal(first.els.nextPage.hidden, false);
  assert.equal(first.els.fleshGate.hidden, true);
  assert.ok(INVITES.every(id => first.els[id].hidden));
  assert.equal(first.els.fleshDoor.hidden, true);
  assert.equal(first.els.climbBack.hidden, true);
  assert.equal(first.els.fleshBack.hidden, true);
  for (let k = 0; k < 6; k++) first.click('nextPage');
  assert.match(first.els.pageNo.textContent, /第 6 页/);
  assert.equal(first.els.fleshGate.hidden, true);
  assert.equal(first.localData['linlan-flesh-awake'], undefined);
  first.click('nextPage');
  assert.match(first.els.pageNo.textContent, /第 7 页/);
  assert.match(first.els.pageText.textContent, /「回」这个字还在。它还没有被嚼碎。/);
  assert.match(first.els.pageText.textContent, /——往回爬/);
  assert.equal(first.localData['linlan-flesh-awake'], '1');
  assert.equal(first.localData['linlan-flesh-solved'], undefined);
  assert.equal(first.els.fleshGate.hidden, false);
  assert.ok(INVITES.every(id => first.els[id].hidden === false));
  assert.equal(first.els.nextPage.hidden, true);
  assert.equal(first.els.fleshDoor.hidden, true);
  assert.equal(first.els.climbBack.hidden, true);
  assert.equal(first.els.fleshBack.hidden, true);
  assert.equal(first.els.fleshGateOut.textContent, '');
  for (const bad of ['12', '10', '37', '']) {
    first.submit(bad);
    assert.equal(first.els.fleshGateOut.textContent, '它还在嚼。', '错答/空答 ' + JSON.stringify(bad));
    assert.equal(first.els.fleshGateForm.hidden, false, '仍可重试');
    assert.equal(first.localData['linlan-flesh-solved'], undefined);
    assert.equal(first.els.fleshDoor.hidden, true);
    assert.equal(first.els.climbBack.hidden, true);
    assert.equal(first.els.fleshBack.hidden, true);
  }
  const locked = first.clickReturn('fleshBack');
  assert.equal(locked.defaultPrevented, true, '解前回馆链接仍锁');
  assert.equal(first.body.getAttribute('data-leaving'), null);

  const second = makeHarness({ local: { ...first.localData } });
  assert.match(second.els.pageNo.textContent, /第 7 页/);
  assert.match(second.els.pageText.textContent, /「回」这个字还在。它还没有被嚼碎。/);
  assert.equal(second.els.nextPage.hidden, true);
  assert.equal(second.els.fleshGate.hidden, false);
  assert.ok(INVITES.every(id => second.els[id].hidden === false));
  assert.equal(second.els.fleshGateForm.hidden, false);
  assert.equal(second.els.fleshGateOut.textContent, '');
  assert.equal(second.els.fleshDoor.hidden, true);
  assert.equal(second.els.climbBack.hidden, true);
  assert.equal(second.els.fleshBack.hidden, true);
  assert.equal(second.body.classList.contains('fully-read'), true);
});

test('食书层行为：答对 11 → 成功句 / form 收起 / 邀请隐藏 / 结局与两回馆链接解锁 / solved 持久', () => {
  const awake = makeHarness({ local: { 'linlan-flesh-awake': '1' } });
  awake.sessionData['linlan-rift'] = 'flesh-sew';
  awake.submit('11');
  assert.equal(awake.els.fleshGateOut.textContent, SUCCESS);
  assert.equal(awake.els.fleshGateForm.hidden, true);
  assert.ok(INVITES.every(id => awake.els[id].hidden === true));
  assert.equal(awake.localData['linlan-flesh-solved'], '1');
  assert.equal(awake.els.fleshDoor.hidden, false);
  assert.equal(awake.els.climbBack.hidden, false);
  assert.equal(awake.els.fleshBack.hidden, false);
  assert.equal(awake.body.classList.contains('solved'), true);
  assert.equal(awake.els.fleshGateOut.classList.contains('is-right'), true);
  assert.equal(awake.sessionData['linlan-rift'], undefined, '解对后不再留着已邀请的子页上膛值');
  awake.sessionData['linlan-rift'] = 'flesh';
  const back = awake.clickReturn('fleshBack');
  assert.equal(back.defaultPrevented, false);
  assert.equal(awake.body.getAttribute('data-leaving'), '1');
  assert.equal(awake.sessionData['linlan-returned'], '1');
  assert.equal(awake.sessionData['linlan-rift'], undefined);
  const climb = awake.clickReturn('climbBack');
  assert.equal(climb.defaultPrevented, false, 'climbBack 同样解锁');

  const solvedReload = makeHarness({ local: { ...awake.localData } });
  assert.match(solvedReload.els.pageNo.textContent, /第 7 页/);
  assert.equal(solvedReload.els.fleshGate.hidden, false);
  assert.equal(solvedReload.els.fleshGateOut.textContent, SUCCESS);
  assert.equal(solvedReload.els.fleshGateForm.hidden, true);
  assert.ok(INVITES.every(id => solvedReload.els[id].hidden === true));
  assert.equal(solvedReload.els.fleshDoor.hidden, false);
  assert.equal(solvedReload.els.climbBack.hidden, false);
  assert.equal(solvedReload.els.fleshBack.hidden, false);
  assert.equal(solvedReload.els.nextPage.hidden, true);
  assert.equal(solvedReload.body.classList.contains('solved'), true);
  assert.equal(solvedReload.els.fleshGateOut.classList.contains('is-right'), true);
  solvedReload.submit('10');
  assert.equal(solvedReload.els.fleshGateOut.textContent, SUCCESS, '解后忽略再次提交');
});
