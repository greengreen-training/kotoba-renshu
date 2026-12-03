/* 声を 出そう（発声の 練習）：録音して、声の 長さ・大きさ・高さ・速さを その場で 返す。
   しゅるい：のばす声（最長発声持続時間）・大きな声（声の大きさ）・高い声 低い声（高さの幅）・パタカ（くりかえしの速さ）・まぜる。
   録音中は 声の大きさの メーターと 高さの 線が 動く。終わったら 録音を しらべて、目標に とどいたら〇、7割以上なら△、それより下は×。
   測るときは マイクの「大きさを 自動で そろえる」などを 切って 録る（REC.start の raw）。
   録った声は いつも メニューに 渡す（職員へ 送るかは メニューが「声も送る」を 確かめて 決める）。
   声を しらべる 計算は newapps/voice_analysis.js（成績一覧と 同じ もの） */
/*@@REC@@*/
/*@@VOICE@@*/

const HS_TYPES = { long:'のばす 声[こえ]', loud:'大[おお]きな 声[こえ]', pitch:'高[たか]い 声[こえ]・低[ひく]い 声[こえ]', pataka:'パ・タ・カ' };
/* 目標（課題ごとに 1つ。難しさは 分けない：松本さんの 決め 2026-12-01） */
const HS_GOAL = { long: 10, loud: -26, pitch: 6, pataka: 4.5 };   // 秒・dB（マイクの いちばん大きい音を 0）・半音・1秒に 何回
const HS_LOUD = ['はい', 'おはよう', 'ありがとう', 'こんにちは', 'いただきます', 'ただいま', 'おはよう ございます', 'ありがとう ございます', 'よろしく お願[ねが]いします',
  'いって きます', 'ごちそうさまでした', '今日[きょう]は いい 天気[てんき]ですね', 'お茶[ちゃ]を ください', '電話[でんわ]を かけて ください'];
const HS_VOWEL = ['あー', 'いー', 'うー', 'えー', 'おー'];
const HS_PTK = ['パ', 'タ', 'カ', 'パタカ'];
/* 問題数：職員が 決めた 数（PER.n）。決めないときは 6問（PER は 共通の しくみの 中なので、使う ときに 読む） */
const hsN = () => PER.n || 6;

function hsMake(type) {
  const T = type === 'mix' ? null : type, out = [];
  for (let i = 0, n = hsN(); i < n; i++) {
    const t = T || ['long', 'loud', 'pitch', 'pataka'][i % 4];
    if (t === 'long') out.push({ t, v: i === 0 ? 'あー' : HS_VOWEL[randInt(HS_VOWEL.length)] });
    else if (t === 'loud') out.push({ t, w: null });
    else if (t === 'pitch') out.push({ t, dir: i % 2 ? 'down' : 'up' });
    else out.push({ t, s: HS_PTK[i % HS_PTK.length] });
  }
  const words = shuffle(HS_LOUD); let k = 0;
  out.forEach(q => { if (q.t === 'loud') q.w = words[k++ % words.length]; });
  return type === 'mix' ? shuffle(out) : out;
}
const hsSay = q => q.t === 'long' ? `「${q.v}」と できるだけ 長[なが]く 声[こえ]を 出[だ]しましょう`
  : q.t === 'loud' ? `大[おお]きな 声[こえ]で 言[い]いましょう`
  : q.t === 'pitch' ? (q.dir === 'up' ? '「あー」と 低[ひく]い 声[こえ]から 高[たか]い 声[こえ]へ すべらせましょう' : '「あー」と 高[たか]い 声[こえ]から 低[ひく]い 声[こえ]へ すべらせましょう')
  : `「${q.s}」を 5秒[びょう]間[かん] くりかえして 言[い]いましょう`;
const HS_MAX = { long: 40, loud: 15, pitch: 15, pataka: 5 };   // 録音できる 長さ（秒）。パタカは 5秒で 数える

