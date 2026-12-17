import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const content = require('../assets/js/content.js');
const audio = require('../assets/js/audio.js');

const CONTRACT_METHODS = [
  'isEnabled', 'setEnabled', 'toggle', 'unlock', 'startAmbience', 'stopAmbience',
  'playScale', 'playClosingMusic', 'playBell', 'stopAll'
];

function createStorage(initial) {
  const map = new Map(Object.entries(initial || {}));
  const log = [];
  return {
    map, log,
    getItem(key) { log.push(['get', key]); return map.has(key) ? map.get(key) : null; },
    setItem(key, value) { log.push(['set', key, String(value)]); map.set(key, String(value)); },
    removeItem(key) { log.push(['remove', key]); map.delete(key); }
  };
}

function createTimers() {
  let now = 0;
  let nextId = 1;
  const tasks = new Map();
  function setTimeoutFake(fn, ms) {
    const id = nextId++;
    tasks.set(id, { at: now + Math.max(0, Number(ms) || 0), fn, id });
    return id;
  }
  function clearTimeoutFake(id) { tasks.delete(id); }
  async function advance(ms) {
    const target = now + ms;
    while (true) {
      let chosenId = null;
      let chosen = null;
      for (const [id, t] of tasks) {
        if (t.at > target) continue;
        if (!chosen || t.at < chosen.at || (t.at === chosen.at && id < chosenId)) { chosen = t; chosenId = id; }
      }
      if (!chosen) break;
      tasks.delete(chosenId);
      now = chosen.at;
      chosen.fn();
      await Promise.resolve();
      await Promise.resolve();
    }
    now = target;
    await Promise.resolve();
  }
  return {
    setTimeout: setTimeoutFake,
    clearTimeout: clearTimeoutFake,
    advance,
    pending: () => [...tasks.values()].map(t => t.at),
    now: () => now
  };
}

function createFakeAudio() {
  const contexts = [];
  class FakeParam {
    constructor(value) { this.value = value; this.events = []; }
    setValueAtTime(v, t) { this.events.push(['set', v, t]); this.value = v; return this; }
    linearRampToValueAtTime(v, t) { this.events.push(['linear', v, t]); this.value = v; return this; }
    exponentialRampToValueAtTime(v, t) { this.events.push(['exp', v, t]); this.value = v; return this; }
    cancelScheduledValues(t) { this.events.push(['cancel', t]); return this; }
  }
  class FakeNode {
    constructor(context) { this.context = context; this.connections = []; this.disconnected = false; }
    connect(dest) { this.connections.push(dest); return dest; }
    disconnect() { this.disconnected = true; }
  }
  class FakeGain extends FakeNode {
    constructor(context) { super(context); this.gain = new FakeParam(1); }
  }
  class FakeOscillator extends FakeNode {
    constructor(context) {
      super(context); this.type = 'sine'; this.frequency = new FakeParam(440);
      this.startTimes = []; this.stopTimes = [];
    }
    start(t) { this.startTimes.push(t); }
    stop(t) { this.stopTimes.push(t); }
  }
  class FakeBufferSource extends FakeNode {
    constructor(context) {
      super(context); this.buffer = null; this.loop = false; this.startTimes = []; this.stopCalls = 0; this.lastStop = null;
    }
    start(t) { this.startTimes.push(t); }
    stop(t) { this.stopCalls += 1; this.lastStop = t; }
  }
  class FakeBuffer {
    constructor(channels, length, sampleRate) {
      this.numberOfChannels = channels; this.length = length; this.sampleRate = sampleRate;
      this.duration = length / sampleRate; this.data = new Float32Array(length);
    }
    getChannelData(channel) { assert.equal(channel, 0); return this.data; }
  }
  class FakeAudioContext {
    constructor(options) {
      this.options = options; this.currentTime = 0; this.sampleRate = 44100; this.state = 'suspended';
      this.destination = { name: 'destination' }; this.resumeCalls = 0;
      this.oscillators = []; this.gains = []; this.sources = []; this.buffers = [];
      contexts.push(this);
    }
    createOscillator() { const node = new FakeOscillator(this); this.oscillators.push(node); return node; }
    createGain() { const node = new FakeGain(this); this.gains.push(node); return node; }
    createBufferSource() { const node = new FakeBufferSource(this); this.sources.push(node); return node; }
    createBuffer(channels, length, sampleRate) { const b = new FakeBuffer(channels, length, sampleRate); this.buffers.push(b); return b; }
    resume() { this.resumeCalls += 1; this.state = 'running'; return Promise.resolve(); }
    suspend() { this.state = 'suspended'; return Promise.resolve(); }
    close() { this.state = 'closed'; return Promise.resolve(); }
  }
  return { AudioContext: FakeAudioContext, contexts };
}

