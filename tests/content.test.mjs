import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';

const require = createRequire(import.meta.url);
const C = require('../assets/js/content.js');
const core = require('../assets/js/core.js');

test('五版齐全，版次 1–5，刊头字按版次为 听/班/请/铃/值', () => {
  assert.equal(C.editions.length, 5);
  assert.deepEqual(C.editions.map(e => e.no), [1, 2, 3, 4, 5]);
  assert.deepEqual(C.editions.map(e => e.mark), ['听', '班', '请', '铃', '值']);
  for (const e of C.editions) {
    assert.equal(e.lead.first, e.mark);
    assert.equal((e.lead.first + e.lead.rest).charAt(0), e.mark);
    assert.equal(String(e.lead.first).length, 1);
  }
});

test('第 4 版以铃字开头，且写明唱名数字对应与值班铃规则', () => {
  const e4 = C.editions[3];
  assert.equal(e4.lead.first + e4.lead.rest, '铃声调整通知');
  const all = e4.lead.body.join(' ') + ' ' + e4.notices.map(n => n.title + n.body).join(' ');
  for (const s of ['do', 're', 'mi', 'fa', 'sol', '21:00', '值班铃', '短响', '长响', '点', '划']) assert.ok(all.includes(s), s);
  assert.equal(all.includes('共四组'), false);
});

test('闭馆音乐 3-1-5-2-4 → 请听值班铃', () => {
  assert.deepEqual(C.order, [3, 1, 5, 2, 4]);
  assert.equal(CorePhrase(), '请听值班铃');
  assert.equal(CorePhrase(), C.phrase);
  function CorePhrase() { return core.phraseFromEditions(C.editions, C.order); }
  assert.deepEqual(C.closingNotes, ['mi', 'do', 'sol', 're', 'fa']);
  const map = { do: 1, re: 2, mi: 3, fa: 4, sol: 5 };
  assert.deepEqual(C.closingNotes.map(n => map[n]), C.order);
});

test('取书码 2741；摩斯表数字互不相同，编码解码可逆', () => {
  assert.equal(C.code, '2741');
  assert.notEqual(C.code, '1958');
  assert.equal(Object.keys(C.morseDigits).length, 10);
  const codes = Object.values(C.morseDigits);
  assert.equal(new Set(codes).size, 10);
  const groups = core.toMorse(C.code, C.morseDigits);
  assert.deepEqual(groups, ['..---', '--...', '....-', '.----']);
  assert.equal(core.decodeMorse(groups, C.morseDigits), '2741');
  for (const [d, m] of Object.entries(C.morseDigits)) assert.equal(m.length, 5, d);
});

test('checkCode 接受全角数字、拒绝旧码 1958 与错长', () => {
  assert.equal(core.checkCode('2741', C.code), true);
  assert.equal(core.checkCode('２７４１', C.code), true);
  assert.equal(core.checkCode(' 2741 ', C.code), true);
  assert.equal(core.checkCode('1958', C.code), false);
  assert.equal(core.checkCode('0274', C.code), false);
  assert.equal(core.checkCode('274', C.code), false);
});

test('版面轮换：顺序循环，也支持 ?v= 强制', () => {
  assert.equal(core.nextEdition(0), 1);
  assert.equal(core.nextEdition(1), 2);
  assert.equal(core.nextEdition(5), 1);
  assert.equal(core.pickEdition('', 4), 5);
  assert.equal(core.pickEdition('?v=3', 4), 3);
  assert.equal(core.pickEdition('?v=99', 4), 5);
  assert.equal(core.parseEditionParam('?v=2'), 2);
  assert.equal(core.parseEditionParam('?x=1'), null);
});

test('五版各不相同：头条、书单、值班日志、提问句均有差异', () => {
  const signatures = C.editions.map(e => JSON.stringify([e.heroTitle, e.lead.first + e.lead.rest, e.books.map(b => b.title), e.dutyLog.lines]));
  assert.equal(new Set(signatures).size, 5);
  assert.equal(new Set(C.editions.map(e => e.dutyLog.label)).size, 5);
  assert.equal(new Set(C.editions.flatMap(e => e.books.map(b => b.title))).size, 15);
  for (const e of C.editions) {
    assert.equal(e.notices.length, 4);
    assert.equal(e.books.length, 3);
    assert.ok(e.dutyLog.lines.length >= 6);
    assert.ok(e.heroTitle.length > 0 && e.heroSub.length > 0);
    assert.ok(e.lead.body.length >= 2);
  }
});