/* ---------- 録音を しらべる ---------- */
/* パタカ：声の 大きさの 山（となりの 谷より 6dB 以上 高く、70ミリ秒 以上 はなれた もの）を 数える */
function hsPeaks(V, A) {
  const db = V.db, hop = V.hop, n = db.length, sm = new Float32Array(n);
  for (let i = 0; i < n; i++) { let s = 0, c = 0; for (let k = -2; k <= 2; k++) if (db[i + k] != null) { s += db[i + k]; c++; } sm[i] = s / c; }
  const inS = t => A.segs.some(s => t >= s[0] - 0.02 && t <= s[1] + 0.02), peaks = [];
  for (let i = 1; i < n - 1; i++) {
    if (!(sm[i] >= sm[i - 1] && sm[i] > sm[i + 1]) || !inS(i * hop) || sm[i] < A.thr) continue;
    let l = sm[i], r = sm[i];
    for (let k = i - 1; k >= 0 && k > i - 30; k--) { l = Math.min(l, sm[k]); if (sm[k] > sm[i]) break; }
    for (let k = i + 1; k < n && k < i + 30; k++) { r = Math.min(r, sm[k]); if (sm[k] > sm[i]) break; }
    if (sm[i] - Math.max(l, r) < 6) continue;
    if (peaks.length && (i - peaks[peaks.length - 1]) * hop < 0.07) { if (sm[i] > sm[peaks[peaks.length - 1]]) peaks[peaks.length - 1] = i; continue; }
    peaks.push(i);
  }
  return peaks.length;
}
/* 1つの 録音（モノラルの 音の 並び）から、しゅるいごとの 値を 出す */
function hsMeasure(q, data, sr) {
  const A = analyzeVoice(data, sr);
  if (!A.segs.length) return { none: true };
  const V = voiceDetail(data, sr, A.segs), r = { loudMean: V.loud.mean, loudMax: V.loud.max, loudSd: V.loud.sd, f0: V.pitch.mean, f0Sd: V.pitch.sd, range: V.pitch.range, lo: V.pitch.lo, hi: V.pitch.hi, voiced: V.pitch.voiced };
  if (q.t === 'long') r.value = Math.max(...A.segs.map(s => s[1] - s[0]));
  else if (q.t === 'loud') r.value = V.loud.mean;
  else if (q.t === 'pitch') r.value = V.pitch.n >= 10 ? V.pitch.range : null;
  else { const c = hsPeaks(V, A), span = Math.max(0.5, A.end - A.onset); r.count = c; r.value = c / span; }
  return r;
}
function hsGrade(q, v) {
  if (v == null || isNaN(v)) return 0;
  const g = HS_GOAL[q.t];
  if (q.t === 'loud') return v >= g ? 1 : v >= g - 4 ? 0.5 : 0;     // 4dB 下 までは △
  return v >= g ? 1 : v >= g * 0.7 ? 0.5 : 0;
}
const hsFmt = (t, v) => v == null || isNaN(v) ? '—' : t === 'long' ? (Math.round(v * 10) / 10).toFixed(1) + '秒' : t === 'loud' ? Math.round(v) + 'dB' : t === 'pitch' ? (Math.round(v * 10) / 10).toFixed(1) + '半音' : (Math.round(v * 10) / 10).toFixed(1) + '回／秒';
const hsGoalTxt = t => { const g = HS_GOAL[t]; return t === 'long' ? g + '秒' : t === 'loud' ? g + 'dB' : t === 'pitch' ? g + '半音' : g + '回／秒'; };

