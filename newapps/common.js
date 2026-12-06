/* ===== 共通のしくみ（難しさ → 10問 → 結果）=====
   回答は2回まで：1回目で正解=〇(1点)、2回目で正解=△(0.5点)、2回まちがえる=×(0点)で正答を青で示す。
   各練習は APP（このファイルの前に定義）で、問題の作り方と画面を決める。 */
const $ = id => document.getElementById(id);
const shuffle = a => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
const sample = (a, n) => shuffle(a).slice(0, Math.max(0, n));
const randInt = n => Math.floor(Math.random() * n);
/* 「漢字[かな]」の書き方をふりがな付きにする／ふりがなを外す */
const R = s => String(s).replace(/([一-鿿々〆ヶ]+)\[([ぁ-ゖー]+)\]/g, '<ruby>$1<rt>$2</rt></ruby>');
const P = s => String(s).replace(/\[[ぁ-ゖー]+\]/g, '');
const fmt = n => Number.isInteger(n) ? String(n) : n.toFixed(1);
/* 職員が人ごとに決めた 問題数・選択肢の数・お題（個人別メニューの GG_FIX。決めていないときは難しさで決まる数） */
const PER = (() => {
  const f = window.GG_FIX && typeof window.GG_FIX === 'object' ? window.GG_FIX : {};
  const n = Math.floor(Number(f.n)), o = f.opts === '' || f.opts == null ? NaN : Math.floor(Number(f.opts));
  const lim = Math.floor(Number(f.limit));
  return { n: n >= 1 && n <= 30 ? n : 0, opts: o >= 0 && o <= 12 ? o : null,
    topics: Array.isArray(f.topics) ? f.topics.map(t => String(t)).filter(Boolean) : [],
    /* 利用者ごとの くわしい 設定（成績一覧の［詳細設定］）：答えられる回数（1＝1回だけ）・ヒント・制限時間（秒）・文字の大きさ */
    tries: Number(f.tries) === 1 ? 1 : 0, hint: f.hint === true, limit: [10, 20, 30, 45, 60].includes(lim) ? lim : 0, big: f.big === true,
    /* 指定の 宿題：職員が 1問ずつ えらんだ 問題（「難しさ:種類:問題の名前の しるし」の 一覧。成績一覧の 組み立てで 作る 一覧と 同じ）。
       pickx：1問ずつの 細かい 決め方（空白の 場所・カード など。'' は いつもどおり おまかせ） */
    ...(pk => ({ pick: pk.map(p => p[0]), pickx: pk.map(p => p[1]) }))((Array.isArray(f.pick) ? f.pick : [])
      .map((k, i) => [String(k), Array.isArray(f.pickx) ? String(f.pickx[i] == null ? '' : f.pickx[i]) : ''])
      .filter(p => /^(easy|normal|hard):[A-Za-z0-9_-]{0,20}:[0-9a-z]{1,8}$/.test(p[0]))
      .map(p => [p[0], /^[0-9A-Za-z.:_\-ぁ-ゖー]{0,40}$/.test(p[1]) ? p[1] : '']).slice(0, 30)) };
})();
/* 問題の 名前の しるし（FNV-1a。scripts/build_picks.js も この 計算を 使う） */
function ggHash(s) { let h = 0x811c9dc5; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(36); }
const SET_SIZE = PER.n || 10;
/* 選択肢の数：決められていれば min〜max の中で使う（その練習で作れる数まで） */
const optN = (def, min, max) => PER.opts == null ? def : Math.max(min, Math.min(max, PER.opts));
/* お題：決められていれば、その中から出す（keyOf でお題の名前を取り出す）。合うものがなければ null */
function topicPool(pool, keyOf) {
  if (!PER.topics.length) return null;
  const want = new Set(PER.topics);
  const got = pool.filter(x => want.has(keyOf(x)));
  return got.length ? got : null;
}
/* 少ないお題で問題数をうめるときは、まぜながら くり返す */
function fillTo(list, n) { let out = []; while (out.length < n && list.length) out = out.concat(shuffle(list)); return out.slice(0, n); }
const LEVELS = [
  { key:'easy',   name:'簡単[かんたん]', stars:1 },
  { key:'normal', name:'普通[ふつう]',   stars:2 },
  { key:'hard',   name:'難[むずか]しい', stars:3 },
];
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
};
const GO_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';

