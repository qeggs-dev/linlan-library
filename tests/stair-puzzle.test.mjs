import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const Z = require('../assets/js/stair-puzzle.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = p => readFileSync(path.join(root, p), 'utf8');

test('夹层出口改为数字题：唯一答案 35，容错全角/三十五/秒字，其它数不算', () => {
  for (const ok of ['35', ' 35 ', '３５', '35秒', '三十五', '三十五秒']) {
    assert.equal(Z.isCorrect(ok), true, ok);
    assert.equal(Z.normalizeAnswer(ok), '35', ok);
  }
  for (const no of ['', '34', '36', '37', '72', '10', '0', '左手边', '右手边', '三十五点五']) {
    assert.equal(Z.isCorrect(no), false, no);
  }
  assert.equal(Z.ANSWER, '35');
});

test('夹层谜题：四张新子图存在，四个子页的线索与 alt 都在', () => {
  for (const f of ['stair-landing.jpg', 'stair-lamp.jpg', 'stair-hand.jpg', 'stair-gauge.jpg']) {
    assert.ok(existsSync(path.join(root, 'planes/img', f)), f);
  }
  const landing = read('planes/stair-landing.html');
  assert.match(landing, /由 24 级向下到门，共四跑/);
  assert.match(landing, /门的锁只认一个数：到门前，左手扶栏的秒数/);
  assert.ok(!landing.includes('门只开在最后扶栏'));
  assert.ok(landing.includes('alt="') && landing.includes('四道划痕'));
  const lamp = read('planes/stair-lamp.html');
  assert.match(lamp, /每 7 秒眨一次；起步时，它刚眨过/);
  assert.match(lamp, /恰好 1 秒；中途不停/);
  const hand = read('planes/stair-hand.html');
  assert.match(hand, /起步时，右手扶栏/);
  assert.match(hand, /此后每眨一次灯，扶手换到另一只手/);
  const gauge = read('planes/stair-gauge.html');
  assert.match(gauge, /向下的每一跑，仍是十八级/);
  assert.match(gauge, /十七级，加转角那一级/);
  assert.match(gauge, /末级，即下一平台/);
});

test('夹层：解前不泄答案；数字门在 gate 里；不再跳食书层；回馆链接隐藏；四邀请走 data-inplane-world', () => {
  const stair = read('planes/stair.html');
  for (const name of ['stair.html', 'stair-landing.html', 'stair-lamp.html', 'stair-hand.html', 'stair-gauge.html']) {
    const html = read('planes/' + name);
    const noScript = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
    assert.ok(!/35|三十五/.test(noScript), name + ' 解前正文不应出现答案');
  }
  const gate = stair.indexOf('id="stairGate"');
  assert.ok(gate > 0 && /id="stairGate"[^>]*hidden/.test(stair));
  assert.ok(!stair.includes('data-next-world'), '夹层是独立小故事，不再跨去食书层');
  assert.ok(stair.indexOf('id="stairDoor"') > gate);
  assert.ok(stair.includes('后面仍是一段下行的楼梯') && stair.includes('它不通向别处。'));
  assert.ok(/id="stairDoor"[^>]*hidden/.test(stair));
  assert.ok(/id="stairBack"[^>]*hidden/.test(stair));
  assert.ok(/id="stairGateAnswer"[^>]*type="number"/.test(stair), '夹层用数字输入框');
  assert.ok(!/id="stairGateAnswer"[^>]*type="text"/.test(stair), '不用自由文本');
  assert.ok(!stair.includes('data-stair-choice') && !stair.includes('<select'), '不用选项/下拉');
  for (const [id, view] of [['gaugeInvite','stair-gauge'], ['landingInvite','stair-landing'], ['lampInvite','stair-lamp'], ['handInvite','stair-hand']]) {
    assert.ok(stair.includes('id="' + id + '"') && stair.includes('data-inplane-world="' + view + '"'), id + '→' + view);
  }
  assert.ok(!stair.includes('if (door) door.hidden = false'));
  assert.ok(stair.includes('stair-puzzle.js'));
  for (const name of ['stair-landing.html', 'stair-lamp.html', 'stair-hand.html', 'stair-gauge.html']) {
    const h = read('planes/' + name);
    assert.ok(h.includes('data-stair-back') && h.includes('href="stair.html"'));
    assert.ok(!h.includes('linlan-returned'));
    assert.ok(h.includes('stair-room.css') && h.includes('stair-room.js'));
  }
  const shell = read('index.html');
  for (const id of ['stair-landing', 'stair-lamp', 'stair-hand', 'stair-gauge']) assert.ok(shell.includes("'" + id + "'"), id);
});