/* ---------- 録音中の 表示（声の 大きさの メーターと 高さの 線） ---------- */
let hsLive = null;
function hsYin(buf, sr) {
  const tMin = Math.floor(sr / 500), tMax = Math.ceil(sr / 60), L = buf.length - tMax; if (L < 64) return NaN;
  const d = new Float32Array(tMax + 1);
  for (let tau = 1; tau <= tMax; tau++) { let a = 0; for (let i = 0; i < L; i += 2) { const x = buf[i] - buf[i + tau]; a += x * x; } d[tau] = a; }
  let run = 0; for (let tau = 1; tau <= tMax; tau++) { run += d[tau]; d[tau] = run ? d[tau] * tau / run : 1; }
  for (let tau = tMin + 1; tau < tMax - 1; tau++) if (d[tau] < 0.15) { while (tau + 1 < tMax && d[tau + 1] < d[tau]) tau++; return sr / tau; }
  return NaN;
}
function hsLiveStart(q, lv) {
  hsLiveStop();
  const st = REC.stream(); if (!st) return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext, ctx = new AC(), src = ctx.createMediaStreamSource(st), an = ctx.createAnalyser();
    an.fftSize = 4096; src.connect(an);
    const buf = new Float32Array(an.fftSize), cv = $('hsLive'), t0 = performance.now(), trail = [];
    let raf = 0;
    const draw = () => {
      an.getFloatTimeDomainData(buf);
      let s = 0; for (let i = 0; i < buf.length; i++) s += buf[i] * buf[i];
      const db = 10 * Math.log10(s / buf.length + 1e-12), f = db > -55 ? hsYin(buf, ctx.sampleRate) : NaN, t = (performance.now() - t0) / 1000;
      trail.push([t, f, db]); while (trail.length && trail[0][0] < t - 6) trail.shift();
      hsDrawLive(cv, q, lv, db, trail, t);
      raf = requestAnimationFrame(draw);
    };
    draw();
    hsLive = { stop() { cancelAnimationFrame(raf); try { src.disconnect(); ctx.close(); } catch (e) {} } };
  } catch (e) { hsLive = null; }
}
function hsLiveStop() { if (hsLive) { hsLive.stop(); hsLive = null; } }
function hsDrawLive(cv, q, lv, db, trail, t) {
  if (!cv) return;
  const w = cv.clientWidth || 320, h = cv.clientHeight || 190, dpr = window.devicePixelRatio || 1;
  if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
  const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h);
  /* 左：声の 大きさの メーター（-70〜0dB）。大きな声では 目標の 線 */
  const mx = 46, Y = v => h - 8 - (Math.max(-70, Math.min(0, v)) + 70) / 70 * (h - 16);
  g.fillStyle = '#e8efe3'; g.fillRect(8, 8, mx - 16, h - 16);
  const lv01 = (Math.max(-70, Math.min(0, db)) + 70) / 70;
  g.fillStyle = lv01 > 0.8 ? '#e08a1e' : '#43a047'; g.fillRect(8, Y(db), mx - 16, h - 8 - Y(db));
  if (q.t === 'loud') { const y = Y(HS_GOAL.loud); g.strokeStyle = '#c0392b'; g.lineWidth = 3; g.beginPath(); g.moveTo(4, y); g.lineTo(mx - 4, y); g.stroke(); }
  /* 右：声の 高さの 線（60〜500Hz、ここ6秒） */
  const x0 = mx + 8, ww = w - x0 - 8, F = f => h - 8 - Math.log(f / 60) / Math.log(500 / 60) * (h - 16), Tx = tt => x0 + ww - (t - tt) / 6 * ww;
  g.strokeStyle = '#e3eadf'; g.lineWidth = 1; g.font = '11px sans-serif'; g.fillStyle = '#8a958c';
  [100, 200, 400].forEach(f => { const y = F(f); g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 + ww, y); g.stroke(); g.fillText(f + 'Hz', x0 + 2, y - 2); });
  g.strokeStyle = '#2a78d6'; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); let pen = false;
  trail.forEach(([tt, f]) => { if (isNaN(f)) { pen = false; return; } const x = Tx(tt), y = F(f); if (pen) g.lineTo(x, y); else { g.moveTo(x, y); pen = true; } });
  g.stroke();
}

