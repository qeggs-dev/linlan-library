import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = p => readFileSync(path.join(root, p), 'utf8');

test('总机主线：扩为二十句详细对白，完成后仍可挂断，无逃出题、无跨位面门', () => {
  const echo = read('planes/echo.html');
  const m = echo.match(/var lines = \[([\s\S]*?)\n  \];/);
  assert.ok(m, 'lines array exists');
  const pairs = [...m[1].matchAll(/\['(听筒|对方|您)'/g)].length;
  assert.equal(pairs, 20);
  for (const s of ['1998 年，最后一个值班员离开总机室', '有人数着一把不挂灯的空椅子', '食书层只剩最后一个字没咽下去', '本馆不记录您。不记录，不等于没有人听见。', '现在，换您听我说。']) assert.ok(echo.includes(s), s);
  assert.ok(!echo.includes('data-next-world'), '不再有跨位面下一站');
  assert.ok(!echo.includes('<input') && !echo.includes('<form') && !echo.includes('gateAnswer'), '总机不设答题输入');
  assert.ok(echo.includes('data-inplane-world="echo-listen"') && echo.includes('data-inplane-world="echo-wire"'));
  assert.ok(echo.includes('id="hang"') && echo.includes('data-return') && echo.includes('linlan-echo-called'));
  assert.ok(!/id="(wireInvite|listenInvite)"[^>]*data-next-world/.test(echo));
});

test('总机两个子页：慢半拍听音室 / 四楼配线槽，皆可随时回总机或挂断回馆', () => {
  const shell = read('index.html');
  for (const id of ['echo-listen', 'echo-wire']) assert.ok(shell.includes("'" + id + "'"), id);
  for (const [file, room, musts] of [
    ['echo-listen.html', 'listen', ['慢半拍听音室', '录音 01', '录音 02', '录音 03', '录音 04', '换台簿', '第三层半', '封皮不算人', '它唯独没有咽下「回」', '您若挂断，随时可以']],
    ['echo-wire.html', 'wire', ['四楼配线槽', '红 · 零点线', '白 · 闭架线', '绿 · 对页线', '灰 · 三级半线', '不要把线拔掉', '声音不归任何一处', '电话可以随时挂断']]
  ]) {
    const html = read('planes/' + file);
    assert.ok(html.includes('data-plane="echo"') && html.includes('data-echo-room="' + room + '"'));
    for (const s of musts) assert.ok(html.includes(s), file + ': ' + s);
    assert.ok(html.includes('echo-room.css') && html.includes('echo-room.js'));
    assert.ok(html.includes('data-echo-back') && html.includes('href="echo.html"') && html.includes('data-return') && html.includes('../home.html'));
    assert.ok(html.includes('img/' + (room === 'listen' ? 'echo-listen.jpg' : 'echo-wire.jpg')));
    assert.ok(!html.includes('data-next-world') && !html.includes('<input') && !html.includes('<form'), '不是逃出题，也不通往别的位面');
    assert.ok(existsSync(path.join(root, 'planes/img/' + (room === 'listen' ? 'echo-listen.jpg' : 'echo-wire.jpg'))));
  }
});