let S = null, locked = false;
let curType = APP.types ? store.get(APP.id + '.type', APP.types[0].key) : null;
if (APP.types && !APP.types.some(t => t.key === curType)) curType = APP.types[0].key;
/* 難しさの ない 練習では、結果の 画面の ボタンを「課題を えらぶ」に */
if (APP.nolv) { try { document.getElementById('home').innerHTML = R('課題[かだい]を えらぶ'); } catch (e) {} }
/* まちがえてよい回数（ふつうは2回目まで。APP.maxMiss で1回だけにもできる） */
const maxMiss = () => Math.min(APP.maxMiss ? APP.maxMiss(S.qs[S.i], lvOf(S.qs[S.i])) : 2, PER.tries === 1 ? 1 : 2);
if (PER.big) document.documentElement.classList.add('gg-big');   // 文字を 大きく
/* 施設のタブレットでは、練習している人ごとに さいこう点を分ける（メニューが GG_USER を知らせる） */
const WHO = (typeof window.GG_USER === 'string' && /^[A-Za-z0-9_-]{1,20}$/.test(window.GG_USER)) ? window.GG_USER : '';
/* 個人別メニュー：職員が決めた「難しさ・しゅるい」で開かれたときは、えらぶ画面を出さずに始める */
const FIX = (() => {
  const f = window.GG_FIX;
  if (!f || typeof f !== 'object') return null;
  const type = APP.types && APP.types.some(t => t.key === f.type) ? f.type : null;
  /* 難しさの ない 練習（APP.nolv）は、課題（しゅるい）が 決まって いれば すぐ 始める */
  if (APP.nolv) return type ? { lv: 'normal', type } : null;
  if (!LEVELS.some(l => l.key === f.lv)) return null;
  return { lv: f.lv, type };
})();
if (FIX && FIX.type) curType = FIX.type;
const toMenu = () => { try { if (window.parent && window.parent !== window) { window.parent.postMessage({ gg: 'menu' }, '*'); return true; } } catch (e) {} return false; };
const bestKey = (lv, type) => APP.id + (WHO ? '.' + WHO : '') + '.best.' + (type ? type + '.' : '') + lv;

/* ===== まちがえた問題の復習 =====
   1回目で まちがえた問題（×・△）を、この端末に 練習ごと・人ごとに ためる（名前は使わない。送らない）。
   復習や ふだんの練習で 1回で 正解（〇）したら、一覧から 消す。声で こたえる練習（APP.noReview）には 付けない */
