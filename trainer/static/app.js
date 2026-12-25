'use strict';

/* HackLab Trainer front-end — Guided 0-to-Hero Split Workbench. Vanilla JS, zero dependencies. */

const $ = (sel, root) => (root || document).querySelector(sel);

const state = {
  data: null,
  mod: null,
  tab: 'lecture',                               // lecture | guide | quiz | code (narrow)
  eli5: localStorage.getItem('hacklab.eli5') !== '0',
  split: localStorage.getItem('hacklab.split') !== '0',
  progress: readJson('hacklab.progress', {}),   // { modId: {passed, total, results} }
  hints: readJson('hacklab.hints', {}),         // { modId: revealed count }
  refShown: readJson('hacklab.ref', {}),        // { modId: true }
  quiz: readJson('hacklab.quiz', {}),           // { modId: [chosen option index or -1] }
  drafts: {},                                   // { modId: code text }
  busy: false,
};

function readJson(key, fallback) {
  try {
    const v = JSON.parse(localStorage.getItem(key) || 'null');
    return v == null ? fallback : v;
  } catch (e) {
    return fallback;
  }
}

function writeJson(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) { /* storage blocked */ }
}

const esc = (s) => String(s)
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;')
  .replace(/'/g, '&#39;');

/* inline markup: **bold**, `code`, plus auto-styling of common code tokens */
const CODE_TOKEN_RES = [
  String.raw`sys\.argv\[\d+\]`, String.raw`args\.[a-z_]+`, String.raw`sys\.exit\(\d*\)`,
  String.raw`parse_args\(\)`, String.raw`add_argument`, String.raw`open\(\)`, String.raw`print\(\)`,
  String.raw`len\(\)`, String.raw`int\(\)`, String.raw`str\(\)`, String.raw`float\(\)`,
  String.raw`range\(\)`, String.raw`split\(\)`, String.raw`strip\(\)`, String.raw`join\(\)`,
  String.raw`append\(\)`, String.raw`sorted\(\)`, String.raw`set\(\)`, String.raw`list\(\)`,
  String.raw`dict\(\)`, String.raw`upper\(\)`, String.raw`splitlines\(\)`, String.raw`readlines\(\)`,
  String.raw`connect_ex`, String.raw`settimeout`, String.raw`requests\.get`,
  String.raw`ValueError`, String.raw`NameError`, String.raw`OSError`, String.raw`IndexError`,
  String.raw`TypeError`, String.raw`KeyError`, String.raw`FileNotFoundError`, String.raw`RuntimeError`,
  String.raw`IndentationError`, String.raw`SyntaxError`,
];
const CODE_TOKEN_RE = new RegExp('(' + CODE_TOKEN_RES.join('|') + ')', 'g');

function md(s) {
  let out = esc(s);
  const chips = [];
  out = out.replace(/`([^`]+)`/g, (m, p1) => {
    chips.push(p1);
    return '\u0001' + (chips.length - 1) + '\u0001';
  });
  out = out.replace(CODE_TOKEN_RE, '<code class="inl">$1</code>');
  out = out.replace(/\*\*(.+?)\*\*/g, '<strong class="hl">$1</strong>');
  out = out.replace(/\u0001(\d+)\u0001/g, (m, n) => '<code class="inl">' + chips[Number(n)] + '</code>');
  return out;
}

async function postJson(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status));
  return j;
}

function isNarrow() {
  return window.innerWidth < 1180;
}

/* ------------------------------------------------------------------ boot */
async function boot() {
  document.body.classList.toggle('tech', !state.eli5);
  document.body.classList.toggle('no-split', !state.split);
  setEli5Button();
  setSplitButton();

  $('#eli5').addEventListener('click', toggleEli5);
  $('#btn-split').addEventListener('click', toggleSplit);
  $('#btn-cheat').addEventListener('click', () => openDrawer('cheat'));
  $('#cheat-close').addEventListener('click', closeDrawers);
  $('#btn-play').addEventListener('click', () => openDrawer('play'));
  $('#play-close').addEventListener('click', closeDrawers);
  $('#btn-verify-all').addEventListener('click', auditAllScripts);
  $('#drawer-backdrop').addEventListener('click', closeDrawers);
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') closeDrawers();
  });

  try {
    const [res, pres] = await Promise.all([
      fetch('/api/modules'),
      fetch('/api/progress').catch(() => null),
    ]);
    if (!res.ok) throw new Error('HTTP ' + res.status);
    state.data = await res.json();
    if (pres && pres.ok) {
      const disk = await pres.json().catch(() => ({}));
      if (disk.progress) {
        state.progress = { ...disk.progress, ...state.progress };
        writeJson('hacklab.progress', state.progress);
      }
      if (disk.quiz) {
        state.quiz = { ...disk.quiz, ...state.quiz };
        writeJson('hacklab.quiz', state.quiz);
      }
    }
  } catch (e) {
    $('#view').textContent = 'Cannot reach the trainer server: ' + e.message;
    return;
  }

  $('#lablink').href = state.data.lab.base;
  $('#lablink').textContent = state.data.lab.base;

  renderCheatsheet();
  initPlayground();
  renderRail();
  updateProgress();

  const hashId = location.hash.replace('#', '');
  const first = state.data.modules.find((m) => m.id === hashId) || state.data.modules[0];
  await selectModule(first.id);

  window.addEventListener('hashchange', () => {
    const id = location.hash.replace('#', '');
    if (!state.data || !id) return;
    if (!state.mod || state.mod.id !== id) selectModule(id);
  });
}

/* ------------------------------------------------------------------ cheat sheet */
function renderCheatsheet() {
  const body = $('#cheat-body');
  const groups = state.data.cheatsheet || [];
  let html = '';
  for (const g of groups) {
    html += '<section class="cs-group"><h3>' + esc(g.group) + '</h3>';
    for (const it of g.items) {
      html += '<div class="cs-item">' +
        '<pre class="cs-code">' + esc(it.syntax) + '</pre>' +
        '<div class="cs-note">' + md(it.note) + '</div>' +
        '</div>';
    }
    html += '</section>';
  }
  body.innerHTML = html;
}

function openDrawer(which) {
  closeDrawers();
  const backdrop = $('#drawer-backdrop');
  if (which === 'cheat') {
    $('#cheat-drawer').hidden = false;
    $('#btn-cheat').setAttribute('aria-expanded', 'true');
  } else if (which === 'play') {
    $('#play-drawer').hidden = false;
    $('#btn-play').setAttribute('aria-expanded', 'true');
  }
  backdrop.hidden = false;
}

function closeDrawers() {
  $('#cheat-drawer').hidden = true;
  $('#play-drawer').hidden = true;
  $('#drawer-backdrop').hidden = true;
  $('#btn-cheat').setAttribute('aria-expanded', 'false');
  $('#btn-play').setAttribute('aria-expanded', 'false');
}

function syncProgressDisk(touchToday) {
  postJson('/api/progress', {
    progress: state.progress,
    quiz: state.quiz,
    touch_today: !!touchToday,
  }).catch(() => {});
}

async function auditAllScripts() {
  const btn = $('#btn-verify-all');
  if (!btn || btn.disabled) return;
  const orig = btn.textContent;
  btn.disabled = true;
  btn.textContent = 'AUDITING...';
  try {
    const res = await postJson('/api/check-all', {});
    if (res.progress) {
      state.progress = { ...state.progress, ...res.progress };
      writeJson('hacklab.progress', state.progress);
      updateProgress();
      renderRail();
      if (state.mod && state.progress[state.mod.id]) {
        renderChecks(state.progress[state.mod.id].results || []);
      }
    }
    btn.textContent = res.passed + '/' + res.total + ' OK';
    setTimeout(() => { btn.textContent = orig; }, 2600);
  } catch (e) {
    btn.textContent = 'ERR';
    setTimeout(() => { btn.textContent = orig; }, 2000);
  } finally {
    btn.disabled = false;
  }
}

/* ------------------------------------------------------------------ playground */
function initPlayground() {
  const port = (state.data.lab && state.data.lab.port) || 8199;
  const labUrl = (state.data.lab && state.data.lab.base) || ('http://127.0.0.1:' + port + '/lab/');
  const presets = [
    {
      label: 'f-strings + if',
      args: 'hacker',
      code: 'import sys\nname = sys.argv[1] if len(sys.argv) > 1 else "stranger"\nprint(f"Welcome to HackLab, {name}!")',
    },
    {
      label: 'list + loop',
      args: '',
      code: 'ports = [443, 80, 22, 80, 8080]\nfor p in sorted(set(ports)):\n    print(f"checking port {p}...")',
    },
    {
      label: 'socket probe',
      args: '',
      code: 'import socket\nwith socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:\n    s.settimeout(1.0)\n    rc = s.connect_ex(("127.0.0.1", ' + port + '))\nprint("port ' + port + ':", "OPEN" if rc == 0 else f"CLOSED ({rc})")',
    },
    {
      label: 'requests GET',
      args: '',
      code: 'import requests\nr = requests.get("' + labUrl + '", timeout=3)\nprint("HTTP", r.status_code, "Server:", r.headers.get("Server"))',
    },
  ];
  const box = $('#play-presets');
  const ta = $('#play-code');
  const argsEl = $('#play-args');
  const runBtn = $('#play-run');
  const outEl = $('#play-out');
  const metaEl = $('#play-meta');
  const coachEl = $('#play-coach');

  box.innerHTML = presets.map((p, i) =>
    '<button class="btn sm" type="button" data-p="' + i + '">' + esc(p.label) + '</button>'
  ).join('');
  ta.value = presets[0].code;
  argsEl.value = presets[0].args;

  box.querySelectorAll('button').forEach((b) => {
    b.addEventListener('click', () => {
      const p = presets[Number(b.dataset.p)];
      ta.value = p.code;
      argsEl.value = p.args;
    });
  });

  async function runPlay() {
    runBtn.disabled = true;
    metaEl.className = 'play-meta';
    metaEl.textContent = 'running sandbox...';
    coachEl.innerHTML = '';
    try {
      const res = await postJson('/api/snippet', { code: ta.value, args: argsEl.value });
      outEl.classList.remove('empty');
      let out = '$ python3 ' + (res.cmd || 'example.py') + '\n';
      if (res.stdout) out += res.stdout;
      if (res.stderr) out += (res.stdout ? '\n' : '') + '[stderr]\n' + res.stderr;
      outEl.textContent = out.trimEnd() || '(no output)';
      metaEl.textContent = 'exit ' + res.rc + ' | ' + res.seconds + 's';
      metaEl.className = 'play-meta ' + (res.rc === 0 ? 'good' : 'bad');
      if (res.coach && res.coach.length) {
        coachEl.innerHTML = res.coach.map((t) =>
          '<div class="coach-card ' + (t.kind === 'error' ? 'error' : (t.kind === 'info' ? 'info' : '')) + '">' +
          '<div class="coach-title">COACH · ' + esc(t.title) + '</div><p>' + md(t.body) + '</p></div>'
        ).join('');
      }
    } catch (e) {
      metaEl.textContent = 'error: ' + e.message;
      metaEl.className = 'play-meta bad';
    } finally {
      runBtn.disabled = false;
    }
  }

  runBtn.addEventListener('click', runPlay);
  ta.addEventListener('keydown', (ev) => {
    if (ev.key === 'Tab') {
      ev.preventDefault();
      const s = ta.selectionStart, e = ta.selectionEnd;
      ta.value = ta.value.slice(0, s) + '    ' + ta.value.slice(e);
      ta.selectionStart = ta.selectionEnd = s + 4;
    } else if ((ev.ctrlKey || ev.metaKey) && ev.key === 'Enter') {
      ev.preventDefault();
      runPlay();
    }
  });
}

/* ------------------------------------------------------------------ line diff */
function computeLineDiff(yours, ref) {
  const a = yours.replace(/\r\n/g, '\n').split('\n');
  const b = ref.replace(/\r\n/g, '\n').split('\n');
  const n = a.length, m = b.length;
  const dp = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      dp[i][j] = a[i] === b[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  const ops = [];
  let i = 0, j = 0;
  while (i < n && j < m) {
    if (a[i] === b[j]) { ops.push(['eq', '  ' + a[i]]); i++; j++; }
    else if (dp[i + 1][j] >= dp[i][j + 1]) { ops.push(['del', '- ' + a[i]]); i++; }
    else { ops.push(['add', '+ ' + b[j]]); j++; }
  }
  while (i < n) { ops.push(['del', '- ' + a[i++]]); }
  while (j < m) { ops.push(['add', '+ ' + b[j++]]); }
  return ops;
}

/* ------------------------------------------------------------------ rail */
function firstUnfinishedId() {
  for (const m of state.data.modules) {
    const pr = state.progress[m.id];
    if (!pr || pr.passed < pr.total) return m.id;
  }
  return null;
}

function renderRail() {
  const rail = $('#rail');
  const groups = [
    { key: 'python', label: '01 · Python From Zero' },
    { key: 'bridge', label: '02 · Pentest Bridge' },
    { key: 'drill', label: '03 · OffSec Drills' },
    { key: 'ai', label: '04 · AI Security (OWASP)' },
  ];
  const nextUp = firstUnfinishedId();
  let html = '';
  for (const g of groups) {
    const items = state.data.modules.filter((m) => (m.track || 'drill') === g.key);
    if (!items.length) continue;
    let stPassed = 0;
    let stTotal = 0;
    for (const m of items) {
      stTotal += m.checks.length;
      if (state.progress[m.id]) stPassed += state.progress[m.id].passed;
    }
    html += '<div class="rail-stage">' +
      '<span class="rail-caption">' + esc(g.label) + '</span>' +
      '<span class="rail-stage-stat">' + stPassed + '/' + stTotal + '</span>' +
      '</div>';
    for (const m of items) {
      const pr = state.progress[m.id];
      const active = state.mod && state.mod.id === m.id ? ' active' : '';
      let cls = '';
      let txt = String(m.checks.length);
      if (pr) {
        txt = pr.passed + '/' + pr.total;
        cls = pr.passed >= pr.total ? 'done' : (pr.passed > 0 ? 'part' : '');
      }
      const pill = (m.id === nextUp && (!state.mod || state.mod.id !== m.id))
        ? '<span class="rail-pill">NEXT</span>' : '';
      html += '<button class="rail-item' + active + '" type="button" data-id="' + esc(m.id) + '">' +
        '<span class="rail-n">' + String(m.n).padStart(2, '0') + '</span>' +
        '<span class="rail-t">' + esc(m.title) + pill + '</span>' +
        '<span class="rail-s ' + cls + '">' + esc(txt) + '</span>' +
        '</button>';
    }
  }
  html += '<div class="rail-next"><h3>Roadmap</h3><ul>';
  for (const r of state.data.roadmap) html += '<li>' + esc(r) + '</li>';
  html += '</ul></div>';
  rail.innerHTML = html;
  rail.querySelectorAll('.rail-item').forEach((btn) => {
    btn.addEventListener('click', () => selectModule(btn.dataset.id));
  });
}

function updateProgress() {
  let passed = 0;
  for (const m of state.data.modules) {
    const pr = state.progress[m.id];
    if (pr) passed += pr.passed;
  }
  const total = state.data.total_checks || 1;
  $('#progress').innerHTML = passed + '/' + total + '<span class="prog-unit"> checks</span>';
  $('#prog-fill').style.width = Math.min(100, Math.round((passed / total) * 100)) + '%';
}

/* ------------------------------------------------------------------ module */
function neighborModule(delta) {
  const mods = state.data.modules;
  const i = mods.findIndex((x) => x.id === state.mod.id);
  const j = i + delta;
  return (j >= 0 && j < mods.length) ? mods[j] : null;
}

async function selectModule(id) {
  const mod = state.data.modules.find((m) => m.id === id);
  if (!mod) return;
  if (state.mod && state.mod.id === id && state.drafts[id] != null) return;

  state.mod = mod;
  state.tab = 'lecture';
  if (!(id in state.drafts)) {
    try {
      const r = await fetch('/api/file?module=' + encodeURIComponent(id));
      const j = await r.json();
      state.drafts[id] = j.content;
    } catch (e) {
      state.drafts[id] = mod.starter;
    }
  }
  if (location.hash !== '#' + id) history.replaceState(null, '', '#' + id);
  renderModule();
  renderRail();
  window.scrollTo(0, 0);
}

function setActiveTab(tabName) {
  state.tab = tabName;
  document.querySelectorAll('.tab-btn').forEach((b) => {
    const on = b.dataset.tab === tabName;
    b.classList.toggle('active', on);
    b.setAttribute('aria-selected', on ? 'true' : 'false');
  });
  const learn = $('#learn-pane');
  const code = $('#code-pane');
  if (tabName === 'code') {
    if (learn) learn.classList.add('mobile-hidden');
    if (code) code.classList.add('mobile-active');
  } else {
    if (learn) learn.classList.remove('mobile-hidden');
    if (code) code.classList.remove('mobile-active');
    document.querySelectorAll('.tab-panel').forEach((p) => {
      p.classList.toggle('active', p.dataset.panel === tabName);
    });
  }
}

function renderModule() {
  const m = state.mod;
  const doc = state.drafts[m.id] || m.starter;
  const refShown = !!state.refShown[m.id];
  const pr = state.progress[m.id];
  const lec = m.lecture || {};
  const prevMod = neighborModule(-1);
  const nextMod = neighborModule(1);

  const stageLabel = m.track === 'python'
    ? 'STAGE 01 · PYTHON FROM ZERO'
    : (m.track === 'bridge'
      ? 'STAGE 02 · PENTEST BRIDGE'
      : (m.track === 'ai' ? 'STAGE 04 · AI SECURITY (OWASP LLM)' : 'STAGE 03 · OFFSEC DRILLS'));
  const badgeCls = m.track === 'bridge'
    ? 'badge bridge'
    : (m.track === 'ai' ? 'badge ai' : (m.track === 'drill' ? 'badge drill' : 'badge'));

  /* Art plate (drills) */
  let artHtml = '';
  if (m.art && m.art.src) {
    const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (m.art.video && !reduce) {
      artHtml = '<figure class="plate"><video src="' + esc(m.art.video) + '" poster="' + esc(m.art.src) + '"' +
        ' width="1280" height="720" autoplay loop muted playsinline preload="metadata" role="img"' +
        ' aria-label="' + esc(m.art.alt) + '"></video>' +
        '<figcaption>' + esc(m.art.caption) + '</figcaption></figure>';
    } else {
      artHtml = '<figure class="plate"><img src="' + esc(m.art.src) + '" alt="' + esc(m.art.alt) + '" width="1280" height="720">' +
        '<figcaption>' + esc(m.art.caption) + '</figcaption></figure>';
    }
  }

  /* Lecture tab pieces */
  const whyHtml = lec.why_pentest
    ? '<div class="why-box"><div class="why-cap">WHY PENTESTERS CARE</div><p>' + md(lec.why_pentest) + '</p></div>'
    : '';

  const diagramHtml = lec.mental_model
    ? '<div class="diagram-box"><div class="diagram-cap">MENTAL MODEL · DATA FLOW</div>' +
      '<pre class="diagram-pre">' + esc(lec.mental_model) + '</pre></div>'
    : '';

  let kpHtml = '';
  if (m.keypoints && m.keypoints.length) {
    let kpItems = '';
    for (const k of m.keypoints) kpItems += '<li>' + md(k) + '</li>';
    kpHtml = '<div class="keypoints"><div class="kp-cap">3 KEY TAKEAWAYS</div><ul>' + kpItems + '</ul></div>';
  }

  let sectionsHtml = '';
  if (lec.sections && lec.sections.length) {
    sectionsHtml = '<section class="sec"><h2>Mini-Lecture <span>- read in 2 minutes</span></h2><div class="lecture-cards">';
    for (const s of lec.sections) {
      let co = '';
      if (s.callout) {
        const [kind, txt] = s.callout;
        co = '<div class="callout ' + (kind === 'warn' ? 'warn' : '') + '"><b>' +
          (kind === 'warn' ? 'WATCH OUT' : 'TIP') + '</b>' + md(txt) + '</div>';
      }
      sectionsHtml += '<div class="lec-card"><h3>' + esc(s.title) + '</h3><p>' + md(s.body) + '</p>' + co + '</div>';
    }
    sectionsHtml += '</div></section>';
  }

  let examplesHtml = '';
  if (lec.examples && lec.examples.length) {
    examplesHtml = '<section class="sec"><h2>Live Examples <span>- edit &amp; run right here (never touches your file)</span></h2><div class="examples-list">';
    lec.examples.forEach((ex, idx) => {
      let lineNotes = '';
      if (ex.lines && ex.lines.length) {
        lineNotes = '<ul class="ex-lines">';
        for (const ln of ex.lines) {
          lineNotes += '<li><span class="ex-ln">Line ' + ln.n + '</span><span>' + md(ln.note) + '</span></li>';
        }
        lineNotes += '</ul>';
      }
      const argsInput = (ex.args !== undefined && (ex.args !== '' || ex.code.includes('sys.argv') || ex.code.includes('argparse')))
        ? '<input class="ex-args" type="text" value="' + esc(ex.args || '') + '" placeholder="args" aria-label="example arguments">'
        : '';
      const rowCount = Math.min(14, Math.max(4, (ex.code.split('\n').length) + 1));
      examplesHtml += '<div class="ex-card" data-ex="' + idx + '">' +
        '<div class="ex-head">' +
        '<span class="ex-title">' + esc(ex.title) + '</span>' +
        '<div class="ex-controls">' + argsInput +
        '<button class="btn cyan sm ex-run" type="button">RUN EXAMPLE</button>' +
        '</div></div>' +
        '<textarea class="ex-edit" rows="' + rowCount + '" spellcheck="false" aria-label="example python code">' + esc(ex.code) + '</textarea>' +
        '<pre class="ex-out" hidden></pre>' +
        lineNotes +
        (ex.challenge ? '<div class="ex-chal"><b>TRY THIS</b>' + md(ex.challenge) + '</div>' : '') +
        '</div>';
    });
    examplesHtml += '</div></section>';
  }

  let conceptsHtml = '';
  for (const c of m.concepts) {
    conceptsHtml += '<div class="concept"><dt>' + esc(c.term) + '</dt>' +
      '<dd data-eli5="' + esc(c.eli5) + '" data-tech="' + esc(c.tech) + '">' +
      md(state.eli5 ? c.eli5 : c.tech) + '</dd></div>';
  }

  /* Guide tab pieces */
  let taskHtml = '';
  for (const t of m.task) taskHtml += '<li>' + md(t) + '</li>';
  let stretchHtml = '';
  for (const s of (m.stretch || [])) stretchHtml += '<li>' + md(s) + '</li>';
  let pitfallsHtml = '';
  for (const p of (m.pitfalls || [])) pitfallsHtml += '<li>' + md(p) + '</li>';

  let howtoHtml = '';
  if (m.howto && m.howto.length) {
    const autoOpen = (m.track === 'python' || m.track === 'bridge') ? ' open' : '';
    let steps = '';
    for (let i = 0; i < m.howto.length; i++) {
      const st = m.howto[i];
      steps += '<div class="hstep"><div class="hstep-head"><span class="hstep-n">STEP ' + (i + 1) + '</span>' +
        (st.code ? '<button class="btn sm hcopy" type="button" data-step="' + i + '">COPY STEP</button>' : '') +
        '</div><p class="hstep-text">' + md(st.text) + '</p>' +
        (st.code ? '<pre class="hcode">' + esc(st.code) + '</pre>' : '') + '</div>';
    }
    let ex = '';
    if (m.example && m.example.cmd) {
      ex = '<div class="example"><div class="ex-cap">EXPECTED OUTPUT</div>' +
        '<pre class="ex-code"><span class="ex-cmd">$ ' + esc(m.example.cmd) + '</span>\n' +
        esc(m.example.out || '') + '</pre></div>';
    }
    howtoHtml = '<section class="sec"><h2>Step-by-Step Build <span>- how to write it line by line</span></h2>' +
      '<details class="build"' + autoOpen + '><summary>toggle step-by-step build</summary>' + steps + ex +
      '</details></section>';
  }

  const view = $('#view');
  view.innerHTML = `
<article class="mod">
  <header class="mod-head">
    <div class="mod-head-left">
      <div class="mod-num">${String(m.n).padStart(2, '0')}</div>
      <div>
        <div class="mod-eyebrow">
          <span>${esc(stageLabel)}</span>
          <span class="${badgeCls}">${esc(lec.difficulty || 'Lesson')} · ~${lec.time_min || 8} MIN</span>
        </div>
        <h1>${esc(m.title)}</h1>
        <div class="mod-meta-row">
          <span>${esc(m.tag)}</span>
          <span>~/hacklab/<b>${esc(m.file)}</b></span>
        </div>
      </div>
    </div>
    <div class="mod-nav-btns">
      ${prevMod ? '<button id="btn-prev-mod" class="btn sm" type="button">&larr; Prev</button>' : ''}
      ${nextMod ? '<button id="btn-next-mod" class="btn sm" type="button">Next &rarr;</button>' : ''}
    </div>
  </header>

  <p class="brief">${md(m.brief)}</p>

  <div class="tabs" role="tablist" aria-label="Lesson phases">
    <button class="tab-btn active" role="tab" aria-selected="true" type="button" data-tab="lecture">01 Lecture &amp; Examples</button>
    <button class="tab-btn" role="tab" aria-selected="false" type="button" data-tab="guide">02 Task &amp; Build Guide</button>
    <button class="tab-btn mobile-only" role="tab" aria-selected="false" type="button" data-tab="code">03 Workbench</button>
    <button class="tab-btn" role="tab" aria-selected="false" type="button" data-tab="quiz">03 Quiz &amp; Reference</button>
  </div>

  <div class="workspace">
    <div class="learn-pane" id="learn-pane">
      <div class="tab-panel active" data-panel="lecture">
        ${artHtml}
        ${whyHtml}
        ${diagramHtml}
        ${kpHtml}
        ${sectionsHtml}
        ${examplesHtml}
        <section class="sec">
          <h2>Key Concepts <span>- toggle ELI5 / TECH in top bar</span></h2>
          <dl class="concepts">${conceptsHtml}</dl>
        </section>
        <div class="cta-row">
          <button class="btn primary" id="cta-to-guide" type="button">NEXT: TASK &amp; STEP-BY-STEP BUILD &rarr;</button>
          <button class="btn mobile-only" id="cta-to-code-1" type="button">OPEN WORKBENCH</button>
        </div>
      </div>

      <div class="tab-panel" data-panel="guide">
        <section class="sec">
          <h2>Your Task <span>- what CHECK verifies</span></h2>
          <ol class="task">${taskHtml}</ol>
        </section>
        ${howtoHtml}
        <section class="sec">
          <h2>Hints <span>- one nudge at a time</span></h2>
          <div class="hints" id="hints"></div>
        </section>
        ${pitfallsHtml ? '<section class="sec"><h2>Common Pitfalls <span>- what usually trips beginners</span></h2><ul class="pitfalls">' + pitfallsHtml + '</ul></section>' : ''}
        ${stretchHtml ? '<section class="sec"><h2>Stretch Goals <span>- bonus challenges after checks pass</span></h2><ul class="stretch">' + stretchHtml + '</ul></section>' : ''}
        <div class="cta-row">
          <button class="btn" id="cta-to-quiz" type="button">CHECK UNDERSTANDING (QUIZ) &rarr;</button>
          <button class="btn primary mobile-only" id="cta-to-code-2" type="button">OPEN WORKBENCH</button>
        </div>
      </div>

      <div class="tab-panel" data-panel="quiz">
        <section class="sec">
          <h2>Understanding Check <span>- instant feedback</span></h2>
          <div class="quiz" id="quiz" aria-label="understanding check"></div>
          <p class="quiz-score" id="quiz-score"></p>
        </section>
        <section class="sec">
          <h2>Reference Solution</h2>
          <p class="muted" id="ref-note">Try writing it yourself first, then compare line-by-line with the clean reference.</p>
          <div class="ref-actions">
            <button id="btn-ref" class="btn" type="button">SHOW REFERENCE</button>
            <button id="btn-diff" class="btn cyan" type="button">DIFF MY CODE VS REFERENCE</button>
          </div>
          <div id="diff-box" class="diff-box" hidden></div>
          <pre id="ref" class="code" hidden></pre>
        </section>
      </div>
    </div>

    <section class="code-pane" id="code-pane" aria-label="Python Workbench">
      <div class="wb-head">
        <span class="wb-title">LIVE WORKBENCH</span>
        <span class="wb-file">python3 ${esc(m.file.split('/').pop())}</span>
      </div>
      <div class="ed-bar">
        <input id="args" type="text" spellcheck="false" aria-label="script arguments" placeholder="command-line arguments">
        <button id="btn-starter" class="btn sm" type="button" title="Reset editor to clean starter scaffold">STARTER</button>
        <button id="btn-reload" class="btn sm" type="button" title="Reload saved file from disk">RELOAD</button>
        <button id="btn-run" class="btn" type="button">RUN</button>
        <button id="btn-check" class="btn primary" type="button">CHECK</button>
      </div>
      <div class="outline" id="outline" aria-label="file outline"></div>
      <div class="editor-wrap">
        <pre id="gutter" class="gutter" aria-hidden="true">1</pre>
        <textarea id="code" spellcheck="false" aria-label="script source" autocapitalize="off" autocomplete="off"></textarea>
      </div>
      <div class="out-bar">
        <span id="run-meta">ready &middot; Ctrl+Enter runs</span>
        <button id="btn-save" class="btn sm" type="button">SAVE FILE</button>
      </div>
      <pre id="term" class="term empty" aria-label="script output">Click RUN to execute your script, or CHECK to verify all tasks.</pre>
      <div id="coach" class="coach" aria-live="polite"></div>
      <ul id="checklist" class="checklist" aria-label="acceptance checks"></ul>
    </section>
  </div>
</article>`;

  /* Wire header prev/next */
  if (prevMod && $('#btn-prev-mod')) $('#btn-prev-mod').addEventListener('click', () => selectModule(prevMod.id));
  if (nextMod && $('#btn-next-mod')) $('#btn-next-mod').addEventListener('click', () => selectModule(nextMod.id));

  /* Wire tabs */
  view.querySelectorAll('.tab-btn').forEach((b) => {
    b.addEventListener('click', () => setActiveTab(b.dataset.tab));
  });
  const ctaGuide = $('#cta-to-guide');
  if (ctaGuide) ctaGuide.addEventListener('click', () => { setActiveTab('guide'); window.scrollTo(0, 0); });
  const ctaQuiz = $('#cta-to-quiz');
  if (ctaQuiz) ctaQuiz.addEventListener('click', () => { setActiveTab('quiz'); window.scrollTo(0, 0); });
  for (const cid of ['#cta-to-code-1', '#cta-to-code-2']) {
    const el = $(cid);
    if (el) el.addEventListener('click', () => { setActiveTab('code'); window.scrollTo(0, 0); });
  }
  /* Adjust quiz tab label when mobile Workbench tab is present */
  const quizTab = view.querySelector('.tab-btn[data-tab="quiz"]');
  if (quizTab && isNarrow()) quizTab.textContent = '04 Quiz & Ref';

  /* Wire inline runnable examples */
  view.querySelectorAll('.ex-card').forEach((card) => {
    const runBtn = card.querySelector('.ex-run');
    const codeEl = card.querySelector('.ex-edit');
    const argsEl = card.querySelector('.ex-args');
    const outEl = card.querySelector('.ex-out');
    codeEl.addEventListener('keydown', (ev) => {
      if (ev.key === 'Tab') {
        ev.preventDefault();
        const s = codeEl.selectionStart;
        const e = codeEl.selectionEnd;
        codeEl.value = codeEl.value.slice(0, s) + '    ' + codeEl.value.slice(e);
        codeEl.selectionStart = codeEl.selectionEnd = s + 4;
      } else if ((ev.ctrlKey || ev.metaKey) && ev.key === 'Enter') {
        ev.preventDefault();
        runBtn.click();
      }
    });
    runBtn.addEventListener('click', async () => {
      runBtn.disabled = true;
      runBtn.textContent = 'RUNNING...';
      outEl.hidden = false;
      outEl.classList.remove('err');
      outEl.textContent = 'running example...';
      try {
        const res = await postJson('/api/snippet', {
          code: codeEl.value,
          args: argsEl ? argsEl.value : '',
        });
        let text = '$ python3 ' + (res.cmd || 'example.py') + '\n';
        if (res.stdout) text += res.stdout;
        if (res.stderr) text += (res.stdout ? '\n' : '') + '[stderr]\n' + res.stderr;
        if (res.timed_out) text += '\n[timed out]';
        outEl.textContent = text.trimEnd() || '(no output)';
        if (res.rc !== 0 || res.timed_out) outEl.classList.add('err');
      } catch (e) {
        outEl.classList.add('err');
        outEl.textContent = 'error: ' + e.message;
      } finally {
        runBtn.disabled = false;
        runBtn.textContent = 'RUN EXAMPLE';
      }
    });
  });

  /* Wire workbench editor + line numbers */
  $('#args').value = m.default_args || '';
  const ta = $('#code');
  const gutter = $('#gutter');
  ta.value = doc;

  function syncGutter() {
    const count = ta.value.split('\n').length;
    let nums = '';
    for (let i = 1; i <= count; i++) nums += i + (i < count ? '\n' : '');
    gutter.textContent = nums;
    gutter.scrollTop = ta.scrollTop;
  }
  syncGutter();
  refreshOutline();

  ta.addEventListener('scroll', () => { gutter.scrollTop = ta.scrollTop; });
  ta.addEventListener('input', () => {
    state.drafts[m.id] = ta.value;
    syncGutter();
    refreshOutline();
  });
  ta.addEventListener('keydown', (ev) => {
    if (ev.key === 'Tab') {
      ev.preventDefault();
      const start = ta.selectionStart;
      const end = ta.selectionEnd;
      ta.value = ta.value.slice(0, start) + '    ' + ta.value.slice(end);
      ta.selectionStart = ta.selectionEnd = start + 4;
      state.drafts[m.id] = ta.value;
      syncGutter();
    } else if ((ev.ctrlKey || ev.metaKey) && ev.key === 'Enter') {
      ev.preventDefault();
      runScript();
    }
  });

  refreshHints();
  refreshQuiz();

  /* Wire COPY STEP buttons */
  view.querySelectorAll('.hcopy').forEach((btn) => {
    btn.addEventListener('click', () => {
      const st = m.howto[Number(btn.dataset.step)];
      if (!st || !st.code) return;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(st.code).catch(() => {});
      }
      const orig = btn.textContent;
      btn.textContent = 'COPIED';
      setTimeout(() => { btn.textContent = orig; }, 1400);
    });
  });

  if (refShown) {
    $('#ref').textContent = m.reference;
    $('#ref').hidden = false;
    $('#btn-ref').hidden = true;
    $('#ref-note').hidden = true;
  }
  $('#btn-ref').addEventListener('click', () => {
    state.refShown[m.id] = true;
    writeJson('hacklab.ref', state.refShown);
    $('#ref').textContent = m.reference;
    $('#ref').hidden = false;
    $('#btn-ref').hidden = true;
    $('#ref-note').hidden = true;
  });
  $('#btn-diff').addEventListener('click', () => {
    const box = $('#diff-box');
    if (!box.hidden) {
      box.hidden = true;
      return;
    }
    const ops = computeLineDiff(state.drafts[m.id] || '', m.reference || '');
    box.innerHTML = ops.map(([cls, ln]) =>
      '<div class="diff-ln ' + cls + '">' + esc(ln) + '</div>'
    ).join('');
    box.hidden = false;
  });

  if (pr && pr.results) {
    renderChecks(pr.results);
    const meta = $('#run-meta');
    meta.textContent = 'last check: ' + pr.passed + ' of ' + pr.total + ' passed';
    meta.className = pr.passed === pr.total ? 'good' : '';
  }

  $('#btn-run').addEventListener('click', runScript);
  $('#btn-check').addEventListener('click', runChecks);
  $('#btn-save').addEventListener('click', saveOnly);
  $('#btn-reload').addEventListener('click', reloadFile);
  $('#btn-starter').addEventListener('click', () => {
    if (state.busy) return;
    ta.value = m.starter;
    state.drafts[m.id] = m.starter;
    syncGutter();
    refreshOutline();
    const meta = $('#run-meta');
    meta.textContent = 'loaded clean starter scaffold (not saved until RUN or SAVE)';
    meta.className = '';
  });
}

/* ------------------------------------------------------------------ coach */
function renderCoach(tips) {
  const box = $('#coach');
  if (!box) return;
  if (!tips || !tips.length) {
    box.innerHTML = '';
    return;
  }
  let html = '';
  for (const t of tips) {
    const cls = t.kind === 'error' ? 'error' : (t.kind === 'info' ? 'info' : '');
    html += '<div class="coach-card ' + cls + '">' +
      '<div class="coach-title">COACH · ' + esc(t.title) + '</div>' +
      '<p>' + md(t.body) + '</p>' +
      '</div>';
  }
  box.innerHTML = html;
}

/* ------------------------------------------------------------------ hints */
function refreshHints() {
  const m = state.mod;
  const box = $('#hints');
  if (!box) return;
  const revealed = state.hints[m.id] || 0;
  let html = '';
  for (let i = 0; i < m.hints.length; i++) {
    if (i < revealed) {
      html += '<div class="hint"><b>HINT ' + (i + 1) + '</b>' + md(m.hints[i]) + '</div>';
    } else if (i === revealed) {
      html += '<button class="hint-btn" id="hint-next" type="button">' +
        '<span class="tag">HINT ' + (i + 1) + '</span> click to reveal</button>';
    }
  }
  box.innerHTML = html;
  const btn = $('#hint-next');
  if (btn) {
    btn.addEventListener('click', () => {
      state.hints[m.id] = (state.hints[m.id] || 0) + 1;
      writeJson('hacklab.hints', state.hints);
      refreshHints();
    });
  }
}

/* ------------------------------------------------------------------ outline */
function parseOutline(src) {
  const items = [];
  const lines = src.split('\n');
  for (let i = 0; i < lines.length; i++) {
    const m = /^(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(([^)]*)\)/.exec(lines[i]);
    if (m) { items.push({ name: m[1] + '()', line: i + 1 }); continue; }
    const c = /^class\s+([A-Za-z_]\w*)/.exec(lines[i]);
    if (c) items.push({ name: c[1], line: i + 1 });
  }
  return items;
}

function refreshOutline() {
  const box = $('#outline');
  const ta = $('#code');
  if (!box || !ta) return;
  const items = parseOutline(ta.value);
  if (!items.length) {
    box.innerHTML = '<span class="ol-empty">top-to-bottom script (no def functions needed yet)</span>';
    return;
  }
  let html = '<span class="ol-cap">MAP</span>';
  for (const it of items) {
    html += '<button class="ol-chip" type="button" data-line="' + it.line + '" title="jump to line ' + it.line + '">' +
      esc(it.name) + '<span>:' + it.line + '</span></button>';
  }
  box.innerHTML = html;
  box.querySelectorAll('.ol-chip').forEach((b) => {
    b.addEventListener('click', () => {
      const line = Number(b.dataset.line);
      const lines = ta.value.split('\n');
      let idx = 0;
      for (let i = 0; i < line - 1 && i < lines.length; i++) idx += lines[i].length + 1;
      ta.focus();
      ta.selectionStart = ta.selectionEnd = idx;
      const lh = parseFloat(getComputedStyle(ta).lineHeight) || 20;
      ta.scrollTop = Math.max(0, (line - 3) * lh);
      const gutter = $('#gutter');
      if (gutter) gutter.scrollTop = ta.scrollTop;
    });
  });
}

/* ------------------------------------------------------------------ quiz */
function quizState(m) {
  const n = (m.quiz || []).length;
  if (!Array.isArray(state.quiz[m.id]) || state.quiz[m.id].length !== n) {
    state.quiz[m.id] = new Array(n).fill(-1);
  }
  return state.quiz[m.id];
}

function refreshQuiz() {
  const m = state.mod;
  const box = $('#quiz');
  if (!box) return;
  if (!m.quiz || !m.quiz.length) {
    box.innerHTML = '<p class="muted">No quiz for this module yet.</p>';
    return;
  }
  const ans = quizState(m);
  let solved = 0;
  let html = '';
  for (let i = 0; i < m.quiz.length; i++) {
    const q = m.quiz[i];
    const chosen = ans[i];
    const isSolved = chosen === q.a;
    if (isSolved) solved++;
    html += '<div class="q"><p class="q-text">' + (i + 1) + '. ' + md(q.q) + '</p><div class="q-opts">';
    for (let k = 0; k < q.opts.length; k++) {
      let cls = 'opt';
      if (chosen === k && isSolved) cls += ' ok';
      else if (chosen === k && !isSolved) cls += ' no';
      html += '<button class="' + cls + '" type="button" data-q="' + i + '" data-k="' + k + '"' +
        (isSolved ? ' disabled' : '') + '>' + md(q.opts[k]) + '</button>';
    }
    html += '</div>';
    if (isSolved) html += '<p class="q-why">' + md(q.why) + '</p>';
    else if (chosen !== -1) html += '<p class="q-why bad">Not quite - re-read the hint in Lecture and try another.</p>';
    html += '</div>';
  }
  box.innerHTML = html;
  const score = $('#quiz-score');
  if (score) score.textContent = solved + ' of ' + m.quiz.length + ' answered correctly';
  box.querySelectorAll('.opt').forEach((btn) => {
    btn.addEventListener('click', () => {
      const qi = Number(btn.dataset.q);
      ans[qi] = Number(btn.dataset.k);
      writeJson('hacklab.quiz', state.quiz);
      syncProgressDisk(true);
      refreshQuiz();
    });
  });
}

/* ------------------------------------------------------------------ actions */
function setBusy(b) {
  state.busy = b;
  for (const id of ['#btn-run', '#btn-check', '#btn-save', '#btn-reload', '#btn-starter']) {
    const el = $(id);
    if (el) el.disabled = b;
  }
}

async function runScript() {
  if (state.busy || !state.mod) return;
  const m = state.mod;
  const meta = $('#run-meta');
  const term = $('#term');
  setBusy(true);
  meta.className = '';
  meta.textContent = 'running...';
  renderCoach([]);
  try {
    const res = await postJson('/api/run', {
      module: m.id, args: $('#args').value, code: state.drafts[m.id],
    });
    term.classList.remove('empty');
    let out = '$ python3 ' + (res.cmd || m.file) + '\n';
    if (res.stdout) out += res.stdout;
    if (res.stderr) out += (res.stdout ? '\n' : '') + '[stderr]\n' + res.stderr;
    if (res.timed_out) out += '\n[killed after 20s]';
    term.textContent = out.trimEnd() || '(no output)';
    if (res.timed_out) {
      meta.textContent = 'timed out after ' + res.seconds + 's';
      meta.className = 'bad';
    } else {
      meta.textContent = 'exit ' + res.rc + ' | ' + res.seconds + 's';
      meta.className = res.rc === 0 ? 'good' : 'bad';
    }
    renderCoach(res.coach || []);
    term.scrollTop = 0;
  } catch (e) {
    meta.textContent = 'run error: ' + e.message;
    meta.className = 'bad';
  } finally {
    setBusy(false);
  }
}

async function runChecks() {
  if (state.busy || !state.mod) return;
  const m = state.mod;
  const list = $('#checklist');
  const meta = $('#run-meta');
  setBusy(true);
  meta.className = '';
  meta.textContent = 'running ' + m.checks.length + ' checks...';
  list.innerHTML = '<li class="chk"><span class="chk-mark">...</span>' +
    '<span class="chk-label">running acceptance checks</span></li>';
  renderCoach([]);
  try {
    const res = await postJson('/api/check', {
      module: m.id, code: state.drafts[m.id],
    });
    state.progress[m.id] = { passed: res.passed, total: res.total, results: res.checks };
    writeJson('hacklab.progress', state.progress);
    syncProgressDisk(true);
    renderChecks(res.checks);
    renderCoach(res.passed === res.total ? [] : (res.coach || []));
    updateProgress();
    renderRail();
    meta.textContent = res.passed + ' of ' + res.total + ' checks passed';
    meta.className = res.passed === res.total ? 'good' : 'bad';
  } catch (e) {
    list.innerHTML = '';
    meta.textContent = 'check error: ' + e.message;
    meta.className = 'bad';
  } finally {
    setBusy(false);
  }
}

function renderChecks(checks) {
  const list = $('#checklist');
  if (!list) return;
  let html = '';
  for (const c of checks) {
    html += '<li class="chk ' + (c.ok ? 'ok' : 'fail') + '">' +
      '<span class="chk-mark">' + (c.ok ? 'PASS' : 'FAIL') + '</span>' +
      '<span class="chk-label">' + esc(c.label) + '</span>' +
      '<span class="chk-detail">' + esc(c.detail || '') + '</span>' +
      '</li>';
  }
  list.innerHTML = html;
  if (checks.length && checks.every((c) => c.ok)) {
    const next = neighborModule(1);
    if (next) {
      const li = document.createElement('li');
      li.className = 'next-row';
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'btn primary';
      b.id = 'btn-next';
      b.textContent = 'NEXT LESSON · ' + next.title + ' ->';
      b.addEventListener('click', () => selectModule(next.id));
      li.appendChild(b);
      list.appendChild(li);
    }
  }
}

async function saveOnly() {
  if (state.busy || !state.mod) return;
  const meta = $('#run-meta');
  setBusy(true);
  try {
    const res = await postJson('/api/save', {
      module: state.mod.id, content: state.drafts[state.mod.id],
    });
    meta.textContent = 'saved ' + res.path;
    meta.className = 'good';
  } catch (e) {
    meta.textContent = 'save error: ' + e.message;
    meta.className = 'bad';
  } finally {
    setBusy(false);
  }
}

async function reloadFile() {
  if (state.busy || !state.mod) return;
  const m = state.mod;
  const meta = $('#run-meta');
  try {
    const r = await fetch('/api/file?module=' + encodeURIComponent(m.id));
    const j = await r.json();
    state.drafts[m.id] = j.content;
    const ta = $('#code');
    ta.value = j.content;
    const gutter = $('#gutter');
    if (gutter) {
      const count = ta.value.split('\n').length;
      gutter.textContent = Array.from({ length: count }, (_, i) => i + 1).join('\n');
    }
    refreshOutline();
    meta.textContent = j.exists ? 'reloaded ' + j.path : 'no file yet - loaded starter scaffold';
    meta.className = '';
  } catch (e) {
    meta.textContent = 'reload error: ' + e.message;
    meta.className = 'bad';
  }
}

/* ------------------------------------------------------------------ toggles */
function setEli5Button() {
  const b = $('#eli5');
  b.textContent = state.eli5 ? 'ELI5: ON' : 'ELI5: OFF';
  b.setAttribute('aria-pressed', state.eli5 ? 'true' : 'false');
}

function toggleEli5() {
  state.eli5 = !state.eli5;
  try { localStorage.setItem('hacklab.eli5', state.eli5 ? '1' : '0'); } catch (e) { /* ignore */ }
  document.body.classList.toggle('tech', !state.eli5);
  setEli5Button();
  document.querySelectorAll('.concept dd').forEach((dd) => {
    dd.innerHTML = md(state.eli5 ? dd.dataset.eli5 : dd.dataset.tech);
  });
}

function setSplitButton() {
  const b = $('#btn-split');
  b.textContent = state.split ? 'SPLIT: ON' : 'SPLIT: OFF';
  b.setAttribute('aria-pressed', state.split ? 'true' : 'false');
}

function toggleSplit() {
  state.split = !state.split;
  try { localStorage.setItem('hacklab.split', state.split ? '1' : '0'); } catch (e) { /* ignore */ }
  document.body.classList.toggle('no-split', !state.split);
  setSplitButton();
}

boot();