test('「被无视」：四项统计都是 0；问答不再替读者数版次与声讯', () => {
  assert.deepEqual(C.stats.map(s => s.value), ['0', '0', '0', '0']);
  const qa = C.faqs.map(x => x.q + x.a).join(' ');
  assert.equal(qa.includes('五个版次'), false);
  assert.equal(qa.includes('五声'), false);
  assert.equal(qa.includes('闭馆音乐'), false);
  assert.ok(qa.includes('不统计'));
  assert.ok(C.statsNote.join(' ').includes('不再统计到馆读者'));
});

test('谜题答案 2741 不出现在解锁前的任何可见内容/检索索引里', () => {
  const visible = JSON.stringify({
    editions: C.editions, stats: C.stats, statsNote: C.statsNote, hours: C.hours,
    rules: C.rules, faqs: C.faqs, hours: C.hours, code: 'x'.repeat(4)
  });
  assert.equal(visible.includes('2741'), false);
  const index = core.buildSearchIndex(C, C.editions[0]);
  assert.equal(JSON.stringify(index).includes('2741'), false);
  // 提示抽屉已拆除：内容里不再保留 hint 数据。
  assert.equal(C.hints, undefined);
  // 00:00 那句是刷新邀请，不是常驻提示条。
  assert.ok(C.hours[4].line.includes('另一个世界，零点见'));
  assert.equal(C.faqs.length, 8);
  assert.equal(C.ruleExcerptCount, 4);
  assert.equal(C.rules.length, 12);
  assert.deepEqual(C.ending.coda, ['附　则', '一、本须知不针对任何特定读者。', '二、本馆不会记得您来过。']);
});

test('检索：可搜到本版馆藏/公告/问答，空词返回空', () => {
  const index = core.buildSearchIndex(C, C.editions[0]);
  assert.equal(core.searchIndex(index, '').length, 0);
  assert.ok(core.searchIndex(index, '临岚风物志').some(r => r.kind === '馆藏' && r.title.includes('临岚风物志')));
  assert.ok(core.searchIndex(index, '满意度').some(r => r.kind === '公告'));
  assert.ok(core.searchIndex(index, '闭馆音乐').some(r => r.title === '闭馆音乐'));
  assert.equal(core.searchIndex(index, '不存在的检索词xyz').length, 0);
  // 当前版第 2 版的馆藏不出现在第 1 版索引
  assert.equal(core.searchIndex(index, '陈默').length, 0);
});

test('各版头条拼起来可读；全称行包含标题', () => {
  for (const e of C.editions) {
    const title = e.lead.first + e.lead.rest;
    assert.ok(title.length >= 6);
    assert.ok(title.startsWith(e.mark));
  }
  assert.equal(C.editions[1].lead.first + C.editions[1].lead.rest, '班车发车时间调整通知');
  assert.equal(C.editions[2].lead.first + C.editions[2].lead.rest, '请配合本馆夜间消杀作业');
  assert.ok((C.editions[4].lead.first + C.editions[4].lead.rest).startsWith('值班安排表（12 月 14 日—12 月 20 日）'));
});

test('v3 视觉文案：主页不再声明自己有多少内容，也不再有提示/悬浮窗', () => {
  const html = readFileSync(new URL('../home.html', import.meta.url), 'utf8');
  for (const bad of ['共 5 版', '共5版', '五个版次', '提示抽屉', 'id="hintList"', 'id="riftHint"', 'id="traceToast"', 'class="sound-dock"', 'id="soundHint"', 'id="progressBar"']) {
    assert.equal(html.includes(bad), false, bad);
  }
  for (const good of ['class="anomaly-note"', 'id="tracePanel"', 'class="puzzle-whisper"', 'class="editorial-whisper"', 'topline-sound', 'id="soundToggle"']) {
    assert.ok(html.includes(good), good);
  }
  assert.ok(html.includes('我在对面等您'));
  assert.equal(C.hints, undefined);
});

test('v3 外壳：index 是 iframe，引用 home 与五个位面，刷新不换地址栏', () => {
  const shell = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  assert.ok(shell.includes('id="siteFrame"'));
  assert.ok(shell.includes('home.html'));
  for (const v of ['zero', 'flesh', 'mirror', 'echo', 'stair']) assert.ok(shell.includes('planes/' + v + '.html'));
  assert.ok(shell.includes('linlan-view'));
  assert.ok(shell.includes('linlan-rift'));
  assert.ok(!shell.includes('2741'));
});