const FK_MAX = 30, FK_SET = 10, FK_MIN = 5;   // 5問 たまったら 復習できる（それまでは「あと○問」と 出す）
const fkKey = () => APP.id + (WHO ? '.' + WHO : '') + '.fukushu';
const fkOn = () => !APP.noReview;
const fkList = () => { const a = store.get(fkKey(), []); return Array.isArray(a) ? a.filter(e => e && e.q && e.lv) : []; };
const fkLabel = (q, lv, type) => { let l = ''; try { l = APP.itemLabel ? String(APP.itemLabel(q, S) || '') : ''; } catch (e) {} return (type || '') + '|' + lv + '|' + (l || JSON.stringify(q).slice(0, 200)); };
function fkSave(q, lv, type, pt) {
  if (!fkOn()) return;
  let plain; try { plain = JSON.parse(JSON.stringify(q, (k, v) => k.startsWith('_') ? undefined : v)); } catch (e) { return; }
  const id = fkLabel(q, lv, type), list = fkList().filter(e => e.id !== id);
  if (pt < 1) list.push({ id, q: plain, lv, type: type || null, at: Date.now() });
  store.set(fkKey(), list.slice(-FK_MAX));
}
/* 復習の問題：同じ字の まぜ方を変えるなど、練習ごとに 作り直せるときは APP.remake で 作り直す */
function fkQs() {
  return fkList().slice(0, FK_SET).map(e => { let q = e.q; try { if (APP.remake) q = APP.remake(q, e.lv, e.type) || q; } catch (x) {} return Object.assign({}, q, { _fk: { lv: e.lv, type: e.type } }); });
}
const fkBtnHTML = (n, left) => `<span>${R('まちがえた 問題[もんだい]の 復習[ふくしゅう]')}</span><span class="fk-n">${left ? R('のこり ') : ''}${n}${R('問[もん]')}</span>`;
function renderFkBtns() {
  const all = fkOn() ? fkList().length : 0, n = all >= FK_MIN || (S && S.review && all) ? Math.min(all, FK_SET) : 0;
  [$('fkTitle'), $('fkResult')].forEach(b => { if (!b) return;
    if (n) { b.hidden = false; b.disabled = false; b.classList.remove('fk-wait'); b.innerHTML = fkBtnHTML(n, b.id === 'fkResult' && S && S.review); }
    else if (all) { b.hidden = false; b.disabled = true; b.classList.add('fk-wait'); b.innerHTML = `<span>${R(`まちがえた 問題[もんだい] ${all}問[もん]`)}</span><span class="fk-n">${R(`あと ${FK_MIN - all}問[もん] で 復習[ふくしゅう]`)}</span>`; }
    else b.hidden = true; });
  /* 復習のあとは「もう一度」を出さない（復習のボタンだけ） */
  if ($('again')) $('again').hidden = !!(S && S.review);
}
/* いまの問題の 難しさ・しゅるい（復習では 問題ごとに ちがう） */
const lvOf = q => (q && q._fk && q._fk.lv) || S.lv;

function show(id) {
  for (const s of ['title', 'quiz', 'result']) $(s).hidden = s !== id;
  window.scrollTo(0, 0);
}

function renderTitle() {
  if (APP.nolv) {
    /* 難しさの ない 練習：課題（しゅるい）を 大きな ボタンで 出し、押すと すぐ 始まる */
    $('typeBox').hidden = true;
    $('lvLabel').innerHTML = R(APP.typeLabel || '課題[かだい]を えらぶと はじまります');
    $('levels').innerHTML = APP.types.map(t => {
      const best = store.get(bestKey('normal', t.key), null);
      return `<button class="level" type="button" data-type="${t.key}"><span class="lv-name lv-task">${R(t.name)}</span>
        <span class="lv-info"><span class="lv-desc">${R(APP.levelDesc(null, t.key) || '')}</span>${best != null ? `<span class="lv-best">これまでの さいこう　${fmt(best)}点</span>` : ''}</span>
        <span class="lv-go" aria-hidden="true">${GO_SVG}</span></button>`;
    }).join('');
    renderFkBtns();
    return;
  }
  if (APP.types) {
    $('typeBox').hidden = false;
    $('typeLabel').innerHTML = '① ' + R(APP.typeLabel || 'しゅるいを えらぶ');
    $('lvLabel').innerHTML = '② ' + R('難[むずか]しさを えらぶと はじまります');
    $('types').innerHTML = APP.types.map(t =>
      `<button class="type" type="button" data-type="${t.key}" aria-pressed="${t.key === curType}">${R(t.name)}</button>`).join('');
  } else {
    $('lvLabel').innerHTML = R('難[むずか]しさを えらぶと はじまります');
  }
  renderFkBtns();
  $('levels').innerHTML = LEVELS.map(l => {
    const best = store.get(bestKey(l.key, curType), null);
    return `<button class="level" type="button" data-lv="${l.key}">
      <span class="lv-name">${R(l.name)}</span>
      <span class="lv-info">
        <span class="lv-stars">${'★'.repeat(l.stars)}<span>${'★'.repeat(3 - l.stars)}</span></span>
        <span class="lv-desc">${R(APP.levelDesc(l.key, curType))}</span>
        ${best != null ? `<span class="lv-best">これまでの さいこう　${fmt(best)}点</span>` : ''}
      </span>
      <span class="lv-go" aria-hidden="true">${GO_SVG}</span>
    </button>`;
  }).join('');
}