/* ---------- 画面 ---------- */
let hsTake = null, hsPlayer = null;
function hsStopPlay() { if (hsPlayer) { try { hsPlayer.pause(); } catch (e) {} hsPlayer = null; } }
function sendVoice(t, label) { if (!t || !t.blob) return; try { window.parent.postMessage({ gg: 'audio', blob: t.blob, mime: t.mime, dur: t.dur, label }, '*'); } catch (e) {} }
async function hsDecode(blob) {
  const AC = window.AudioContext || window.webkitAudioContext, ctx = new AC();
  try {
    const ab = await blob.arrayBuffer(), buf = await new Promise((res, rej) => { const p = ctx.decodeAudioData(ab, res, rej); if (p && p.then) p.then(res, rej); });
    const out = new Float32Array(buf.length);
    for (let c = 0; c < buf.numberOfChannels; c++) { const d = buf.getChannelData(c); for (let i = 0; i < d.length; i++) out[i] += d[i] / buf.numberOfChannels; }
    return { data: out, sr: buf.sampleRate };
  } finally { try { ctx.close(); } catch (e) {} }
}
/* 職員が 宿題で「声の モニター」に したとき：共通の しくみには 課題を 知らせず（題名の 画面で 止まる）、開いたら すぐ モニターへ */
const HS_FREE_FIX = (() => { try { const f = window.GG_FIX; if (f && f.type === 'free') { f.type = ''; return true; } } catch (e) {} return false; })();
const HS_LABEL = { long: 'のばす声', loud: '大きな声', pitch: '高さの幅', pataka: 'パタカ' };

