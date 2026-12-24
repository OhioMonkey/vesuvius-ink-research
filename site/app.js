'use strict';
const main = document.getElementById('main');
const fresh = document.getElementById('fresh');
const NOT_YET = '<span class="notyet">not yet</span>';
let data = null, tag = '', shown = '';
const ui = { open: new Set(), step: null, labels: false, x: 50 };   // survives refreshes

/* ---------- small Markdown reader ---------- */
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function inline(s) {
  const keep = [];
  const hold = h => `\u0000${keep.push(h) - 1}\u0000`;
  s = s.replace(/`([^`]+)`/g, (_, c) => hold(`<code>${esc(c)}</code>`));
  s = s.replace(/!?\[([^\]]*)\]\(([^)\s]+)\)/g, (_, text, url) =>
    /^https:\/\//.test(url) ? hold(`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(text)}</a>`) : text);
  s = esc(s)
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/~~(.+?)~~/g, '<s>$1</s>')
    .replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>');
  while (/\u0000\d+\u0000/.test(s)) s = s.replace(/\u0000(\d+)\u0000/g, (_, i) => keep[i]);
  return s;
}
const cells = line => line.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
function table(rows) {
  const [head, , ...body] = rows.map(cells);
  return `<div class="scroll"><table><thead><tr>${head.map(c => `<th scope="col">${inline(c)}</th>`).join('')}</tr></thead><tbody>${
    body.map(r => `<tr>${r.map(c => `<td>${inline(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
function md(text) {
  const lines = (text || '').split('\n'), out = [];
  const item = /^\s*(?:[-*]|\d+\.)\s+/;
  for (let i = 0; i < lines.length;) {
    const l = lines[i];
    const take = test => { const got = []; while (i < lines.length && test(lines[i])) got.push(lines[i++]); return got; };
    if (!l.trim() || /^---+$/.test(l)) i++;
    else if (l.startsWith('```')) { i++; out.push(`<pre><code>${esc(take(x => !x.startsWith('```')).join('\n'))}</code></pre>`); i++; }
    else if (/^#+ /.test(l)) { out.push(`<h3>${inline(l.replace(/^#+ /, ''))}</h3>`); i++; }
    else if (l.startsWith('|')) { const rows = take(x => x.startsWith('|')); if (rows.length > 1) out.push(table(rows)); }
    else if (l.startsWith('>')) out.push(`<blockquote>${md(take(x => x.startsWith('>')).map(x => x.replace(/^>\s?/, '')).join('\n'))}</blockquote>`);
    else if (item.test(l)) {
      const kind = /^\s*\d/.test(l) ? 'ol' : 'ul';
      out.push(`<${kind}>${items(take(x => item.test(x) || /^\s+\S/.test(x)).join('\n')).map(t => `<li>${inline(t)}</li>`).join('')}</${kind}>`);
    } else out.push(`<p>${inline([lines[i++], ...take(x => x.trim() && !item.test(x) && !/^([|>#]|```)/.test(x))].join(' '))}</p>`);
  }
  return out.join('');
}
const items = text => (text || '').split('\n').reduce((a, l) => {
  const m = l.match(/^\s*(?:[-*]|\d+\.)\s+(.*)/);
  if (m) a.push(m[1]); else if (a.length && /^\s+\S/.test(l)) a[a.length - 1] += ' ' + l.trim();
  return a;
}, []);
/* Text under a heading, up to the next heading of the same or a higher level. */
function section(text, title) {
  const lines = (text || '').split('\n');
  const at = lines.findIndex(l => /^#+ /.test(l) && title.test(l.replace(/^#+ /, '')));
  if (at < 0) return null;
  const level = lines[at].match(/^#+/)[0].length;
  let end = lines.findIndex((l, i) => i > at && /^#+ /.test(l) && l.match(/^#+/)[0].length <= level);
  return lines.slice(at + 1, end < 0 ? undefined : end).join('\n').trim();
}
const quote = text => { const m = (text || '').match(/^>\s*(.+)$/m); return m ? m[1].replace(/\*\*/g, '').replace(/^Question:\s*/, '') : null; };
const has = n => data.images.includes(n);
const img = (n, alt, extra = '') => `<img src="/img/${esc(n)}" alt="${esc(alt)}" ${extra}>`;

/* ---------- facts from the files ---------- */
function status() {
  const text = data.status || '', parts = [];
  for (const chunk of text.split(/^## /m).slice(1)) {
    const name = chunk.split('\n')[0].trim();
    const p = { name, updated: (chunk.match(/\*\*Updated:\*\*\s*(.+)/) || [])[1] };
    for (const k of ['now', 'next', 'blocked', 'spent']) p[k] = items(section(chunk, new RegExp(`^${k}\\b`, 'i')));
    parts.push(p);
  }
  // Also accept the short form: "Now: ..."
  const flat = { name: '' };
  for (const k of ['now', 'next', 'blocked', 'spent'])
    flat[k] = [...text.matchAll(new RegExp(`^[-*\\s]*\\**${k}\\**:\\**\\s*(.+)$`, 'gim'))].map(m => m[1]);
  if (flat.now.length || flat.next.length) parts.unshift(flat);
  return parts;
}
function money() {
  const spent = new Map();
  const add = (k, v) => { k = k.toLowerCase(); spent.set(k, Math.max(spent.get(k) || 0, v)); };
  for (const m of (data.costs || '').matchAll(/limit for ([\w ]+?):[^\n]*?final cost:\s*\$([\d.]*\d)/gi)) add(m[1], +m[2]);
  for (const p of status()) for (const line of p.spent) {
    const m = line.replace(/\*/g, '').match(/^((?:run|step)\s*\d+)\b[^$]*\$([\d.]*\d)/i);
    if (m) add(m[1], +m[2]);
  }
  return { spent, total: [...spent.values()].reduce((a, b) => a + b, 0) };
}
const usd = n => '$' + (n % 1 ? n.toFixed(2) : n);

/* ---------- pages ---------- */
const pages = {
  home() {
    const q = quote(section(data.plan, /^question/i)) || quote(data.start);
    const parts = status(), many = parts.length > 1;
    const list = k => {
      const got = parts.filter(p => p[k].length);
      return got.length ? got.map(p => (many && p.name ? `<p class="who">${inline(p.name)}</p>` : '') +
        `<ul>${p[k].map((t, i) => `<li${i === 0 && k !== 'blocked' ? ' class="lead"' : ''}>${inline(t)}</li>`).join('')}</ul>`).join('') : `<p>${NOT_YET}</p>`;
    };
    const { spent, total } = money(), limit = data.config.limit_usd;
    const costTable = (data.costs || '').split(/\n\s*\n/).filter(b => /^\| *Date/.test(b.trim())).pop();
    const hero = 'previews/run-01/area_020000.png';
    return `<h1 class="question">${q ? esc(q) : NOT_YET}</h1>
      <p class="muted">The study: ${esc(data.config.study)}. The model: ${esc(data.config.model)}.</p>
      ${has(hero) ? `<figure class="strip"><div class="glow">${img(hero, 'Greek letters found by Tephra v0, glowing orange on dark papyrus')}</div>
        <figcaption>What Tephra v0 sees in one piece of Scroll 1. It trained on some of these letters, including ΓΕΙΝω. Color added.</figcaption></figure>` : ''}
      <div class="now">
        <section><h2>Happening now</h2>${list('now')}</section>
        <section><h2>Next step</h2>${list('next')}</section>
      </div>
      <section><h2>Waiting on</h2>${list('blocked')}</section>
      <section class="money"><h2>Money spent</h2>
        ${spent.size ? `<p class="big">${usd(total)} <small>of ${usd(limit)}</small></p>
        <div class="meter" role="meter" aria-label="Money spent" aria-valuemin="0" aria-valuemax="${limit}" aria-valuenow="${total}"><i style="width:${Math.min(100, total / limit * 100)}%"></i></div>
        <p class="small">${[...spent].sort().map(([k, v]) => `${esc(k[0].toUpperCase() + k.slice(1))}: ${usd(v)}`).join(' · ')}</p>` : `<p>${NOT_YET}</p>`}
        ${costTable ? `<details data-key="costs"><summary>Every entry in the cost log</summary>${md(costTable)}</details>` : ''}
      </section>`;
  },

  timeline() {
    const days = new Map();
    for (const chunk of (data.log || '').split(/^## /m).slice(1)) {
      const [head, ...rest] = chunk.split('\n');
      const m = head.match(/^(\d{4}-\d\d-\d\d)(?:,\s*(.*?(?:[AP]M|midnight|noon)))?\s*:?\s*(.*)$/);
      if (!m) continue;
      if (!days.has(m[1])) days.set(m[1], []);
      days.get(m[1]).push({ key: head, time: m[2] || '', title: m[3], body: rest.join('\n') });
    }
    const fixes = items(section(data.run01, /^what went wrong/i)).map(t => t.match(/^\*\*(.+?)\*\*\s*(.*)$/) || [0, t, '']);
    const wrong = /went wrong|\bfailed\b|\*\*problem|crashed|too slow/i;
    const entry = e => `<details class="entry" data-key="${esc(e.key)}"><summary><time>${esc(e.time)}</time><span class="t">${inline(e.title[0].toUpperCase() + e.title.slice(1))}</span>${
      wrong.test(e.title + e.body) ? '<span class="hit">Includes something that went wrong</span>' : ''}</summary><div class="body">${md(e.body)}</div></details>`;
    return `<h1>Timeline</h1><p>What we did each day, newest first. Tap an entry to read it. Times are Pacific.</p>
      ${days.size ? [...days].reverse().map(([d, list], i) => `<div class="row"><h2>${new Date(d + 'T12:00').toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })}</h2>${
        i ? '' : '<button id="all" type="button">Open all</button>'}</div>${list.reverse().map(entry).join('')}`).join('') : `<p>${NOT_YET}</p>`}
      <h2>Run 01: what went wrong, and what we did</h2>
      ${fixes.length ? `<ol class="fixes">${fixes.map(f => `<li><strong>${inline(f[1])}</strong><span>${inline(f[2])}</span></li>`).join('')}</ol>` : `<p>${NOT_YET}</p>`}`;
  },

  results() {
    const steps = data.images.map(n => n.match(/^previews\/run-01\/preview_(\d+)\.png$/)).filter(Boolean).map(m => m[1]);
    const last = steps[steps.length - 1];
    if (!steps.slice(0, -1).includes(ui.step)) ui.step = steps[0];
    const n = s => (+s).toLocaleString('en-US');
    const file = s => { const l = `previews/run-01/preview_${s}_labels.png`; return ui.labels && has(l) ? l : `previews/run-01/preview_${s}.png`; };
    const area = 'previews/run-01/area_020000_labels.png';
    const targets = ((data.step1 || '').match(/^\|.*\|$/gm) || []).map(cells).filter(r => /^w\d+$/.test(r[0]));
    const score = ([page, , target, , allowed]) => {
      const auc = data.scores[`pherc1447-${page}-native-rev`], ok = typeof auc === 'number', t = parseFloat(target);
      const pos = v => Math.max(0, Math.min(100, (v - .5) * 200));
      return `<div class="score"><h3>Page ${esc(page)}</h3>
        <p class="big">${ok ? auc.toFixed(4) : NOT_YET} <small>target ${esc(target)}</small></p>
        ${ok ? `<div class="meter" role="img" aria-label="Our AUC ${auc.toFixed(4)}, target ${esc(target)}" title="Ours ${auc.toFixed(4)}, target ${esc(target)}"><i style="width:${pos(auc)}%"></i><b style="left:${pos(t)}%"></b></div>
        <div class="ends"><span>0.5, guessing</span><span>1.0, perfect</span></div>
        <p class="small">${Math.abs(auc - t) <= parseFloat(allowed) ? 'Match' : 'No match'}. The difference is ${Math.abs(auc - t).toFixed(4)}; up to ${esc(allowed)} was allowed.</p>` : ''}</div>`;
    };
    const pic = p => { const f = `results/step-01/pherc1447-${p}-native-rev_vs_labels.png`; return has(f) ? `<figure>${img(f, `Page ${p}: Argus V3's ink map above, human labels below`, 'loading="lazy"')}<figcaption>Page ${p}. Top: what Argus V3 found. Bottom: the ink labels.</figcaption></figure>` : ''; };
    const pics2 = data.images.filter(x => /^results\/step-02/.test(x));
    return `<h1>Results</h1>
      <h2>Tephra v0, before and after training</h2>
      <p>The same piece of Scroll 1 at two points in training. White means the model thinks there is ink. Drag the line to compare.</p>
      ${steps.length > 1 ? `<div class="compare" style="--x:${ui.x}%">${img(file(last), `Ink map after ${n(last)} steps: clear Greek letters`)}<div class="top">${img(file(ui.step), `Ink map after ${n(ui.step)} steps`)}</div>
        <span class="l">${n(ui.step)} steps</span><span class="r">${n(last)} steps</span>
        <input type="range" min="0" max="100" value="${ui.x}" aria-label="Slide between early and finished training"></div>
        <div class="tools"><span class="small">Compare with</span>${steps.slice(0, -1).map(s => `<button type="button" data-step="${s}" aria-pressed="${s === ui.step}">${n(s)}</button>`).join('')}
        <button type="button" id="labels" aria-pressed="${ui.labels}">Label outlines</button></div>
        <p class="small">“Before” is the earliest saved picture, not an untrained model.</p>` : `<p>${NOT_YET}</p>`}
      <p><strong>Accuracy: ${NOT_YET}.</strong> Tephra v0 can't get a fair score, because no labelled letters were kept aside for a test. It is a practice model.</p>
      ${has(area) ? `<figure>${img(area, 'Larger area read by Tephra v0, with training labels outlined in red', 'loading="lazy"')}<figcaption>A larger area. Red outlines are the letters it trained on. Shapes with no outline had no label, and no expert has checked them.</figcaption></figure>` : ''}
      <h2>Step 1: can we get the same scores as Argus V3?</h2>
      <p>These are AUC scores for Argus V3, not for Tephra. We ran the author's model and code ourselves, on two pages of the scroll PHerc. 1447. The white line is the author's score.</p>
      ${targets.length ? `<div class="two">${targets.map(score).join('')}</div><div class="two pics">${targets.map(r => pic(r[0])).join('')}</div>` : `<p>${NOT_YET}</p>`}
      ${data.step2 ? `<h2>Step 2: blend or tune?</h2>${md(data.step2.replace(/^# .*\n/, ''))}<div class="two pics">${pics2.map(f => `<figure>${img(f, f.split('/').pop(), 'loading="lazy"')}<figcaption>${esc(f.split('/').pop())}</figcaption></figure>`).join('')}</div>`
        : `<section class="empty" style="margin-top:3.25rem"><h2>Step 2: blend or tune?</h2><p><strong>Empty for now.</strong> The scores will go here after the 30 training runs.</p>
        <div class="scroll"><table><thead><tr><th scope="col">Letters</th><th scope="col">Original</th><th scope="col">Normal training</th><th scope="col">50/50 blend</th></tr></thead><tbody>${['1', '3', 'All'].map(l => `<tr><th scope="row">${l}</th><td>not yet</td><td>not yet</td><td>not yet</td></tr>`).join('')}</tbody></table></div></section>`}`;
  },

  plan() {
    const todo = items(section(data.start, /^what to do next/i));
    const isDone = t => /^~~/.test(t);
    const done = todo.filter(isDone), left = todo.filter(t => !isDone(t));
    const li = (t, cls, mark, word) => `<li class="${cls}"><i role="img" aria-label="${word}">${mark}</i><span>${inline(t.replace(/~~/g, ''))}</span></li>`;
    const group = (name, html, note = '') => `<h2>${name}</h2>${note ? `<p class="small">${note}</p>` : ''}${html ? `<ul class="check">${html}</ul>` : `<p>${NOT_YET}</p>`}`;
    const guess = section(data.plan, /prediction/i);
    const locked = (data.plan || '').match(/^\*\*(Approved[^*]+)\*\*/m);
    const stages = ((section(data.start, /^status/i) || '').match(/^\|.*\|$/gm) || []);
    const changes = section(data.plan, /^later changes/i);
    return `<h1>Plan</h1>
      <div class="predict">${guess ? md(guess) : NOT_YET}<p class="small">My locked prediction. ${locked ? esc(locked[1]) : ''}</p></div>
      <p class="small">Changes since it was locked: ${changes ? inline(changes.replace(/\n+/g, ' ')) : NOT_YET}</p>
      ${group('Now', left.slice(0, 1).map(t => li(t, 'now-item', '', 'First open step')).join(''), 'The first step that isn\'t done yet. The home page says if anything is running.')}
      ${group('Next', left.slice(1).map(t => li(t, '', '', 'Not done')).join(''))}
      ${group('Done', done.map(t => li(t, 'done', '✓', 'Done')).join(''))}
      <h2>The big steps</h2>${stages.length > 2 ? table(stages) : `<p>${NOT_YET}</p>`}`;
  },

  learn() {
    const a = 'previews/run-01/preview_020000.png';
    return `<h1>Learn</h1><p>The four ideas behind this study, in simple words.</p>
      <section class="lesson"><div><h2>Ink detection</h2>
        <p>The scrolls were burned when Vesuvius erupted, and are too fragile to unroll. X-ray scans can look inside them, but the ink is very hard to see in a scan.</p>
        <p>An ink detection model looks at small pieces of the scan. For each spot, it answers one question: how likely is ink here? Put all the answers together and you get a picture. Bright spots are likely ink.</p>
        <p>Models can be wrong. Cracks and fibres can look like ink, so people still need to check the letters.</p></div>
        ${has(a) ? `<figure>${img(a, 'Ink map with bright Greek letters on black')}<figcaption>Tephra v0's picture of one piece of Scroll 1.</figcaption></figure>` : ''}</section>
      <section class="lesson"><div><h2>Fine-tuning</h2>
        <p>Fine-tuning means taking a model that already works and training it a little more on new examples.</p>
        <p>It's like a person who reads well learning one new handwriting. They don't start again from the alphabet. They practise on a few letters of the new style.</p>
        <p>The risk: with only a few letters, the model can learn those letters too closely and get worse at everything else.</p></div>
        <div><h3>A letter used for practice can't be the test</h3><p>A model does well on letters it has already seen. That doesn't show it can read new ones. A fair test uses letters it never trained on.</p></div></section>
      <section class="lesson"><div><h2>Blending</h2>
        <p>A model is a long list of numbers. Fine-tuning changes them. Blending takes the average of the old numbers and the new ones.</p>
        <p>The hope is to keep the old skill and still learn the new handwriting. In this study the main blend is exactly half and half, and it needs no extra training.</p></div>
        <div class="mix" role="img" aria-label="The blend is half original model and half normally trained model"><div>Original<i class="o"></i></div><div>Normal<i class="n"></i></div><div>Blend<i class="b"></i></div></div></section>
      <section class="lesson"><div><h2>AUC</h2>
        <p>AUC is a score for how well a model tells ink from blank papyrus.</p>
        <p>Pick one spot with ink and one blank spot, at random. AUC is the chance that the model gives the ink spot the higher score.</p>
        <p>AUC isn't the percentage of letters read correctly. A model can have a good AUC while its letters are still hard to read.</p></div>
        <div><div class="scale" aria-hidden="true"></div><div class="ends" style="margin-top:.5rem"><span>0.5<br>just guessing</span><span style="text-align:right">1.0<br>perfect</span></div></div></section>`;
  },

  credits() {
    const link = (u, t) => `<a href="${u}" target="_blank" rel="noopener noreferrer">${t}</a>`;
    const rows = list => `<dl>${list.map(([n, d]) => `<div><dt>${n}</dt><dd>${d}</dd></div>`).join('')}</dl>`;
    return `<h1>Credits</h1><p>This study stands on other people's work. Thank you to all of them.</p>
      <h2>What we build on</h2>${rows([
        [link('https://scrollprize.org', 'Vesuvius Challenge'), `The ${link('https://scrollprize.org/tutorial5', 'ink detection tutorial')}, the ${link('https://github.com/ScrollPrize/villa', 'villa code')} (MIT license), and the ${link('https://scrollprize.org/data', 'scroll scans and labels')} (CC BY-NC 4.0 unless noted otherwise). Tephra v0 is made from these.`],
        [link('https://huggingface.co/ruiconte/argus-v3', 'Argus V3'), `By ruiconte (MIT license). The starting model for steps 1 and 2, with its ${link('https://github.com/ruiconte/ink-swarm', 'training and scoring code')}.`],
        [link('https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces', 'PHerc. 1447 pages and labels'), 'By Youssef Nader (CC BY-NC 4.0). The two pages we test on.'],
        [link('https://github.com/DomRusso2/reader-v3', 'Reader V3'), 'By DomRusso2 (MIT license). Argus V3 was fine-tuned from it.'],
        [link('https://huggingface.co/datasets/domenicor046/reader-v2-labels', 'Reader v2 labels'), 'Published by domenicor046. Step 2 will use them for the old scrolls in the training mix.'],
      ])}
      <h2>Who tested these ideas first</h2>${rows([
        [link('https://github.com/lucaswiman/stichos/blob/experiments/EXPERIMENTS.md', 'stichos'), 'By lucaswiman. Tested 1, 3, 10 and about 50–100 letters before us.'],
        [link('https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md', 'Lilian Devarieux'), 'Compared 0, 6–7 and 13 real letters, and showed how to write down a test before running it.'],
        [link('https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md', 'Jonathan8520'), 'Tested a 50/50 blend on a new scroll with a 3D model.'],
        [link('https://github.com/DomRusso2/scribble-pu', 'ScribblePU'), 'By DomRusso2. Learns from thin lines on sure ink, and tested a half-and-half blend with Reader V3.'],
        [link('https://github.com/andreBurnt/stos-9um-3d-ink', 'andreBurnt'), 'Tested a half-and-half blend of a 3D model.'],
        [link('https://github.com/greenbrettmichael/vesuvius-3d-ink', 'greenbrettmichael'), 'Used 35/65 blends of tuned Argus V3 and Reader V3.'],
        [link('https://arxiv.org/abs/2109.01903', 'WiSE-FT paper'), 'Showed that mixing old and new weights kept more of the old skill in image models.'],
      ])}
      <h2>Whose lessons shaped our checks</h2>${rows([
        [link('https://github.com/khj1222/vesuvius-challenge', 'khj1222'), 'Tests of fine-tuning across scrolls, and of test areas that sit too close to training areas.'],
        [link('https://github.com/Alex55288/inkbench', 'inkbench'), 'By Alex55288. Tests of averaging models and of training too long.'],
        [link('https://huggingface.co/Nieuwlaar/ink9um-dense-native', 'Nieuwlaar'), 'Showed that a little data from one scroll can make a model worse.'],
      ])}`;
  },
};

/* ---------- drawing ---------- */
const page = () => pages[location.hash.slice(1)] ? location.hash.slice(1) : 'home';
function draw() {
  if (!data) return;
  const p = page();
  let html;
  try { html = pages[p](); }
  catch (e) { console.error(e); html = `<h1>This page couldn't be built</h1><p>A project file has a layout the site doesn't know. The other pages may still work.</p>`; }
  document.querySelectorAll('nav a').forEach(a => a.hash === '#' + p ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  document.title = (p === 'home' ? '' : p[0].toUpperCase() + p.slice(1) + ' · ') + data.config.study;
  if (html === shown) return;      // nothing changed: keep scroll and focus as they are
  shown = html;
  main.innerHTML = html;
  main.querySelectorAll('details').forEach(d => {
    d.open = ui.open.has(d.dataset.key);
    d.addEventListener('toggle', () => ui.open[d.open ? 'add' : 'delete'](d.dataset.key));
  });
  main.querySelectorAll('.body p, .body li').forEach(el => {
    const s = el.firstElementChild, label = s && s.matches('strong') && el.firstChild === s ? s.textContent : '';
    const kind = /went wrong|problem|^happened|too slow/i.test(label) ? 'wrong' : /\bfix\b|lesson/i.test(label) ? 'fixed' : '';
    if (kind) (el.matches('p') && el.textContent === label && el.nextElementSibling?.matches('ul') ? el.nextElementSibling : el).classList.add(kind);
    if (/\b93%/.test(el.textContent)) el.insertAdjacentHTML('beforeend', ' <span class="flag">(Measured on its own training letters. Not accuracy.)</span>');
  });
}
function go() { shown = ''; draw(); scrollTo(0, 0); }
addEventListener('hashchange', () => { if (location.hash !== '#main') { go(); main.focus({ preventScroll: true }); } });
main.addEventListener('input', e => { if (e.target.type === 'range') { ui.x = +e.target.value; e.target.parentElement.style.setProperty('--x', ui.x + '%'); } });
main.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.id === 'all') {
    const all = [...main.querySelectorAll('.entry')], open = all.some(d => !d.open);
    all.forEach(d => { d.open = open; });
    b.textContent = open ? 'Close all' : 'Open all';
    return;
  }
  const mark = b.id === 'labels' ? '#labels' : `[data-step="${b.dataset.step}"]`;
  if (b.id === 'labels') ui.labels = !ui.labels; else ui.step = b.dataset.step;
  draw();
  main.querySelector(mark)?.focus({ preventScroll: true });
});

/* ---------- refresh every 30 seconds, only while visible ---------- */
async function load() {
  try {
    const r = await fetch('/api/data', { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    const text = await r.text();
    if (text !== tag) { tag = text; data = JSON.parse(text); draw(); }
    const up = status().map(p => p.updated).filter(Boolean).sort().pop();
    fresh.textContent = `Files checked at ${new Date().toLocaleTimeString('en-US')}.${up ? ` Status written ${up}.` : ''}`;
  } catch {
    fresh.innerHTML = '<span class="lost">Can\'t reach the site\'s server. Start it with <code>python3 site/serve.py</code>.</span>';
    if (!data) main.innerHTML = '';
  }
}
load();
setInterval(() => { if (!document.hidden) load(); }, 30000);
document.addEventListener('visibilitychange', () => { if (!document.hidden) load(); });