/* 指定の 宿題：えらばれた 問題を、えらばれた 順に 作る（同じ 練習の 問題の 作り方を くり返して さがす）。
   細かい 決め方（PER.pickx）が ある ときは、APP.fromSpec（その 決め方だけで 作る）か APP.applySpec（見つけた 問題を 決め方に 合わせる）を 使う。
   見つからなかった 問題の 数は PICK_MISS（成績に 付けて 送る） */
let PICK_MISS = 0;
function pickQs() {
  const cache = {}, out = [], keep = curType;
  PER.pick.forEach((k, i) => {
    const [lv, ty, h] = k.split(':'), sp = PER.pickx[i] || '';
    if (APP.types) curType = ty || APP.types[0].key;
    let q = null;
    if (sp && APP.fromSpec) { try { q = APP.fromSpec(lv, ty || null, sp) || null; } catch (e) { q = null; } }
    if (!q) {
      const c = cache[lv + ':' + ty] = cache[lv + ':' + ty] || { m: new Map(), n: 0 };
      while (!c.m.has(h) && c.n < 300) {
        c.n++; let qs = [];
        try { qs = APP.make(lv, APP.types ? curType : null) || []; } catch (e) { c.n = 300; }
        qs.forEach(q2 => { let l = ''; try { l = APP.itemLabel(q2); } catch (e) {} const hh = ggHash(l); if (l && !c.m.has(hh)) c.m.set(hh, q2); });
      }
      q = c.m.get(h) ? JSON.parse(JSON.stringify(c.m.get(h))) : null;
      if (q && sp && APP.applySpec) { try { q = APP.applySpec(q, sp, lv, ty || null) || q; } catch (e) {} }
    }
    if (q) out.push(Object.assign(q, { _fk: { lv, type: ty || null } }));
    else PICK_MISS++;
  });
  curType = keep;
  return out;
}
const PICKED = PER.pick.length ? pickQs() : [];
function start(lv, review) {
  if (lv === 'pick') {
    S = { lv: PICKED[0]._fk.lv, type: curType, baseType: curType, pick: true, qs: PICKED.map(q => Object.assign({}, q)), i: 0, res: [], t0: Date.now() };
  } else if (review) {
    const qs = fkQs(); if (!qs.length) return;
    S = { lv: qs[0]._fk.lv, type: curType, baseType: curType, review: true, qs, i: 0, res: [], t0: Date.now() };
  } else S = { lv, type: curType, qs: APP.make(lv, curType), i: 0, res: [], t0: Date.now() };
  document.querySelectorAll('.setn').forEach(e => { e.textContent = S.qs.length; });
  show('quiz');
  renderQ();
}

