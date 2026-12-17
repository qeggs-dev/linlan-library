import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const M = require('../assets/js/mirror-puzzle.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = p => readFileSync(path.join(root, p), 'utf8');
const mirror = read('planes/mirror.html');
const withoutBlocks = html => html.replace(/<script\b[\s\S]*?<\/script>/gi, '').replace(/<style\b[\s\S]*?<\/style>/gi, '');
const withoutComments = html => html.replace(/<!--[\s\S]*?-->/g, '');
const visible = withoutComments(withoutBlocks(mirror));

function tagFor(html, id) {
  const re = new RegExp('<[^>]*\\bid=["\']' + id + '["\'][^>]*>', 'i');
  const m = html.match(re);
  assert.ok(m, '缺少 #' + id + ' 的开始标签');
  return m[0];
}
function hasHidden(tag) {
  return /\shidden(?:\s|=|>|\/>)/.test(tag);
}
function blockFor(html, id) {
  const start = html.indexOf('id="' + id + '"');
  assert.ok(start >= 0, '缺少 #' + id);
  const end = html.indexOf('</p>', start);
  assert.ok(end > start, '#' + id + ' 不是完整的 p 块');
  return html.slice(start, end);
}

test('对页馆出口：唯一答案 3；空白/全角/第几号/中文数字归一，其它数不算', () => {
  assert.equal(M.ANSWER, '3');
  for (const ok of ['3', ' 3 ', '３', '3号', '3 号', '第3号', '第3号椅', '03', '3.0', '三', '三号', '第三号', '第三号椅', '三号椅子', '第三把', '第三把椅', '第3把椅子', '叁号']) {
    assert.equal(M.normalizeAnswer(ok), '3', ok);
    assert.equal(M.isCorrect(ok), true, ok);
  }
  for (const no of ['', ' ', null, undefined, '0', '1', '2', '4', '13', '23', '30', '3.5', '三十二', '第三十号', '三十三号', '第四号', '三号二号', '校对', 'abc']) {
    assert.equal(M.isCorrect(no), false, String(no));
  }
});

test('对页馆主线：数字门、题面、旁注与默认隐藏符合规格', () => {
  assert.match(mirror, /\[hidden\]\s*\{\s*display\s*:\s*none\s*!important;?\s*\}/);
  const gateTag = tagFor(mirror, 'mirrorGate');
  assert.ok(hasHidden(gateTag), 'mirrorGate 默认 hidden');
  assert.match(mirror, /<h2 id="mirrorGateTitle">回望您的那一位，坐的是几号椅？<\/h2>/);
  assert.ok(mirror.includes('实际座位，从靠门一端数：1、2、3、4。镜里的左右，不算数。'));
  assert.ok(!hasHidden(tagFor(mirror, 'mirrorGateForm')), '门表单本身不预设 hidden，由状态控制');
  const answerTag = tagFor(mirror, 'mirrorGateAnswer');
  assert.match(answerTag, /\btype="number"/);
  assert.match(answerTag, /\binputmode="numeric"/);
  assert.match(answerTag, /\bmin="0"/);
  assert.match(answerTag, /\bmax="999"/);
  assert.match(answerTag, /\bstep="1"/);
  assert.match(answerTag, /\bplaceholder="椅号"/);
  assert.match(tagFor(mirror, 'mirrorGateOut'), /\baria-live="polite"/);
  assert.ok(!/<select\b|<option\b|type="radio"|type="checkbox"|data-mirror-choice/.test(mirror), '只有数字输入，没有选项');
  assert.ok(!mirror.includes('data-next-world'), '对页馆是独立小故事，没有跨位面下一站');
  const doorTag = tagFor(mirror, 'mirrorDoor');
  assert.ok(hasHidden(doorTag), 'mirrorDoor 解前默认 hidden');
  assert.ok(mirror.indexOf('id="mirrorGate"') < mirror.indexOf('id="mirrorDoor"'), 'mirrorDoor 位于门内/门后');
  assert.ok(mirror.includes('这里没有下一页'), '结局自洽收束，不再指向别处');
  assert.ok(!mirror.includes('另一个世界也在看您'));
});

test('对页馆主线：解前不泄答案；四邀请默认隐藏，回馆锁与状态齐全', () => {
  assert.ok(!/第三|[三叁]\s*号|3\s*号|校对坐第三/.test(visible), '解前静态正文不出现答案或最终座次');
  assert.ok(!visible.includes('她还在看您。'), '错答只在脚本中');
  assert.ok(!visible.includes('第三号。回望您的，是校对。'), '成功文案只在脚本中');
  assert.match(mirror, /<p class="mirror-gate-out" id="mirrorGateOut" role="status" aria-live="polite"><\/p>/);
  assert.ok(mirror.includes("gateOut.textContent = '她还在看您。'"));
  assert.ok(mirror.includes("gateOut.textContent = '第三号。回望您的，是校对。'"));
  const invites = [
    ['mirrorSeatsInvite', 'mirror-seats', '反座厅'],
    ['mirrorBindInvite', 'mirror-bind', '装订台'],
    ['mirrorProofInvite', 'mirror-proof', '红笔校样间'],
    ['mirrorPupilInvite', 'mirror-pupil', '对瞳室'],
  ];
  for (const [id, view, place] of invites) {
    const tag = tagFor(mirror, id);
    assert.ok(hasHidden(tag), id + ' 默认 hidden');
    assert.match(tag, /\bclass="mirror-invite"/, id + ' class');
    assert.ok(tag.includes('data-inplane-world="' + view + '"'), id + ' → ' + view);
    const block = blockFor(mirror, id);
    assert.ok(block.includes(place), id + ' 包含地点名');
    assert.ok(block.includes('把这一页再翻一次'), id + ' 包含邀请句');
  }
  assert.equal((visible.match(/data-inplane-world=/g) || []).length, 4, '恰好四个同篇邀请');
  const backTag = tagFor(mirror, 'mirrorBack');
  assert.ok(hasHidden(backTag), 'mirrorBack 默认 hidden');
  assert.match(backTag, /\bclass="backlink"/);
  assert.match(backTag, /\bdata-return\b/);
  assert.match(backTag, /\bhref="\.\.\/home\.html"/);
  assert.equal((visible.match(/\bdata-return\b/g) || []).length, 1, '仅一个回馆入口');
  assert.ok(mirror.includes('linlan-mirror-awake'));
  assert.ok(mirror.includes('linlan-mirror-solved'));
  assert.ok(mirror.includes("safeSet('linlan-mirror-awake', '1')"));
  assert.ok(mirror.includes("safeSet('linlan-mirror-solved', '1')"));
  assert.ok(mirror.includes("document.body.setAttribute('data-leaving', '1')"));
  assert.ok(mirror.includes("sessionStorage.setItem('linlan-returned', '1')"));
  assert.ok(mirror.includes("sessionStorage.removeItem('linlan-rift')"));
  assert.ok(!mirror.includes('md.hidden = false'), '回头不再直接放出旧结局');
  assert.ok(mirror.includes('mirror-puzzle.js'));
  assert.ok(mirror.indexOf('assets/js/mirror-puzzle.js') < mirror.indexOf("gateForm.addEventListener('submit'"), '先加载纯逻辑模块再用');
  assert.ok(mirror.includes('window.LINLAN_MIRROR'));
});

test('对页馆旧互动、读数与回馆处理保持原样', () => {
  for (const id of ['visitNo', 'elapsed', 'seenReport', 'heardReport', 'lastEdition', 'readingNow', 'eye', 'iris', 'eyeCaption', 'lookBack', 'blink', 'actOut', 'feed', 'screenLine']) {
    assert.ok(tagFor(mirror, id), '旧 DOM #' + id + ' 仍在');
  }
  for (const text of ['您回头了。后面没有东西。我们还在屏幕上。', '后面真的没有东西。您再回头一次也一样。我们还在屏幕上。', '您闭了 0.4 秒的眼。我们替您数完了。这已经是第 ', '您回头看了看身后。第 ', '您眨了一下眼。我们看见了。']) {
    assert.ok(mirror.includes(text), '旧反馈仍在：' + text);
  }
  for (const key of ['linlan-mirror-visits', 'linlan-seen', 'linlan-heard', 'linlan-edition']) {
    assert.ok(mirror.includes(key), '旧读数/痕迹键仍在：' + key);
  }
  for (const src of ['../assets/js/content.js', 'plane-door.js', '../assets/js/mirror-puzzle.js']) {
    assert.ok(mirror.includes('<script src="' + src + '"></script>'), '脚本引用：' + src);
  }
});