function createHarness(options = {}) {
  const timers = createTimers();
  const storage = options.storage !== undefined ? options.storage : createStorage(options.initialStorage || {});
  const fake = options.noAudio ? null : createFakeAudio();
  const api = audio.createAudio({
    window: options.window || {},
    document: options.document !== undefined ? options.document : null,
    storage,
    AudioContext: fake ? fake.AudioContext : undefined,
    setTimeout: timers.setTimeout,
    clearTimeout: timers.clearTimeout,
    random: () => 0.314159
  });
  return { api, timers, storage, fake, contexts: fake ? fake.contexts : [] };
}

async function flush(n = 8) { for (let i = 0; i < n; i++) await Promise.resolve(); }

test('1. Node import is safe; contract methods and DEBUG are present', async () => {
  for (const name of CONTRACT_METHODS) assert.equal(typeof audio[name], 'function', name);
  assert.equal(typeof audio.DEBUG, 'object');
  assert.deepEqual(audio.DEBUG.closingNumbers, [3, 1, 5, 2, 4]);
  assert.deepEqual(audio.DEBUG.closingNotes, ['mi', 'do', 'sol', 're', 'fa']);
  assert.equal(audio.DEBUG.bellCode, '2741');
  assert.equal(audio.DEBUG.bellCodeNumber, 2741);
  assert.deepEqual(audio.DEBUG.bellGroups, ['..---', '--...', '....-', '.----']);
  assert.deepEqual(audio.DEBUG.morseDigits, content.morseDigits);
  assert.equal(audio.DEBUG.totals.bellMs, 10940);
  assert.equal(audio.isEnabled(), true);
  const bare = audio.createAudio({ window: {}, document: null, storage: null });
  assert.equal(bare.isEnabled(), true);
  assert.equal(bare.getState().unlocked, false);
  assert.equal(await bare.unlock(), false);
  await assert.rejects(bare.playScale(), err => err.name === 'LinlanAudioError' && err.ok === false && err.cue === 'scale' && err.completed === false && err.reason === 'unavailable');
  assert.equal(await bare.startAmbience(), false);
  await assert.rejects(bare.playClosingMusic(), err => err.reason === 'unavailable');
  await assert.rejects(bare.playBell(), err => err.reason === 'unavailable');
});

test('2. Morse digits are exact; 2741 is four groups with 1u / 7u timing', () => {
  assert.deepEqual(content.morseDigits, {
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.'
  });
  const plan = audio._internals.buildBellPlan('2741', content.morseDigits, 120);
  assert.equal(plan.code, '2741');
  assert.deepEqual(plan.groups.map(g => g.digit), ['2', '7', '4', '1']);
  assert.deepEqual(plan.groups.map(g => g.pattern), ['..---', '--...', '....-', '.----']);
  assert.equal(plan.events.length, 20);
  assert.deepEqual(plan.groups.map(g => g.events.map(e => e.symbol).join('')), ['..---', '--...', '....-', '.----']);
  assert.deepEqual(plan.groups.map(g => g.events.map(e => e.durationMs)), [
    [120, 120, 360, 360, 360],
    [360, 360, 120, 120, 120],
    [120, 120, 120, 120, 360],
    [120, 360, 360, 360, 360]
  ]);
  for (let gi = 0; gi < 4; gi++) {
    const g = plan.groups[gi];
    for (let i = 1; i < g.events.length; i++) assert.equal(g.events[i].startMs - g.events[i - 1].endMs, 120);
    if (gi < 3) assert.equal(plan.groups[gi + 1].startMs - g.endMs, 840);
  }
  assert.equal(plan.groups[0].startMs, 1000);
  assert.deepEqual(plan.groups.map(g => g.endMs), [2800, 5200, 7360, 10240]);
  assert.equal(plan.totalMs, 10940);
  const inverse = {};
  for (const [digit, pattern] of Object.entries(content.morseDigits)) inverse[pattern] = digit;
  assert.equal(plan.groups.map(g => inverse[g.pattern]).join(''), '2741');
  assert.equal(plan.groups.map(g => inverse[g.pattern]).join(''), content.code);
  const defaultPlan = audio._internals.buildBellPlan();
  assert.deepEqual(defaultPlan.groups.map(g => g.pattern), audio.DEBUG.bellGroups);
  assert.equal(defaultPlan.totalMs, 10940);
});