function renderQ() {
  const q = S.qs[S.i];
  S.errs = 0; locked = false;
  if ((S.review || S.pick) && APP.types) S.type = curType = q._fk.type || S.baseType;
  $('qno').textContent = (S.review ? '復習 ' : S.pick ? '宿題 ' : '') + (S.i + 1) + ' / ' + S.qs.length;
  $('bar').style.width = (S.i / S.qs.length * 100) + '%';
  fb('', '');
  $('next').hidden = true;
  $('instr').innerHTML = R(APP.instr(q, lvOf(q)));
  $('stage').innerHTML = ''; $('stage').className = 'stage';
  const ch = $('choices'); ch.innerHTML = ''; ch.className = 'choices'; ch.removeAttribute('style'); ch.removeAttribute('data-n');
  S.qt0 = Date.now(); S.wrong = []; S.hinted = false; S.late = false; S.qnote = '';   // qnote：練習が 記録に 足す ひとこと（「語頭音ヒントで」「聞き直し 2回」など）
  APP.render(q, lvOf(q), API);
  hintSetup();
  limitStart();
  window.scrollTo(0, 0);
}
/* ヒント：選択肢から 1つ 選ぶ 練習（choiceButtons）だけ。押すと まちがいの 選択肢を 1つ 消す。使った 問題は 正解でも △ */
function hintSetup() {
  const old = $('hintBtn'); if (old) old.remove();
  if (!PER.hint) return;
  const wrong = () => [...document.querySelectorAll('#choices .ch')].filter(b => b._ok === false && !b.disabled);
  if (wrong().length < 2) return;
  const h = document.createElement('button');
  h.type = 'button'; h.id = 'hintBtn'; h.className = 'hint-btn'; h.innerHTML = '💡 ' + R('ヒント');
  h.addEventListener('click', () => {
    if (locked) return;
    const w = wrong(); if (w.length < 2) { h.disabled = true; return; }
    const b = w[randInt(w.length)]; b.disabled = true; b.classList.add('hinted');
    S.hinted = true;
    if (wrong().length < 2) h.disabled = true;
  });
  $('choices').after(h);
}
/* 制限時間：時間が 来たら 答えを 見せて ×（記録は「時間切れ」） */
let limitTimer = 0;
function limitStart() {
  clearInterval(limitTimer);
  const bar = $('limitBar'); if (bar) bar.remove();
  if (!PER.limit) return;
  const el = document.createElement('div'); el.id = 'limitBar'; el.className = 'limit-bar'; el.innerHTML = '<i></i><span></span>';
  document.querySelector('.q-top').after(el);
  const t0 = Date.now(), L = PER.limit * 1000;
  const tick = () => {
    const left = Math.max(0, L - (Date.now() - t0));
    el.querySelector('i').style.width = (left / L * 100) + '%'; el.querySelector('span').textContent = 'のこり ' + Math.ceil(left / 1000) + '秒';
    el.classList.toggle('low', left < 5000);
    if (left <= 0) { clearInterval(limitTimer); if (!locked) { locked = true; S.late = true; try { APP.reveal(S.qs[S.i], lvOf(S.qs[S.i])); } catch (e) {} end(0); } }
  };
  tick(); limitTimer = setInterval(tick, 200);
}
/* 音の分析のための書き方：「た（2文字目は か）」「こ（順番ちがい・3文字目は こ）」「た（正しくは か）」
   （成績一覧の「音の分析」が読む。書き方を変えるときは parseWrong も直す） */
const missAt = (chosen, target, pos, order) => `${chosen}（${order ? '順番ちがい・' : ''}${pos != null ? (pos + 1) + '文字目は' : '正しくは'} ${target}）`;
/* まちがえて選んだものの名前（職員が「問題ごと」で見る） */
function optLabel(btn) {
  if (!btn) return '';
  try { if (APP.optLabel) { const v = APP.optLabel(btn._v, S.qs[S.i], btn); if (v) return String(v).slice(0, 20); } } catch (e) {}
  const c = btn.cloneNode(true); c.querySelectorAll('rt,rp').forEach(n => n.remove());
  const t = c.textContent.replace(/\s+/g, ' ').trim();
  if (t) return t.slice(0, 20);
  if (typeof btn._v === 'string' || typeof btn._v === 'number') return P(String(btn._v)).slice(0, 20);
  return (btn.getAttribute('aria-label') || '').slice(0, 20);
}