const APP = {
  noReview: true,   // 声の 練習なので、まちがえた問題の復習は 付けない
  nolv: true,       // 難しさは 分けない。課題（しゅるい）を えらぶと すぐ 始まる
  id: 'gg.hassei',
  types: [{ key: 'free', name: '声[こえ]の モニター（自由[じゆう]に）' }].concat(Object.entries(HS_TYPES).map(([key, name]) => ({ key, name })), [{ key: 'mix', name: 'まぜる' }]),
  levelDesc(lv, type) {
    if (type === 'free') return '声[こえ]を 出[だ]すと 大[おお]きさ・高[たか]さ・声[こえ]の 質[しつ]が すぐ 出[で]ます（課題[かだい]なし）';
    const t = type && type !== 'mix' ? type : null;
    if (!t) return '4つの 課題[かだい]を まぜて';
    return { long: '「あー」と 長[なが]く', loud: 'ことばを 大[おお]きな 声[こえ]で', pitch: '低[ひく]い 声[こえ]から 高[たか]い 声[こえ]へ', pataka: '「パ」「タ」「カ」「パタカ」を くりかえす' }[t] + `　目標[もくひょう]：${hsGoalTxt(t)}`;
  },
  make(lv, type) { return hsMake(type && type !== 'free' ? type : 'long'); },
  instr(q) { return hsSay(q); },
  render(q, lv, api) {
    hsTake = null; hsStopPlay();
    $('stage').innerHTML = `<div class="hs-card">
        <p class="hs-word">${q.t === 'loud' ? R(q.w) : q.t === 'pataka' ? `「${q.s}」` : q.t === 'long' ? `「${q.v}」` : R(q.dir === 'up' ? '低[ひく]い → 高[たか]い' : '高[たか]い → 低[ひく]い')}</p>
        <p class="hs-goal">${R('目標[もくひょう]')}：<b>${hsGoalTxt(q.t)}</b></p>
        <div class="hs-big" id="hsBig" aria-live="polite"></div>
        <canvas class="hs-live" id="hsLive" aria-label="声の 大きさと 高さ"></canvas>
        <p class="hs-leg">${R('左[ひだり]：声[こえ]の 大[おお]きさ')}${q.t === 'loud' ? R('（赤[あか]い 線[せん]が 目標[もくひょう]）') : ''}　${R('右[みぎ]：声[こえ]の 高[たか]さ')}</p>
      </div>`;
    const box = $('choices');
    box.className = 'choices say';
    if (!REC.can) { box.innerHTML = `<p class="rec-state">${R(REC_ERR.unsupported)}</p>`; api.note(''); return; }
    box.innerHTML = `<div class="say-row"><button class="rec-btn" id="recBtn" type="button"><span class="ic" aria-hidden="true">●</span><span class="lb" id="recLb">${R('録音[ろくおん]する')}</span></button>
      <button class="play-btn" id="playBtn" type="button" hidden><span class="ic" aria-hidden="true">▶</span><span class="lb">${R('自分[じぶん]の 声[こえ]を 聞[き]く')}</span></button></div>
      <p class="rec-state" id="recState" aria-live="polite">${R(q.t === 'pataka' ? '押[お]すと 3・2・1 の あと 5秒[びょう] 録音[ろくおん]します' : '押[お]してから 声[こえ]を 出[だ]し、おわったら もう一度[いちど] 押[お]します')}</p>
      <div class="hs-res" id="hsRes" hidden></div>`;
    let lastVoice = 0, voiced = false, t0 = 0, watch = 0;
    const big = $('hsBig');
    const finish = async t => {
      clearInterval(watch); hsLiveStop();
      $('recBtn').classList.remove('on'); $('recLb').innerHTML = R('録音[ろくおん]する'); $('recBtn').disabled = true;
      if (!t) { $('recState').innerHTML = R('録音[ろくおん]できませんでした。もう一度[いちど] 押[お]して ください'); $('recBtn').disabled = false; return; }
      hsTake = t; sendVoice(t, `${HS_LABEL[q.t]}（${S.i + 1}問目）`);
      $('recState').innerHTML = R('声[こえ]を しらべて います…');
      let m;
      try { const d = await hsDecode(t.blob); m = hsMeasure(q, d.data, d.sr); } catch (e) { m = { none: true, err: true }; }
      q.res = m;
      const pt = m.none ? 0 : hsGrade(q, m.value);
      big.innerHTML = m.none ? '' : `<b>${hsFmt(q.t, m.value)}</b>`;
      $('hsRes').hidden = false; $('hsRes').innerHTML = hsFeedback(q, lv, m, pt);
      $('playBtn').hidden = false; $('recState').innerHTML = '';
      api.score(pt);
      $('playBtn').disabled = false;   // 採点の あとも 自分の 声は 聞ける
    };
    $('recBtn').addEventListener('click', async () => {
      if (api.locked) return;
      if (REC.busy()) { REC.stop(); return; }
      hsStopPlay();
      if (q.t === 'pataka') { $('recBtn').disabled = true; for (const k of [3, 2, 1]) { big.innerHTML = `<b class="cd">${k}</b>`; await new Promise(r => setTimeout(r, 800)); } $('recBtn').disabled = false; big.innerHTML = ''; }
      const ok = await REC.start({ raw: true, max: HS_MAX[q.t], onDone: finish,
        onError: e => { $('recState').innerHTML = R(REC_ERR[e] || REC_ERR.unsupported); } });
      if (!ok) return;
      $('recBtn').classList.add('on'); $('recLb').innerHTML = R(q.t === 'pataka' ? '録音中[ろくおんちゅう]' : 'おわったら 押[お]す');
      $('recState').innerHTML = R(q.t === 'pataka' ? 'どうぞ！ くりかえして 言[い]いましょう' : 'どうぞ！');
      hsLiveStart(q, lv);
      /* のばす声：秒を 大きく 出し、声が 1秒 とぎれたら 自動で 止める。大きな声・高さ：声の あと 2秒 だまったら 止める */
      t0 = performance.now(); voiced = false; lastVoice = t0;
      const an = (() => { try { const AC = window.AudioContext || window.webkitAudioContext, c = new AC(), s = c.createMediaStreamSource(REC.stream()), a = c.createAnalyser(); a.fftSize = 2048; s.connect(a); return { a, c, buf: new Float32Array(2048), done: false }; } catch (e) { return null; } })();
      const closeAn = () => { if (an && !an.done) { an.done = true; try { an.c.close().catch(() => {}); } catch (e) {} } };
      let vStart = 0;
      watch = setInterval(() => {
        const now = performance.now();
        if (q.t === 'pataka') { big.innerHTML = `<b class="cd">${Math.max(0, 5 - Math.floor((now - t0) / 1000))}</b>`; }
        if (!an || an.done) { if (!REC.busy()) clearInterval(watch); return; }
        an.a.getFloatTimeDomainData(an.buf); let s = 0; for (let i = 0; i < an.buf.length; i++) s += an.buf[i] * an.buf[i];
        const loud = 10 * Math.log10(s / an.buf.length + 1e-12) > -50;
        if (loud) { if (!voiced) vStart = now; voiced = true; lastVoice = now; }
        if (q.t === 'long' && voiced) big.innerHTML = `<b>${((lastVoice - vStart) / 1000).toFixed(1)}</b><small>${R('秒[びょう]')}</small>`;
        const quiet = now - lastVoice;
        if (voiced && ((q.t === 'long' && quiet > 1000) || ((q.t === 'loud' || q.t === 'pitch') && quiet > 2000))) { closeAn(); REC.stop(); }
        if (!REC.busy()) closeAn();
      }, 100);
    });
    $('playBtn').addEventListener('click', () => { if (!hsTake) return; hsStopPlay(); hsPlayer = new Audio(hsTake.url); hsPlayer.play().catch(() => {}); });
  },
  reveal() {},
  answerText(q) { return q.res && q.res.none ? '声[こえ]が 聞[き]こえませんでした' : '目標[もくひょう]に とどきませんでした'; },
  fbText(q, pt) { return pt === 1 ? '〇 目標[もくひょう] たっせい！' : pt === 0.5 ? '△ もう 少[すこ]し！' : q.res && q.res.none ? '× 声[こえ]が 聞[き]こえませんでした' : '× つぎは がんばりましょう'; },
  itemLabel(q) { return q.res && !q.res.none ? `${HS_LABEL[q.t]}${q.t === 'loud' ? '「' + P(q.w) + '」' : q.t === 'pataka' ? '「' + q.s + '」' : ''}：${hsFmt(q.t, q.res.value)}` : HS_LABEL[q.t] + '：声なし'; },
  legend: '〇 = 目標[もくひょう]に とどいた　△ = もう 少[すこ]し（7割[わり]以上[いじょう]）　× = とどかなかった',
  onQuit() { hsLiveStop(); hsStopPlay(); try { REC.stop(); } catch (e) {} },
};
/* 結果の ことば（失語症の方にも わかるように 短く） */
function hsFeedback(q, lv, m, pt) {
  if (m.none) return `<p class="hs-msg">${R('声[こえ]が 聞[き]こえませんでした。マイクに 近[ちか]づいて、もう少[すこ]し 大[おお]きな 声[こえ]で どうぞ')}</p>`;
  const lines = [];
  if (q.t === 'long') lines.push(`${hsFmt('long', m.value)} ${R('声[こえ]を のばせました')}`);
  if (q.t === 'loud') lines.push(`${R('声[こえ]の 大[おお]きさ')}：${hsFmt('loud', m.value)}${pt === 1 ? R('　大[おお]きな 声[こえ]が 出[で]ました') : R('　もう少[すこ]し 大[おお]きく')}`);
  if (q.t === 'pitch') lines.push(m.value == null ? R('声[こえ]の 高[たか]さが よく わかりませんでした') : `${R('高[たか]さの 幅[はば]')}：${hsFmt('pitch', m.value)}（${Math.round(m.lo)}〜${Math.round(m.hi)}Hz）`);
  if (q.t === 'pataka') lines.push(`${m.count}${R('回[かい]')}　${R('1秒[びょう]に')} ${(Math.round(m.value * 10) / 10).toFixed(1)}${R('回[かい]')}`);
  if (q.t === 'long' || q.t === 'pitch') {
    if (m.loudSd != null) lines.push(m.loudSd < 3 ? R('声[こえ]の 大[おお]きさが そろって いました') : R('声[こえ]の 大[おお]きさが ゆれて いました'));
  }
  if (q.t === 'long' && m.f0Sd != null) lines.push(m.f0Sd < 1 ? R('声[こえ]の 高[たか]さも そろって いました') : R('声[こえ]の 高[たか]さが ゆれて いました'));
  return `<p class="hs-msg">${lines.join('<br>')}</p><p class="hs-goal">${R('目標[もくひょう]')}：${hsGoalTxt(q.t)}</p>`;
}
/*@@VOICEMON@@*/