test('3. Scale ascends; closing music is mi do sol re fa = 3 1 5 2 4', () => {
  const scale = audio._internals.buildScalePlan();
  assert.deepEqual(scale.notes.map(n => n.note), ['do', 're', 'mi', 'fa', 'sol']);
  assert.deepEqual(scale.notes.map(n => n.number), [1, 2, 3, 4, 5]);
  for (let i = 1; i < scale.notes.length; i++) assert.ok(scale.notes[i].freq > scale.notes[i - 1].freq);
  assert.equal(scale.totalMs, 3360);
  const closing = audio._internals.buildClosingPlan();
  assert.deepEqual(closing.notes.map(n => n.note), ['mi', 'do', 'sol', 're', 'fa']);
  assert.deepEqual(closing.notes.map(n => n.number), [3, 1, 5, 2, 4]);
  assert.deepEqual(closing.notes.map(n => n.freq), [329.63, 261.63, 392, 293.66, 349.23]);
  assert.deepEqual(closing.notes.map(n => n.startMs), [80, 1160, 2240, 3320, 4400]);
  assert.equal(closing.totalMs, 5400);
  assert.equal(closing.notes[0].number, 3);
  assert.deepEqual(audio.DEBUG.closingNumbers, [3, 1, 5, 2, 4]);
});

test('4. Sound defaults to on; only switching off writes linlan-sound=off', () => {
  const storage = createStorage();
  const h = createHarness({ storage, noAudio: true });
  assert.equal(h.api.isEnabled(), true);
  assert.equal(storage.map.has('linlan-sound'), false);
  assert.ok(storage.log.every(row => row[0] === 'get'));
  assert.equal(h.api.setEnabled(false), false);
  assert.equal(storage.map.get('linlan-sound'), 'off');
  assert.equal(h.api.getState().enabled, false);
  assert.equal(h.api.toggle(), true);
  assert.equal(storage.map.has('linlan-sound'), false);
  assert.deepEqual(storage.log.filter(row => row[0] === 'set'), [['set', 'linlan-sound', 'off']]);
  assert.equal(h.api.toggle(), false);
  assert.equal(storage.map.get('linlan-sound'), 'off');
  assert.equal(storage.log.filter(row => row[0] === 'set').length, 2);
  assert.equal(h.api.isEnabled(), false);
});

test('5. Stored off starts silent; other values are on; storage faults are swallowed', async () => {
  const hOff = createHarness({ storage: createStorage({ 'linlan-sound': 'off' }) });
  assert.equal(hOff.api.isEnabled(), false);
  assert.equal(hOff.api.getState().enabled, false);
  assert.equal(await hOff.api.unlock(), false);
  assert.equal(hOff.contexts.length, 0);
  await assert.rejects(hOff.api.playScale(), err => err.reason === 'disabled' && err.cue === 'scale');
  assert.equal(hOff.contexts.length, 0);
  const hOn = createHarness({ storage: createStorage({ 'linlan-sound': 'on' }) });
  assert.equal(hOn.api.isEnabled(), true);
  const broken = {
    getItem() { throw new Error('denied'); },
    setItem() { throw new Error('denied'); },
    removeItem() { throw new Error('denied'); }
  };
  const api = audio.createAudio({ window: {}, document: null, storage: broken });
  assert.equal(api.isEnabled(), true);
  assert.doesNotThrow(() => api.setEnabled(false));
  assert.equal(api.isEnabled(), false);
  assert.doesNotThrow(() => api.setEnabled(true));
  assert.equal(api.isEnabled(), true);
});