const API = {
  /* まちがい：1回目は「もう一度」、2回目で正答を示して終わり */
  miss(btn, label) {
    if (locked) return;
    S.errs++;
    try { const l = label || optLabel(btn); if (l) S.wrong.push(l); } catch (e) {}
    if (btn) { btn.classList.add('ng'); btn.disabled = true; }
    if (S.errs >= maxMiss()) {
      locked = true;
      try { APP.reveal(S.qs[S.i], lvOf(S.qs[S.i])); } catch (e) {}
      end(0);
    } else {
      mark('ng');
      fb('ng', R('もう一度[いちど] どうぞ'));
    }
  },
  /* 問題を最後まで正しく答えた */
  solve() { if (locked) return; locked = true; end(S.errs || S.hinted ? 0.5 : 1); },
  /* 点数を直接つけて終わる（1＝〇、0.5＝△、0＝×） */
  score(pt) { if (locked) return; locked = true; end(pt); },
  /* 途中の声かけ（例：あと 2つ） */
  note(html) { if (!locked) fb('', html); },
  get locked() { return locked; },
};

function fb(cls, html) { const f = $('fb'); f.className = 'fb' + (cls ? ' ' + cls : ''); f.innerHTML = html; }
function mark(kind) {
  const m = $('mark');
  m.className = 'mark ' + kind;
  m.firstElementChild.textContent = kind === 'ok' ? '〇' : kind === 'tri' ? '△' : '×';
  void m.offsetWidth;
  m.classList.add('show');
}
function end(pt) {
  clearInterval(limitTimer); { const b = $('limitBar'); if (b) b.classList.add('done'); } { const h = $('hintBtn'); if (h) h.disabled = true; }
  if (S.hinted && pt === 1) pt = 0.5;
  S.res.push(pt);
  try { const q = S.qs[S.i]; fkSave(q, lvOf(q), S.review ? q._fk.type : (APP.types ? S.type : null), pt); } catch (e) {}
  (S.det = S.det || [])[S.i] = { sec: Math.round((Date.now() - (S.qt0 || Date.now())) / 100) / 10, wrong: (S.wrong || []).slice(), hint: !!S.hinted, late: !!S.late, note: String(S.qnote || '').replace(/[／（）・]/g, ' ').slice(0, 30) };
  document.querySelectorAll('#choices button, #stage button').forEach(b => { b.disabled = true; });
  const custom = APP.fbText ? APP.fbText(S.qs[S.i], pt, lvOf(S.qs[S.i])) : null;
  if (custom) { mark(pt === 1 ? 'ok' : pt === 0.5 ? 'tri' : 'ng'); fb(pt === 1 ? 'ok' : pt === 0.5 ? 'tri' : 'ng', R(custom)); }
  else if (pt === 1) { mark('ok'); fb('ok', '〇 せいかい！'); }
  else if (pt === 0.5) { mark('tri'); fb('tri', '△ せいかい！（2回目）'); }
  else { mark('ng'); fb('ng', '× ' + R(APP.answerText(S.qs[S.i], lvOf(S.qs[S.i])))); }
  $('bar').style.width = ((S.i + 1) / S.qs.length * 100) + '%';
  const last = S.i >= S.qs.length - 1;
  $('next').innerHTML = last ? R('結果[けっか]を みる') : R('つぎの 問題[もんだい]へ');
  $('next').hidden = false;
  try { $('next').focus({ preventScroll: true }); $('next').scrollIntoView({ block: 'nearest' }); } catch (e) {}
  if (APP.onEnd) { try { APP.onEnd(S.qs[S.i], pt, lvOf(S.qs[S.i])); } catch (e) {} }
}

