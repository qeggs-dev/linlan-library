import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const Z = require('../assets/js/zero-puzzle.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = p => readFileSync(path.join(root, p), 'utf8');

test('0 位读者出口：38、三十八、第 38 位、全角都归一为 38；其它一律不是', () => {
  for (const ok of ['38', ' 38 ', '３８', '三十八', '第38位', '第 38 位', '第三十八位', '38位', '第三十八位读者']) {
    assert.equal(Z.isCorrect(ok), true, ok);
    assert.equal(Z.normalizeAnswer(ok), '38', ok);
  }
  for (const no of ['', '37', '39', '0', '四十二', '第 0 位', '三十七位', '三十九']) {
    assert.equal(Z.isCorrect(no), false, no);
  }
  assert.equal(Z.ANSWER, 38);
});

test('0 位读者谜题：四张新图都存在；装订室 / 留灯处的数量与正文一致', () => {
  for (const f of ['zero-seat.jpg', 'zero-binding.jpg', 'zero-light.jpg', 'zero-zero.jpg']) {
    assert.ok(existsSync(path.join(root, 'planes/img', f)), f);
  }
  const bind = read('planes/zero-bind.html');
  assert.match(bind, /灯下四册/);
  assert.match(bind, /四册/);
  assert.match(bind, /共九页/);
  assert.match(bind, /封皮无字，不算读者；余下每页，是一位/);
  assert.ok(bind.includes('alt="') && bind.includes('四本'));
  const light = read('planes/zero-light.html');
  assert.match(light, /亮着的：五盏/);
  assert.match(light, /已装订的册不点灯/);
  assert.match(light, /一人一盏/);
  assert.ok(light.includes('五盏玻璃罩小灯'));
});

test('0 位读者谜题：空椅间与归零处的关键线索存在，所有子页不泄答案', () => {
  const seat = read('planes/zero-seat.html');
  assert.match(seat, /0 号椅不挂灯、不入册/);
  assert.match(seat, /正在读这句话的人/);
  const zero = read('planes/zero-zero.html');
  assert.match(zero, /名字归零，页仍是那一位，灯仍是那一位/);
  assert.match(zero, /原字数不作数/);
  for (const name of ['zero.html', 'zero-seat.html', 'zero-bind.html', 'zero-light.html', 'zero-zero.html']) {
    const html = read('planes/' + name);
    const noScript = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
    assert.ok(!/38|三十八/.test(noScript), name + ' 不应在解前正文出现答案');
  }
});

test('0 位读者：结局只在解对后现身，不再跳对页馆；三个子页邀请仍走刷新属性', () => {
  const zero = read('planes/zero.html');
  assert.ok(!zero.includes('data-next-world'), '零位是独立小故事，不再有跨位面下一站');
  const gateStart = zero.indexOf('id="zeroGate"');
  assert.ok(gateStart > 0);
  assert.ok(zero.indexOf('id="zeroDoor"') > gateStart, 'zeroDoor 在 zeroGate 里');
  assert.ok(zero.includes('您不是第 0 位。') && zero.includes('可您已经把自己数过了。'));
  assert.ok(!zero.includes('您的位置在对面'));
  assert.ok(/id="zeroGate"[^>]*hidden/.test(zero));
  for (const room of ['seat', 'bind', 'zero']) {
    assert.ok(zero.includes('data-inplane-world="zero-' + room + '"'), room);
  }
  assert.ok(zero.includes('id="zeroGate"') && zero.includes('id="gateAnswer"') && zero.includes('id="gateOut"'));
  assert.ok(/id="gateAnswer"[^>]*type="number"/.test(zero), '0 位读者放行口用数字输入框');
  assert.ok(!/id="gateAnswer"[^>]*type="text"/.test(zero), '不再用自由文本');
  // 旧版：七次登记就直接给出对页邀请
  assert.ok(!zero.includes('zd.hidden = false'));
  // 子页只回 0 位读者，不冒充位面返回主页
  for (const name of ['zero-seat.html', 'zero-bind.html', 'zero-light.html', 'zero-zero.html']) {
    const h = read('planes/' + name);
    assert.ok(h.includes('data-room-back') && h.includes('href="zero.html"'));
    assert.ok(!h.includes('linlan-returned'));
    assert.ok(h.includes('zero-room.js') && h.includes('zero-room.css'));
  }
  const bind = read('planes/zero-bind.html');
  assert.ok(bind.includes('data-next-world="zero-light"'));
  const shell = read('index.html');
  for (const id of ['zero-seat', 'zero-bind', 'zero-light', 'zero-zero']) assert.ok(shell.includes("'" + id + "'"), id);
});