test('6. unlock resumes the context, fades in ambience, and is idempotent', async () => {
  const h = createHarness();
  const states = [];
  const unsubscribe = h.api.onStateChange(s => states.push(s));
  assert.equal(states.length, 1);
  assert.equal(states[0].unlocked, false);
  assert.equal(await h.api.unlock(), true);
  assert.equal(h.contexts.length, 1);
  const ctx = h.contexts[0];
  assert.equal(ctx.resumeCalls, 1);
  assert.equal(ctx.state, 'running');
  assert.equal(h.api.getState().unlocked, true);
  assert.equal(h.api.getState().ambience, true);
  assert.equal(ctx.sources.length, 1);
  const src = ctx.sources[0];
  assert.equal(src.loop, true);
  assert.equal(src.startTimes.length, 1);
  assert.ok(src.buffer && src.buffer.length > 0);
  assert.ok(ctx.gains.some(g => g.gain.events.some(e => e[0] === 'exp' && Math.abs(e[1] - 0.05) < 1e-9 && Math.abs(e[2] - 1.8) < 1e-9)));
  await h.api.unlock();
  await h.api.unlock();
  assert.equal(ctx.resumeCalls, 1);
  assert.equal(ctx.sources.length, 1);
  assert.ok(states.some(s => s.unlocked === true && s.ambience === true));
  unsubscribe();
  const frozen = states.length;
  h.api.stopAmbience();
  assert.equal(states.length, frozen);
  assert.equal(h.api.getState().ambience, false);
  assert.ok(ctx.sources[0].stopCalls >= 1);
  assert.equal(await h.api.startAmbience(), true);
  assert.equal(h.api.getState().ambience, true);
  assert.equal(ctx.sources.length, 2);
});

test('7. playClosingMusic schedules mi do sol re fa and completes cleanly', async () => {
  const h = createHarness();
  await h.api.unlock();
  const ctx = h.contexts[0];
  const beforeOsc = ctx.oscillators.length;
  const beforeSource = ctx.sources.length;
  const p = h.api.playClosingMusic();
  assert.equal(h.api.getState().cue, 'closing');
  assert.equal(h.api.getState().playing, true);
  assert.equal(h.api.getState().durationMs, 5400);
  const added = ctx.oscillators.slice(beforeOsc);
  assert.equal(added.length, 15);
  const fundamentals = added.filter((_, i) => i % 3 === 0);
  assert.deepEqual(fundamentals.map(o => o.frequency.events[0][1]), [329.63, 261.63, 392, 293.66, 349.23]);
  assert.deepEqual(fundamentals.map(o => Math.round(o.startTimes[0] * 1000)), [80, 1160, 2240, 3320, 4400]);
  assert.deepEqual(h.timers.pending(), [5400]);
  assert.equal(ctx.sources.length, beforeSource);
  await h.timers.advance(5399);
  assert.equal(h.api.getState().cue, 'closing');
  await h.timers.advance(1);
  assert.deepEqual(await p, { ok: true, cue: 'closing', durationMs: 5400, completed: true, reason: 'ended' });
  assert.equal(h.api.getState().cue, null);
  assert.equal(h.api.getState().playing, false);
  assert.equal(h.api.getState().ambience, true);
  assert.equal(h.contexts[0].sources.length, 1);
});

test('8. playScale schedules do re mi fa sol ascending and replaces the prior cue', async () => {
  const h = createHarness();
  await h.api.unlock();
  const ctx = h.contexts[0];
  const closing = h.api.playClosingMusic();
  const beforeScale = ctx.oscillators.length;
  const scale = h.api.playScale();
  await assert.rejects(closing, err => err.cue === 'closing' && err.reason === 'replaced' && err.ok === false && err.completed === false);
  assert.equal(h.api.getState().cue, 'scale');
  assert.equal(h.api.getState().durationMs, 3360);
  const added = ctx.oscillators.slice(beforeScale);
  assert.equal(added.length, 15);
  const fundamentals = added.filter((_, i) => i % 3 === 0);
  assert.deepEqual(fundamentals.map(o => o.frequency.events[0][1]), [261.63, 293.66, 329.63, 349.23, 392]);
  assert.ok(ctx.oscillators.slice(0, 15).every(o => o.stopTimes.includes(0)));
  await h.timers.advance(3360);
  assert.equal((await scale).completed, true);
  assert.equal(h.api.getState().cue, null);
});