function finish() {
  const n = S.qs.length, score = S.res.reduce((a, b) => a + b, 0);
  if (S.review) { curType = S.baseType; $('rMeta').innerHTML = R('まちがえた 問題[もんだい]の 復習[ふくしゅう]'); }
  else if (S.pick) { curType = S.baseType; $('rMeta').innerHTML = R('宿題[しゅくだい]（' + n + '問[もん]）'); }
  else {
    const k = bestKey(S.lv, S.type), prev = store.get(k, null);
    if (prev == null || score > prev) store.set(k, score);
    const lvName = APP.nolv ? '' : LEVELS.find(l => l.key === S.lv).name;
    const tName = APP.types ? APP.types.find(t => t.key === S.type).name + (lvName ? '・' : '') : '';
    $('rMeta').innerHTML = R(tName + lvName);
  }
  if (S.pick) $('again').innerHTML = R(`もう一度[いちど]（同[おな]じ ${n}問[もん]）`);
  else if (!S.review) $('again').innerHTML = R(`もう一度[いちど]（べつの ${n}問[もん]）`);
  renderFkBtns();
  $('rStamp').textContent = score >= n * 0.9 ? '💮' : score >= n * 0.6 ? '🌸' : '🌱';
  $('rScore').innerHTML = `${n}点満点中 <b>${fmt(score)}</b> 点`;
  $('rMarks').innerHTML = S.res.map(r => r === 1 ? '<span class="o">〇</span>' : r === 0.5 ? '<span class="t">△</span>' : '<span class="x">×</span>').join('');
  report(score, n);
  if (APP.legend) $('rLegend').innerHTML = R(APP.legend);
  if (APP.onFinish) { try { APP.onFinish(); } catch (e) {} }
  $('rPraise').textContent = score >= n * 0.9 ? 'たいへん よく できました！' : score >= n * 0.6 ? 'よく がんばりました！' : 'ゆっくりで だいじょうぶです。';
  show('result');
}

/* 成績をメニュー（ことばの練習アプリ）へ渡す。個人用リンクで開いているときは、メニューが自動で送る */
/* 1問の しるし「難しさ:種類:名前の しるし」（指定の 宿題の 一覧 PICKDEF と 同じ 形）。
   成績に 付けて 送り、宿題・復習の 記録を ふだんの 難しさ・種類に 分けて 見られるように する。まぜるの ときは 問題の 種類（APP.qType） */
function qKeyOf(q) {
  let l = ''; try { l = APP.itemLabel ? String(APP.itemLabel(q, S) || '') : ''; } catch (e) {}
  if (!l) return '';
  let ty = '';
  if (APP.types) {
    ty = (q && q._fk && q._fk.type) || S.type || '';
    if (ty === 'mix') { try { ty = APP.qType ? String(APP.qType(q) || '') : ''; } catch (e) { ty = ''; } }
  }
  return lvOf(q) + ':' + ty + ':' + ggHash(l);
}
function report(score, n) {
  const mk = r => r === 1 ? '〇' : r === 0.5 ? '△' : '×';
  try {
    const lv = LEVELS.find(l => l.key === S.lv), ty = APP.types && !S.review && !S.pick ? APP.types.find(t => t.key === S.type) : null;
    window.parent.postMessage({
      gg: 'result', review: !!S.review, typeName: ty ? P(ty.name) : '', levelName: S.review ? '復習' : S.pick ? '宿題（指定 ' + n + '問）' : APP.nolv ? '' : P(lv.name), score, max: n,
      marks: S.res.map(mk).join(''),
      /* 問題ごと：「ことば〇（3.2秒）」「ほうき×（8.5秒・えらんだ：はし、ほし）」 */
      items: S.qs.map((q, i) => {
        let l = ''; try { l = APP.itemLabel ? APP.itemLabel(q, S) : ''; } catch (e) {}
        const d = S.det && S.det[i];
        let tg = ''; try { tg = APP.itemTarget ? String(APP.itemTarget(q) || '') : ''; } catch (e) {}
        const more = d ? '（' + d.sec + '秒' + (d.late ? '・時間切れ' : '') + (d.hint ? '・ヒント' : '') + (d.note ? '・' + d.note : '') + (tg ? '・ねらい：' + tg : '') + (d.wrong.length ? '・えらんだ：' + d.wrong.join('、') : '') + '）' : '';
        return String(l || ('問' + (i + 1))).replace(/[／]/g, '/') + mk(S.res[i]) + more;
      }),
      sec: Math.round((Date.now() - S.t0) / 1000),
      qk: S.qs.map(q => { try { return qKeyOf(q); } catch (e) { return ''; } }),
      pmiss: S.pick ? PICK_MISS : 0,
    }, '*');
  } catch (e) {}
}

