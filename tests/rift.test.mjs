import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const R = require('../assets/js/rift.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

test('五个位面：入口、主题、页面都存在', () => {
  assert.equal(R.RIFTS.length, 5);
  assert.deepEqual(R.RIFTS.map(r => r.id), ['zero', 'flesh', 'mirror', 'echo', 'stair']);
  assert.deepEqual(R.RIFTS.map(r => r.name), ['0 位读者', '食书层', '对页馆', '总机', '夹层']);
  for (const r of R.RIFTS) {
    assert.equal(R.getRift(r.id), r);
    assert.ok(existsSync(path.join(root, r.page)), r.page);
    const html = readFileSync(path.join(root, r.page), 'utf8');
    assert.ok(html.includes('data-plane="' + r.id + '"'));
    assert.ok(html.includes('data-return'), r.id + ' needs a way back');
  }
});

test('位置→位面：只有五个指定位置会开门（00:00 是索引 4）', () => {
  assert.equal(R.riftAtState({ hoursActive: 4 }), 'zero');
  assert.equal(R.riftAtState({ hoursActive: 3 }), null);
  assert.equal(R.riftAtState({ hoursActive: 5 }), null);
  assert.equal(R.riftAtState({ hoursActive: 0 }), null);
  assert.equal(R.riftAtState({ hoursActive: 0, inPuzzle: true }), 'flesh');
  assert.equal(R.riftAtState({ hoursActive: 4, inPuzzle: true }), 'flesh');
  assert.equal(R.riftAtState({ inEditorial: true, inPuzzle: true }), 'mirror');
  assert.equal(R.riftAtState({ inEditorial: true, hoursActive: 4 }), 'mirror');
  assert.equal(R.riftAtState({ inContact: true }), 'echo');
  assert.equal(R.riftAtState({ inStats: true }), 'stair');
  assert.equal(R.riftAtState({ inStats: true, hoursActive: 4 }), 'stair');
  assert.equal(R.riftAtState({ inContact: true, inStats: true }), 'echo');
  assert.equal(R.riftAtState({ inEditorial: true, inContact: true }), 'mirror');
  assert.equal(R.riftAtState({}), null);
});

test('阅览痕迹：seen 去重、只留 1–5、升序；heard 只留三种声讯', () => {
  assert.deepEqual(R.addSeen([3, 1, 3, 9, 0, '2'], 4), [1, 2, 3, 4]);
  assert.deepEqual(R.normalizeSeen(['5', 5, null, 6]), [5]);
  assert.deepEqual(R.addSeen([1, 2, 3, 4, 5], 2), [1, 2, 3, 4, 5]);
  assert.deepEqual(R.addHeard([], 'bell'), ['bell']);
  assert.deepEqual(R.addHeard(['bell', 'bell', 'nope'], 'closing'), ['bell', 'closing']);
  assert.deepEqual(R.normalizeHeard(['scale', 'closing', 'bell', 1]), ['scale', 'closing', 'bell']);
});

test('五版齐了才算完整；缺一版就不算', () => {
  assert.equal(R.isComplete({ seen: [1,2,3,4,5] }), true);
  assert.equal(R.isComplete({ seen: [1,2,3,4] }), false);
  assert.equal(R.isComplete({ seen: [1,2,3,4,5,5] }), true);
  assert.equal(R.isComplete({}), false);
});

test('抹除：优先抹掉一条版次首字，让线索失效；原数组不变', () => {
  const before = { seen: [1,2,3,4,5], heard: ['scale','closing','bell'] };
  const a = R.eraseFromTrace(before, 0);
  assert.deepEqual(a.trace.seen, [2,3,4,5]);
  assert.equal(a.erased.kind, 'seen');
  assert.equal(a.erased.value, 1);
  assert.match(a.erased.label, /第 1 版/);
  assert.deepEqual(a.trace.heard, before.heard);
  assert.deepEqual(before.seen, [1,2,3,4,5], 'input must not be mutated');

  const b = R.eraseFromTrace(before, 3);
  assert.equal(b.erased.value, 4);

  const c = R.eraseFromTrace(before, 77);
  assert.equal(c.erased.value, 3);

  // no seen left → erase one heard instead
  const d = R.eraseFromTrace({seen: [], heard: ['closing','bell']}, 1);
  assert.equal(d.erased.kind, 'heard');
  assert.equal(d.erased.value, 'bell');
  assert.deepEqual(d.trace.heard, ['closing']);

  const e = R.eraseFromTrace({seen: [], heard: []}, 0);
  assert.equal(e.erased, null);
});

test('主页面新结构：纪要与痕迹面板存在，取书码不会提前泄露', () => {
  const html = readFileSync(path.join(root, 'home.html'), 'utf8');
  for (const id of ['anomalyTitle', 'tracePanel', 'traceSeals', 'traceHeard', 'traceStatus', 'editorialSign']) {
    assert.ok(html.includes('id="' + id + '"'), id);
  }
  assert.ok(html.includes('anomaly-note'));
  const app = readFileSync(path.join(root, 'assets/js/app.js'), 'utf8');
  assert.ok(app.includes('id="hourStep') || app.includes('hourStep'), '运行时生成 hourStep4');
  assert.ok(!html.includes('2741'), '解锁前主页面不应出现 2741');
  assert.ok(html.includes('assets/js/rift.js'));
});

test('五个位面内容/主题各不相同，并共享回程约定', () => {
  const texts = R.RIFTS.map(r => readFileSync(path.join(root, r.page), 'utf8'));
  assert.equal(new Set(texts.map(t => t.match(/<title>([^<]+)/)[1])).size, 5);
  const words = ['0 位读者', '食书层', '对页馆', '总机', '夹层'];
  texts.forEach((t, i) => assert.ok(t.includes(words[i]), words[i]));
  for (const t of texts) {
    assert.ok(t.includes("linlan-returned"), '返回本馆要留下从位面回来的标记');
    assert.ok(t.includes('../home.html'));
    assert.ok(t.includes('plane-door.js'));
    assert.ok(!t.includes('data-next-world'), '主位面页不再有跨位面的下一站门');
  }
});

test('位面各自独立：拆掉跨位面下一站；仅保留零位内部子页的 zero-light 门；重入 reset 仍生效', () => {
  for (const r of R.RIFTS) {
    const html = readFileSync(path.join(root, r.page), 'utf8');
    assert.ok(!html.includes('data-next-world'), r.id + ' 不应再有跨位面门');
  }
  const zb = readFileSync(path.join(root, 'planes/zero-bind.html'), 'utf8');
  assert.ok(zb.includes('data-next-world="zero-light"'), '零位内部的装订室→留灯处仍然保留');
  for (const r of R.RIFTS) {
    const html = readFileSync(path.join(root, r.page), 'utf8');
    assert.ok(html.includes('home.html'), r.id + ' 以回主页作为结局');
    assert.ok(!html.includes('planes/mirror.html') && !html.includes('planes/flesh.html') && !html.includes('planes/echo.html') && !html.includes('planes/stair.html') && !html.includes('planes/zero.html') , r.id + ' 不再链接另一位面');
  }
  const home = readFileSync(path.join(root, 'home.html'), 'utf8');
  for (const a of ['#hourStep4', '#puzzle', '#editorial', '#stats', '#contact']) assert.ok(home.includes('href="' + a + '"'), '夜巡路线入口 ' + a);
  assert.ok(home.includes('id="night-route"') && home.includes('闭馆后的夜巡路线'));
  assert.deepEqual(R.getRift('zero').progressKeys, ['linlan-zero-awake', 'linlan-zero-named', 'linlan-zero-solved']);
  assert.deepEqual(R.getRift('stair').progressKeys, ['linlan-stair-awake', 'linlan-stair-solved']);
  assert.deepEqual(R.getRift('flesh').progressKeys, ['linlan-flesh-awake', 'linlan-flesh-solved']);
  assert.deepEqual(R.getRift('mirror').progressKeys, ['linlan-mirror-awake', 'linlan-mirror-solved']);
  assert.equal(R.getRift('echo').progressKeys, undefined);
  const shellHtml = readFileSync(path.join(root, 'index.html'), 'utf8');
  for (const id of ['flesh-bite','flesh-pan','flesh-tube','flesh-sew','mirror-seats','mirror-bind','mirror-proof','mirror-pupil']) assert.ok(shellHtml.includes("'" + id + "'"), 'shell VIEWS 缺 ' + id);
  assert.ok(shellHtml.includes('progressKeys') && shellHtml.includes('assets/js/rift.js'));
  const appjs = readFileSync(path.join(root, 'assets/js/app.js'), 'utf8');
  assert.ok(appjs.includes('riftTarget.progressKeys'));
  assert.ok(home.includes('我在听筒里等您') && home.includes('stats-whisper') && home.includes('contact-whisper'));
  const shell = readFileSync(path.join(root, 'index.html'), 'utf8');
  assert.ok(shell.includes('echo:') && shell.includes('stair:'));
});