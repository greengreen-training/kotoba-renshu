/* 字を書こう（書字）：タブレットペン・指で 字を 書く。1字ずつ 大きな マスに 書く。
   種類：なぞり書き（うすい お手本の 上を なぞる）・見て書く（写字）・絵を見て書く・聞いて書く（書き取り）。
   なぞり書き・見て書く は お手本との 重なりで 自動に 〇△×（記録に「一致 82%」）。
   絵を見て書く・聞いて書く は こたえの 字と ならべて 見て、本人か 付きそいが 〇△× を つける（参考に「近さ 70%」を 出す）。
   難しさ：簡単＝ひらがな 1字・2字の ことば／普通＝2〜4字の ことば／難しい＝漢字の ことば。
   書いた 字は 端末の 中だけ（職員へは 送らない） */
/*@@PICWORDS@@*/
/* お手本の 字の 形（教科書体に 近い Klee One。読みこめない ときは ふつうの 字） */
(() => { try { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Klee+One:wght@600&display=swap'; document.head.appendChild(l); } catch (e) {} })();
const SJ_FONT = '"Klee One","BIZ UDPGothic","Hiragino Kaku Gothic ProN",sans-serif';
let sjFontReady = false;
try { document.fonts && document.fonts.load('600 40px "Klee One"', 'あ漢').then(f => { sjFontReady = !!(f && f.length); }).catch(() => {}); } catch (e) {}
const SJ_KANA = [...'あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん'];
const SJ_HIRA = s => /^[ぁ-ゖー]+$/.test(s);
const SJ_W2 = PW.filter(w => SJ_HIRA(w.yomi) && [...w.yomi].length === 2);
const SJ_W34 = PW.filter(w => SJ_HIRA(w.yomi) && [...w.yomi].length >= 3 && [...w.yomi].length <= 4);
const SJ_KANJI = PW.filter(w => /^[一-鿿]{1,2}$/.test(w.plain));
const SJ_N = 64;   // くらべる ときの 大きさ

/* ---------- 書いた 線 → 白黒の 点（N×N） ---------- */
function sjInk(strokes, N, lw) {
  const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d');
  g.strokeStyle = '#000'; g.fillStyle = '#000'; g.lineCap = g.lineJoin = 'round'; g.lineWidth = lw * N;
  strokes.forEach(st => { if (!st.length) return; g.beginPath(); g.moveTo(st[0][0] * N, st[0][1] * N); if (st.length === 1) { g.arc(st[0][0] * N, st[0][1] * N, lw * N / 2, 0, 7); g.fill(); return; } st.forEach(p => g.lineTo(p[0] * N, p[1] * N)); g.stroke(); });
  return sjMask(g, N);
}
function sjGlyph(ch, N) {
  const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d');
  g.fillStyle = '#000'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `600 ${Math.round(N * 0.8)}px ${SJ_FONT}`;
  g.fillText(ch, N / 2, N / 2 + N * 0.03);
  return sjMask(g, N);
}
function sjMask(g, N) { const d = g.getImageData(0, 0, N, N).data, m = new Uint8Array(N * N); for (let i = 0; i < N * N; i++) m[i] = d[i * 4 + 3] > 100 ? 1 : 0; return m; }
/* 大きさ・場所を そろえる（見て書く・絵・聞いて：マスの どこに 書いても よい） */
function sjNorm(m, N) {
  let x0 = N, y0 = N, x1 = -1, y1 = -1;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (m[y * N + x]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 < 0) return m;
  const w = x1 - x0 + 1, h = y1 - y0 + 1, sc = (N * 0.8) / Math.max(w, h), ox = (N - w * sc) / 2, oy = (N - h * sc) / 2, out = new Uint8Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const sx = Math.floor(x0 + (x - ox) / sc), sy = Math.floor(y0 + (y - oy) / sc); if (sx >= x0 && sx <= x1 && sy >= y0 && sy <= y1 && m[sy * N + sx]) out[y * N + x] = 1; }
  return out;
}
function sjDilate(m, N, r) {
  const out = new Uint8Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (m[y * N + x]) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { if (dx * dx + dy * dy > r * r) continue; const xx = x + dx, yy = y + dy; if (xx >= 0 && yy >= 0 && xx < N && yy < N) out[yy * N + xx] = 1; }
  return out;
}
/* 線を 1点の 太さに 細くする（Zhang-Suen）。お手本の 字の 太さと 書いた 線の 太さの ちがいを なくして くらべる */
function sjThin(m, N) {
  const a = Uint8Array.from(m), at = (x, y) => (x < 0 || y < 0 || x >= N || y >= N ? 0 : a[y * N + x]);
  for (let it = 0, ch = true; ch && it < 40; it++) {
    ch = false;
    for (const pass of [0, 1]) {
      const del = [];
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        if (!a[y * N + x]) continue;
        const p = [at(x, y - 1), at(x + 1, y - 1), at(x + 1, y), at(x + 1, y + 1), at(x, y + 1), at(x - 1, y + 1), at(x - 1, y), at(x - 1, y - 1)];
        const B = p.reduce((s2, v) => s2 + v, 0); if (B < 2 || B > 6) continue;
        let A = 0; for (let k = 0; k < 8; k++) if (!p[k] && p[(k + 1) % 8]) A++; if (A !== 1) continue;
        if (pass === 0 ? (p[0] * p[2] * p[4] || p[2] * p[4] * p[6]) : (p[0] * p[2] * p[6] || p[0] * p[4] * p[6])) continue;
        del.push(y * N + x);
      }
      if (del.length) { ch = true; del.forEach(i => { a[i] = 0; }); }
    }
  }
  return a;
}
/* お手本との 一致（0〜1）：お手本の 線を どれだけ 通ったか と、よけいな 線が 少ないか の 両方（細くした 線どうしで、少しの ずれは ゆるす） */
function sjScore(strokes, ch, norm) {
  if (!strokes || !strokes.some(s => s.length)) return 0;
  const N = SJ_N; let u = sjInk(strokes, N, 0.075), m = sjGlyph(ch, N);
  if (norm) { u = sjNorm(u, N); m = sjNorm(m, N); }
  u = sjThin(u, N); m = sjThin(m, N);
  const r = Math.round(N * 0.06), du = sjDilate(u, N, r), dm = sjDilate(m, N, r);
  let mt = 0, mh = 0, ut = 0, uh = 0;
  for (let i = 0; i < N * N; i++) { if (m[i]) { mt++; if (du[i]) mh++; } if (u[i]) { ut++; if (dm[i]) uh++; } }
  if (!mt || !ut) return 0;
  const rec = mh / mt, pre = uh / ut;
  return rec + pre ? 2 * rec * pre / (rec + pre) : 0;
}
/* 書いた 線を 小さく 描く（できた 字・こたえと ならべる） */
function sjThumb(strokes, px) {
  const c = document.createElement('canvas'), d = window.devicePixelRatio || 1; c.width = c.height = Math.round(px * d); c.style.width = c.style.height = px + 'px'; c.className = 'sj-th';
  const g = c.getContext('2d'); g.strokeStyle = '#1d2d25'; g.fillStyle = '#1d2d25'; g.lineCap = g.lineJoin = 'round'; g.lineWidth = 0.07 * c.width;
  (strokes || []).forEach(st => { if (!st.length) return; g.beginPath(); g.moveTo(st[0][0] * c.width, st[0][1] * c.width); st.forEach(p => g.lineTo(p[0] * c.width, p[1] * c.width)); if (st.length === 1) g.lineTo(st[0][0] * c.width + 0.5, st[0][1] * c.width); g.stroke(); });
  return c;
}
const SJ_TYPES = { trace: 'なぞり書[が]き', copy: '見[み]て 書[か]く（写字[しゃじ]）', name: '絵[え]を 見[み]て 書[か]く', dict: '聞[き]いて 書[か]く（書[か]き取[と]り）' };
const sjSay = t => { try { if (!('speechSynthesis' in window)) return; speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'ja-JP'; u.rate = 0.8; speechSynthesis.speak(u); } catch (e) {} };

const APP = {
  id: 'gg.shoji',
  typeLabel: '書[か]き方[かた]を えらぶ',
  types: Object.entries(SJ_TYPES).map(([key, name]) => ({ key, name })),
  levelDesc(lv, type) {
    const self = type === 'name' || type === 'dict';
    return { easy: self ? '2文字[もじ]の ことば（ひらがな）' : 'ひらがな 1文字[もじ]', normal: self ? '3〜4文字[もじ]の ことば（ひらがな）' : '2〜4文字[もじ]の ことば（ひらがな）', hard: '漢字[かんじ]の ことば（1〜2文字[もじ]）' }[lv];
  },
  make(lv, type) {
    const t = type || 'trace', n = PER.n || 5, self = t === 'name' || t === 'dict';
    if (!self && lv === 'easy') return sample(SJ_KANA, Math.min(n, SJ_KANA.length)).map(c => ({ t, target: c, chars: [c] }));
    const pool = lv === 'hard' ? SJ_KANJI : lv === 'easy' ? SJ_W2 : self ? SJ_W34 : SJ_W2.concat(SJ_W34);
    return sample(pool, Math.min(n, pool.length)).map(w => { const target = lv === 'hard' ? w.plain : w.yomi; return { t, target, chars: [...target], emo: w.emo, yomi: w.yomi, w: w.w }; });
  },
  instr(q) {
    return { trace: 'うすい 字[じ]の 上[うえ]を なぞって 書[か]きましょう', copy: '上[うえ]の 字[じ]を 見[み]て、マスに 書[か]きましょう',
      name: '絵[え]の ことばを マスに 書[か]きましょう', dict: '聞[き]こえた ことばを マスに 書[か]きましょう' }[q.t];
  },
  render(q, lv, api) {
    let i = 0, strokes = [], cur = null;
    q._ink = [];
    const self = q.t === 'name' || q.t === 'dict';
    $('stage').innerHTML = `<div class="sj">
      ${q.t === 'name' ? `<div class="sj-pic"><span class="emo" role="img" aria-label="絵">${pwPic(q.emo)}</span></div>` : ''}
      ${q.t === 'dict' ? `<button class="sj-listen" id="sjListen" type="button"><span class="emo" aria-hidden="true">🔊</span>${R('もう一度[いちど] 聞[き]く')}</button>` : ''}
      ${q.t === 'copy' ? `<div class="sj-model" lang="ja">${q.chars.map((c, k) => `<span data-k="${k}">${c}</span>`).join('')}</div>` : ''}
      <div class="sj-done" id="sjDone" aria-label="書いた 字"></div>
      <div class="sj-box" id="sjBox"><div class="sj-ghost" id="sjGhost" aria-hidden="true"></div><canvas class="sj-cv" id="sjCv"></canvas></div>
      <p class="sj-pos" id="sjPos"></p>
      <div class="sj-ans" id="sjAns" hidden></div>
    </div>`;
    const box = $('choices');
    box.className = 'choices sj-tools';
    box.innerHTML = `<button class="ch sj-b" id="sjUndo" type="button"><span class="ch-in">${R('1画[かく] もどす')}</span></button><button class="ch sj-b" id="sjClear" type="button"><span class="ch-in">${R('消[け]す')}</span></button><button class="ch sj-b sj-go" id="sjNext" type="button"></button>
      <div class="sj-judge" id="sjJudge" hidden><button class="ch sj-j jo" type="button" data-pt="1"><b>〇</b><span>${R('書[か]けた')}</span></button><button class="ch sj-j jt" type="button" data-pt="0.5"><b>△</b><span>${R('少[すこ]し ちがう')}</span></button><button class="ch sj-j jn" type="button" data-pt="0"><b>×</b><span>${R('書[か]けなかった')}</span></button></div>`;
    const cv = $('sjCv'), g = cv.getContext('2d');
    const size = () => { const r = cv.getBoundingClientRect(), d = window.devicePixelRatio || 1; cv.width = Math.max(1, Math.round(r.width * d)); cv.height = Math.max(1, Math.round(r.height * d)); draw(); };
    function draw() {
      g.clearRect(0, 0, cv.width, cv.height);
      g.strokeStyle = '#1d2d25'; g.fillStyle = '#1d2d25'; g.lineCap = g.lineJoin = 'round'; g.lineWidth = 0.075 * cv.width;
      strokes.forEach(st => { if (!st.length) return; g.beginPath(); g.moveTo(st[0][0] * cv.width, st[0][1] * cv.height); if (st.length === 1) { g.arc(st[0][0] * cv.width, st[0][1] * cv.height, g.lineWidth / 2, 0, 7); g.fill(); return; } st.forEach(p => g.lineTo(p[0] * cv.width, p[1] * cv.height)); g.stroke(); });
    }
    const pt = e => { const r = cv.getBoundingClientRect(); return [Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)), Math.min(1, Math.max(0, (e.clientY - r.top) / r.height))]; };
    cv.addEventListener('pointerdown', e => { if (api.locked || cv.dataset.off) return; e.preventDefault(); try { cv.setPointerCapture(e.pointerId); } catch (x) {} cur = [pt(e)]; strokes.push(cur); draw(); });
    cv.addEventListener('pointermove', e => { if (!cur) return; e.preventDefault(); const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e]; evs.forEach(ev => cur.push(pt(ev))); draw(); });
    const up = () => { cur = null; };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('pointerleave', up);
    const setup = () => {
      $('sjGhost').textContent = q.t === 'trace' ? q.chars[i] : '';
      $('sjPos').innerHTML = q.chars.length > 1 ? R(`${i + 1}文字目[もじめ] ／ ${q.chars.length}文字[もじ]`) : '';
      $('sjNext').innerHTML = '<span class="ch-in">' + (i < q.chars.length - 1 ? R('つぎの 字[じ]へ ▶') : self ? R('こたえを 見[み]る') : R('できた！')) + '</span>';
      document.querySelectorAll('.sj-model span').forEach(s => s.classList.toggle('now', Number(s.dataset.k) === i));
      strokes = []; draw();
    };
    $('sjUndo').addEventListener('click', () => { if (api.locked) return; strokes.pop(); draw(); });
    $('sjClear').addEventListener('click', () => { if (api.locked) return; strokes = []; draw(); });
    $('sjNext').addEventListener('click', () => {
      if (api.locked) return;
      if (!strokes.length) { api.note(R('マスに 書[か]いてから 押[お]して ください')); return; }
      q._ink[i] = strokes.map(s => s.map(p => [Math.round(p[0] * 1000) / 1000, Math.round(p[1] * 1000) / 1000]));
      $('sjDone').appendChild(sjThumb(q._ink[i], 46));
      if (i < q.chars.length - 1) { i++; setup(); api.note(''); return; }
      finish();
    });
    function finish() {
      const sc = q.chars.map((c, k) => sjScore(q._ink[k], c, q.t !== 'trace')), avg = sc.reduce((a, b) => a + b, 0) / sc.length, pc = Math.round(avg * 100);
      q._sc = pc; cv.dataset.off = '1';
      ['sjUndo', 'sjClear', 'sjNext'].forEach(id => { $(id).hidden = true; });
      const ans = $('sjAns'); ans.hidden = false;
      ans.innerHTML = `<div class="sj-cmp"><div><small>${R('書[か]いた 字[じ]')}</small><div class="sj-row" id="sjMine"></div></div><div><small>${R('お手本[てほん]')}</small><div class="sj-row sj-mod" lang="ja">${q.target}</div></div></div>
        <p class="sj-sc">${R(self ? 'お手本[てほん]との 近[ちか]さ（めやす）' : 'お手本[てほん]との 一致[いっち]')} <b>${pc}%</b></p>`;
      q._ink.forEach(st => $('sjMine').appendChild(sjThumb(st, q.chars.length > 2 ? 52 : 64)));
      if (q.t === 'dict' || q.t === 'name') sjSay(q.yomi || q.target);
      if (self) { $('sjJudge').hidden = false; api.note(R('お手本[てほん]と くらべて、〇△× を つけて ください')); return; }
      S.qnote = '一致 ' + pc + '%';
      api.score(avg >= 0.7 ? 1 : avg >= 0.5 ? 0.5 : 0);
    }
    $('sjJudge').addEventListener('click', e => { const b = e.target.closest('[data-pt]'); if (!b || api.locked) return; const p0 = Number(b.dataset.pt); S.qnote = '近さ ' + q._sc + '% 自分で' + (p0 === 1 ? '〇' : p0 === 0.5 ? '△' : '×'); api.score(p0); });
    if (q.t === 'dict') { $('sjListen').addEventListener('click', () => sjSay(q.yomi || q.target)); sjSay(q.yomi || q.target); }
    requestAnimationFrame(size); window.addEventListener('resize', size);
    setup();
  },
  reveal() {},
  fbText(q, pt) {
    if (q.t === 'name' || q.t === 'dict') return pt === 1 ? '〇 書[か]けました！' : pt === 0.5 ? '△ おしい！ お手本[てほん]を よく 見[み]て みましょう' : 'お手本[てほん]を 見[み]て、もう一度[いちど] 書[か]いて みましょう';
    return pt === 1 ? '〇 じょうずに 書[か]けました！（一致[いっち] ' + q._sc + '%）' : pt === 0.5 ? '△ もう少[すこ]し！（一致[いっち] ' + q._sc + '%）' : '× お手本[てほん]を よく 見[み]て 書[か]いて みましょう（一致[いっち] ' + q._sc + '%）';
  },
  answerText(q) { return 'こたえは 「' + q.target + '」 です'; },
  legend: '〇 = 書[か]けた（1点[てん]）　△ = 少[すこ]し ちがう（0.5点[てん]）　× = 書[か]けなかった（0点[てん]）',
  itemLabel: q => q.target,
  noReview: true,
};