/* 1つだけ正解がある選択肢（多くの練習で使う） */
function choiceButtons(opts, html, isRight, onRight) {
  const box = $('choices');
  box.dataset.n = opts.length;
  opts.forEach(o => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'ch'; b.innerHTML = '<span class="ch-in">' + html(o) + '</span>'; b._v = o; b._ok = !!isRight(o);   // _ok：ヒントで 消して よいか
    b.addEventListener('click', () => {
      if (locked || b.disabled) return;
      if (isRight(o)) { b.classList.add('ok'); if (onRight) onRight(o, b); API.solve(); }
      else API.miss(b);
    });
    box.appendChild(b);
  });
}
function revealChoice(isRight) {
  document.querySelectorAll('#choices .ch').forEach(b => { if (isRight(b._v)) b.classList.add('reveal'); });
}

/* ボタン */
$('types').addEventListener('click', e => {
  const b = e.target.closest('.type'); if (!b) return;
  curType = b.dataset.type; store.set(APP.id + '.type', curType); renderTitle();
  const nb = document.querySelector('.type[data-type="' + curType + '"]'); if (nb) nb.focus();
});
$('levels').addEventListener('click', e => { const b = e.target.closest('.level'); if (!b) return; if (APP.nolv) { curType = b.dataset.type; store.set(APP.id + '.type', curType); start('normal'); } else start(b.dataset.lv); });
$('next').addEventListener('click', () => { S.i++; if (S.i >= S.qs.length) finish(); else renderQ(); });
$('again').addEventListener('click', () => start(S.pick ? 'pick' : S.lv));
['fkTitle', 'fkResult'].forEach(id => { const b = $(id); if (b) b.addEventListener('click', () => start(null, true)); });
$('home').addEventListener('click', () => { if ((FIX || REVIEW_NOW || PICKED.length) && toMenu()) return; renderTitle(); show('title'); });
$('quit').addEventListener('click', () => { $('quitScrim').hidden = false; $('stay').focus(); });
$('stay').addEventListener('click', () => { $('quitScrim').hidden = true; });
$('leave').addEventListener('click', () => { $('quitScrim').hidden = true; clearInterval(limitTimer); S = null; if (APP.onQuit) { try { APP.onQuit(); } catch (e) {} } if ((FIX || REVIEW_NOW || PICKED.length) && toMenu()) return; renderTitle(); show('title'); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('quitScrim').hidden) $('quitScrim').hidden = true; });

/* メニューの「まちがえた 問題の 復習」から 開いたときは、10問を しないで すぐ 復習 */
const REVIEW_NOW = window.GG_REVIEW === true && fkOn() && fkList().length > 0;
if (REVIEW_NOW) {
  document.documentElement.classList.add('gg-fixed');
  $('home').innerHTML = 'メニューへ もどる';
  renderTitle(); start(null, true);
} else if (PICKED.length) {
  /* 指定の 宿題：えらばれた 問題だけを すぐに 始める */
  document.documentElement.classList.add('gg-fixed');
  $('home').innerHTML = 'メニューへ もどる';
  renderTitle(); start('pick');
} else if (FIX) {
  /* 決められた練習：結果の画面のボタンを「メニューへ もどる」にして、すぐに始める */
  document.documentElement.classList.add('gg-fixed');
  $('home').innerHTML = 'メニューへ もどる';
  renderTitle(); start(FIX.lv);
} else renderTitle();