test('9. playBell schedules 2741 as four Morse groups and can replay it', async () => {
  const h = createHarness();
  await h.api.unlock();
  const ctx = h.contexts[0];
  const beforeOsc = ctx.oscillators.length;
  const p = h.api.playBell();
  assert.equal(h.api.getState().cue, 'bell');
  assert.equal(h.api.getState().durationMs, 10940);
  const added = ctx.oscillators.slice(beforeOsc);
  assert.equal(added.length, 60);
  const fundamentals = added.filter((_, i) => i % 3 === 0);
  assert.equal(fundamentals.length, 20);
  assert.ok(fundamentals.every(o => o.frequency.events[0][1] === 880));
  const starts = fundamentals.map(o => Math.round(o.startTimes[0] * 1000));
  const plan = audio._internals.buildBellPlan();
  assert.deepEqual(starts, plan.events.map(e => e.startMs));
  const durations = fundamentals.map(o => Math.round((o.stopTimes[0] - o.startTimes[0]) * 1000));
  assert.deepEqual(durations, plan.events.map(e => e.durationMs + 20));
  assert.deepEqual(h.timers.pending(), [10940]);
  await h.timers.advance(10940);
  assert.deepEqual(await p, { ok: true, cue: 'bell', durationMs: 10940, completed: true, reason: 'ended' });
  assert.equal(h.api.getState().cue, null);
  const beforeReplay = ctx.oscillators.length;
  const p2 = h.api.playBell();
  assert.equal(ctx.oscillators.length, beforeReplay + 60);
  assert.equal(h.api.getState().cue, 'bell');
  await h.timers.advance(10940);
  const replay = await p2;
  assert.equal(replay.ok, true);
  assert.equal(replay.completed, true);
});

test('10. stopAll silences the cue and ambience immediately; startAmbience restores the bed', async () => {
  const h = createHarness();
  await h.api.unlock();
  const ctx = h.contexts[0];
  const p = h.api.playClosingMusic();
  await h.timers.advance(1000);
  const s = h.api.stopAll();
  assert.equal(s.cue, null);
  assert.equal(s.playing, false);
  assert.equal(s.ambience, false);
  assert.equal(s.enabled, true);
  await assert.rejects(p, err => err.cue === 'closing' && err.durationMs === 5400 && err.completed === false && err.reason === 'stopped');
  assert.equal(h.timers.pending().length, 0);
  assert.ok(ctx.sources[0].stopCalls >= 1);
  assert.ok(ctx.oscillators.slice(0, 15).every(o => o.stopTimes.includes(0)));
  await h.timers.advance(10000);
  assert.equal(h.api.getState().cue, null);
  assert.equal(h.api.getState().ambience, false);
  assert.equal(await h.api.startAmbience(), true);
  assert.equal(h.api.getState().ambience, true);
  assert.equal(ctx.sources.length, 2);
  h.api.stopAll();
  assert.equal(h.api.getState().ambience, false);
  const next = h.api.playScale();
  assert.equal(h.api.getState().ambience, true);
  assert.equal(h.api.getState().cue, 'scale');
  await h.timers.advance(3360);
  await next;
});

test('11. turning sound off stops a playing cue and persists off; turning on restores ambience', async () => {
  const h = createHarness();
  await h.api.unlock();
  const ctx = h.contexts[0];
  const p = h.api.playScale();
  assert.equal(h.api.toggle(), false);
  await assert.rejects(p, err => err.cue === 'scale' && err.durationMs === 3360 && err.completed === false && err.reason === 'stopped');
  assert.equal(h.api.getState().enabled, false);
  assert.equal(h.api.getState().ambience, false);
  assert.equal(h.api.getState().cue, null);
  assert.equal(h.storage.map.get('linlan-sound'), 'off');
  assert.ok(ctx.sources[0].stopCalls >= 1);
  const before = ctx.sources.length;
  assert.equal(h.api.toggle(), true);
  assert.equal(h.api.getState().enabled, true);
  assert.equal(h.api.getState().ambience, true);
  assert.equal(ctx.sources.length, before + 1);
  assert.equal(h.storage.map.has('linlan-sound'), false);
  await h.timers.advance(10000);
  assert.equal(h.api.getState().cue, null);
});

test('12. state listeners and DOM events report the same snapshots (both event names)', async () => {
  const target = new EventTarget();
  const seen = [];
  target.addEventListener('linlan:audio-state', e => seen.push(['state', e.detail]));
  target.addEventListener('linlan:audio', e => seen.push(['alias', e.detail]));
  const h = createHarness({ document: target });
  const got = [];
  const off = h.api.onStateChange(s => got.push(s));
  await h.api.unlock();
  assert.ok(got.some(s => s.unlocked === true && s.ambience === true));
  assert.ok(seen.some(([name, s]) => name === 'state' && s.unlocked === true && s.ambience === true));
  assert.ok(seen.some(([name]) => name === 'alias'));
  const p = h.api.playScale();
  assert.ok(seen.some(([name, s]) => name === 'state' && s.cue === 'scale' && s.playing === true && s.durationMs === 3360));
  const stopped = assert.rejects(p, err => err.reason === 'stopped');
  h.api.stopAll();
  await stopped;
  assert.ok(seen.some(([name, s]) => name === 'state' && s.cue === null && s.ambience === false));
  off();
});
