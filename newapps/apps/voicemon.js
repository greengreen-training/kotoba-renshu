/* ===== 声の モニター（声を 出そう の 中。課題では なく、自由に 声を 出して 細かく 見る） =====
   声を 出して いる 間：大きさ（dB）・高さ（Hz と 音名・セント）・続いて いる 声の 秒・ゆれ（直前 1秒）・
     高さの 線（音名の 目もり）・大きさの 線・スペクトログラム を その場で 出す。目標（高さの 範囲・大きさ）を 決めると 帯で 出る。
   とめると 録音を しらべて：続いた 声（いちばん 長い＝最長発声持続時間の 目安）・高さ（平均・幅・ゆれ）・大きさ・
     声の 質（ジッター・シマー・HNR・CPP）と 前回との ちがい、全体の グラフを 出す。
   記録は この 端末に 30回 まで（人ごと）。おわると 成績（点数なし）として メニューに 渡す。録った 声も 渡す（送るかは メニューが 決める）。
   計算は voice_analysis.js（voiceDetail・voiceQuality・spectrogram）。 */
const VM_MAX = 40;           // 1回に 録音できる 秒
const VM_WIN = 10;           // 線を 出す 長さ（秒）
const VM_NOTE = ['ド', 'ド#', 'レ', 'レ#', 'ミ', 'ファ', 'ファ#', 'ソ', 'ソ#', 'ラ', 'ラ#', 'シ'];
const VM_EN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
const vmMidi = f => 69 + 12 * Math.log2(f / 440);
const vmHz = m => 440 * Math.pow(2, (m - 69) / 12);
function vmNote(f) {
  if (!f || isNaN(f)) return null;
  const m = vmMidi(f), r = Math.round(m), c = Math.round((m - r) * 100), k = ((r % 12) + 12) % 12, o = Math.floor(r / 12) - 1;
  return { ja: VM_NOTE[k] + o, en: VM_EN[k] + o, cents: c };
}
const vmKey = () => 'gg.hassei' + (typeof WHO !== 'undefined' && WHO ? '.' + WHO : '') + '.vm';
const vmHist = () => { const a = store.get(vmKey() + '.hist', []); return Array.isArray(a) ? a : []; };
const vmGoal = () => Object.assign({ lo: 0, hi: 0, loud: 0 }, store.get(vmKey() + '.goal', {}) || {});
/* 生の 波形での 高さ（YIN。放物線で 1サンプルより 細かく） */
function vmYin(buf, sr) {
  const tMin = Math.floor(sr / 600), tMax = Math.min(Math.ceil(sr / 55), Math.floor(buf.length / 2)), L = buf.length - tMax;
  if (L < 128) return NaN;
  const d = new Float32Array(tMax + 2);
  for (let tau = 1; tau <= tMax + 1; tau++) { let a = 0; for (let i = 0; i < L; i++) { const x = buf[i] - buf[i + tau]; a += x * x; } d[tau] = a; }
  let run = 0; for (let tau = 1; tau <= tMax + 1; tau++) { run += d[tau]; d[tau] = run ? d[tau] * tau / run : 1; }
  for (let tau = tMin + 1; tau < tMax; tau++) if (d[tau] < 0.12) {
    while (tau + 1 < tMax && d[tau + 1] < d[tau]) tau++;
    const a = d[tau - 1], b = d[tau], c = d[tau + 1], den = a - 2 * b + c;
    return sr / (den ? tau + (a - c) / (2 * den) : tau);
  }
  return NaN;
}
const vmSd = a => { if (a.length < 2) return null; const m = a.reduce((x, y) => x + y, 0) / a.length; return Math.sqrt(a.reduce((x, y) => x + (y - m) * (y - m), 0) / (a.length - 1)); };
const vmMed = a => { if (!a.length) return NaN; const s = a.slice().sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
const f1 = v => v == null || isNaN(v) ? '—' : (Math.round(v * 10) / 10).toFixed(1);
const f2 = v => v == null || isNaN(v) ? '—' : (Math.round(v * 100) / 100).toFixed(2);

const VM = {
  el: null, live: null, take: null, player: null, takes: [], fromFix: false, t0: 0,
  html() {
    return `<section class="vm" id="vmScreen" hidden>
      <div class="vm-head"><h2>${R('声[こえ]の モニター')}</h2>
        <p>${R('声[こえ]を 出[だ]すと、大[おお]きさ・高[たか]さ・声[こえ]の 質[しつ]が すぐ 出[で]ます。のばした「あー」が いちばん 正確[せいかく]です。')}</p></div>
      <div class="vm-tiles">
        <div class="vm-tile"><span class="vm-k">${R('大[おお]きさ')}</span><b id="vmDb">—</b><span class="vm-u">dB</span><span class="vm-bar"><i id="vmDbBar"></i></span></div>
        <div class="vm-tile"><span class="vm-k">${R('高[たか]さ')}</span><b id="vmHz">—</b><span class="vm-u">Hz</span><span class="vm-note" id="vmNote">&nbsp;</span></div>
        <div class="vm-tile"><span class="vm-k">${R('続[つづ]いている 声[こえ]')}</span><b id="vmRun">0.0</b><span class="vm-u">${R('秒[びょう]')}</span><span class="vm-note" id="vmLong">${R('いちばん 長[なが]い')} 0.0${R('秒[びょう]')}</span></div>
      </div>
      <p class="vm-stab" id="vmStab">&nbsp;</p>
      <div class="vm-cvs">
        <div class="vm-cv"><span class="vm-cl">${R('高[たか]さ（音[おと]の 名前[なまえ]）')}</span><canvas id="vmPitch"></canvas></div>
        <div class="vm-cv"><span class="vm-cl">${R('大[おお]きさ（dB）')}</span><canvas id="vmLoud"></canvas></div>
        <div class="vm-cv"><span class="vm-cl">${R('スペクトログラム（0〜4000Hz・こいほど 強[つよ]い）')}</span><canvas id="vmSpec"></canvas></div>
      </div>
      <div class="say-row vm-btns">
        <button class="rec-btn" id="vmRec" type="button"><span class="ic" aria-hidden="true">●</span><span class="lb" id="vmRecLb">${R('はじめる')}</span></button>
        <button class="play-btn" id="vmPlay" type="button" hidden><span class="ic" aria-hidden="true">▶</span><span class="lb">${R('自分[じぶん]の 声[こえ]を 聞[き]く')}</span></button>
      </div>
      <p class="rec-state" id="vmState" aria-live="polite">${R('「はじめる」を 押[お]して 声[こえ]を 出[だ]します（' + VM_MAX + '秒[びょう]まで）')}</p>
      <details class="vm-goal" id="vmGoalBox"><summary>${R('目標[もくひょう]を 決[き]める（高[たか]さの 範囲[はんい]・大[おお]きさ）')}</summary>
        <div class="vm-grow"><label>${R('高[たか]さ')}：<select id="vmGLo"></select> 〜 <select id="vmGHi"></select></label>
          <label>${R('大[おお]きさ')}：<select id="vmGLoud"></select></label></div>
        <p class="vm-small">${R('決[き]めた 範囲[はんい]は 線[せん]の 上[うえ]に 緑[みどり]の 帯[おび]で 出[で]ます。dB は マイクの いちばん 大[おお]きい 音[おと]を 0 と した 目安[めやす]です（端末[たんまつ]で 変[か]わります）。')}</p></details>
      <div class="vm-res" id="vmRes" hidden></div>
      <div class="vm-hist" id="vmHist"></div>
      <div class="say-row"><button class="cue-btn" id="vmEnd" type="button"><span class="lb">${R('おわる')}</span></button></div>
    </section>`;
  },
  mount() {
    if (this.el) return;
    $('title').insertAdjacentHTML('afterend', this.html());
    this.el = $('vmScreen');
    const opt = (sel, list, v) => { sel.innerHTML = list.map(([k, l]) => `<option value="${k}"${String(k) === String(v) ? ' selected' : ''}>${l}</option>`).join(''); };
    const notes = [[0, R('決[き]めない')]].concat(Array.from({ length: 49 }, (_, i) => 36 + i).map(m => [m, `${VM_NOTE[m % 12]}${Math.floor(m / 12) - 1}（${Math.round(vmHz(m))}Hz）`]));
    const g = vmGoal();
    opt($('vmGLo'), notes, g.lo); opt($('vmGHi'), notes, g.hi);
    opt($('vmGLoud'), [[0, R('決[き]めない')]].concat([-45, -40, -35, -30, -26, -22, -18, -14, -10].map(d => [d, d + 'dB ' + R('以上[いじょう]')])), g.loud);
    ['vmGLo', 'vmGHi', 'vmGLoud'].forEach(id => $(id).addEventListener('change', () => {
      store.set(vmKey() + '.goal', { lo: Number($('vmGLo').value), hi: Number($('vmGHi').value), loud: Number($('vmGLoud').value) });
      this.drawIdle();
    }));
    $('vmRec').addEventListener('click', () => this.toggle());
    $('vmPlay').addEventListener('click', () => { if (!this.take) return; this.stopPlay(); this.player = new Audio(this.take.url); this.player.play().catch(() => {}); });
    $('vmEnd').addEventListener('click', () => this.close());
    $('vmHist').addEventListener('click', e => { const b = e.target.closest('[data-vmclr]'); if (b && confirm('この 端末の 記録を 消しますか？')) { store.set(vmKey() + '.hist', []); this.renderHist(); } });
  },
  open(fromFix) {
    this.mount(); this.fromFix = !!fromFix; this.takes = []; this.t0 = Date.now();
    ['title', 'quiz', 'result'].forEach(id => { const e = $(id); if (e) e.hidden = true; });
    this.el.hidden = false; $('vmRes').hidden = true; $('vmPlay').hidden = true;
    if (!REC.can) { $('vmRec').disabled = true; $('vmState').innerHTML = R(REC_ERR.unsupported); }
    this.renderHist(); this.drawIdle();
    window.scrollTo(0, 0);
  },
  close() {
    if (REC.busy()) REC.stop();
    this.stopLive(); this.stopPlay(); try { REC.release(); } catch (e) {}
    this.report();
    this.el.hidden = true;
    if (this.fromFix && toMenu()) return;
    renderTitle(); show('title');
  },
  stopPlay() { if (this.player) { try { this.player.pause(); } catch (e) {} this.player = null; } },
  /* ---------- 録音と その場の 表示 ---------- */
  async toggle() {
    if (REC.busy()) { REC.stop(); return; }
    this.stopPlay();
    const ok = await REC.start({ raw: true, max: VM_MAX,
      onTick: s => { $('vmState').innerHTML = R('録音中[ろくおんちゅう]') + ` <b>${s}</b> / ${VM_MAX}` + R('秒[びょう]') + '　' + R('おわったら もう一度[いちど] 押[お]す'); },
      onDone: t => this.done(t),
      onError: e => { $('vmState').innerHTML = R(REC_ERR[e] || REC_ERR.unsupported); this.idleBtn(); } });
    if (!ok) return;
    $('vmRec').classList.add('on'); $('vmRecLb').innerHTML = R('とめる'); $('vmRes').hidden = true;
    this.startLive();
  },
  idleBtn() { $('vmRec').classList.remove('on'); $('vmRecLb').innerHTML = R('もう一度[いちど]'); $('vmRec').disabled = false; },
  startLive() {
    this.stopLive();
    const st = REC.stream(); if (!st) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext, ctx = new AC(), src = ctx.createMediaStreamSource(st), an = ctx.createAnalyser();
      an.fftSize = 2048; an.smoothingTimeConstant = 0; src.connect(an);
      const sr = ctx.sampleRate, buf = new Float32Array(an.fftSize), spec = new Float32Array(an.frequencyBinCount);
      const L = { ctx, src, an, sr, buf, spec, t0: performance.now(), tr: [], runStart: -1, lastV: -1, longest: 0, frame: 0, floor: -60, sp: null, raf: 0, fs: [] };
      const loop = () => {
        const t = (performance.now() - L.t0) / 1000;
        an.getFloatTimeDomainData(buf);
        let s = 0; for (let i = 0; i < buf.length; i++) s += buf[i] * buf[i];
        const db = 10 * Math.log10(s / buf.length + 1e-12);
        /* まわりの 音の 大きさ（ゆっくり 下がり、すぐには 上がらない） */
        L.floor = db < L.floor ? db : L.floor + (db - L.floor) * 0.002;
        let f = NaN;
        if (db > Math.max(-62, L.floor + 10) && (L.frame++ & 1) === 0) f = vmYin(buf, sr);
        else if (L.tr.length && db > Math.max(-62, L.floor + 10)) f = L.tr[L.tr.length - 1][1];
        if (!isNaN(f)) { L.fs.push(f); if (L.fs.length > 5) L.fs.shift(); const m = vmMed(L.fs); if (Math.abs(12 * Math.log2(f / m)) > 7) f = m; } else L.fs = [];
        L.tr.push([t, f, db]); while (L.tr.length && L.tr[0][0] < t - VM_WIN) L.tr.shift();
        /* 続いて いる 声（0.15秒 までの とぎれは つなぐ） */
        if (!isNaN(f)) { if (L.runStart < 0 || t - L.lastV > 0.15) L.runStart = t; L.lastV = t; }
        const run = L.runStart >= 0 && t - L.lastV <= 0.15 ? L.lastV - L.runStart : 0;
        if (run > L.longest) L.longest = run;
        an.getFloatFrequencyData(spec);
        this.paintLive(L, t, db, f, run);
        L.raf = requestAnimationFrame(loop);
      };
      this.live = L; loop();
    } catch (e) { this.live = null; }
  },
  stopLive() { const L = this.live; if (!L) return; cancelAnimationFrame(L.raf); try { L.src.disconnect(); L.ctx.close(); } catch (e) {} this.live = null; },
  paintLive(L, t, db, f, run) {
    $('vmDb').textContent = db > -90 ? Math.round(db) : '—';
    $('vmDbBar').style.width = Math.max(0, Math.min(100, (db + 70) / 70 * 100)) + '%';
    const g = vmGoal();
    $('vmDbBar').className = g.loud && db >= g.loud ? 'ok' : db > -8 ? 'hot' : '';
    const nt = vmNote(f);
    $('vmHz').textContent = isNaN(f) ? '—' : Math.round(f);
    $('vmNote').innerHTML = nt ? `${nt.ja}（${nt.en}）<small>${nt.cents >= 0 ? '+' : ''}${nt.cents}セント</small>` : '&nbsp;';
    $('vmRun').textContent = run.toFixed(1);
    $('vmLong').innerHTML = R('いちばん 長[なが]い') + ' ' + L.longest.toFixed(1) + R('秒[びょう]');
    /* ゆれ（直前 1秒）：高さは 半音、大きさは dB の 標準偏差 */
    const last = L.tr.filter(x => x[0] > t - 1), fv = last.filter(x => !isNaN(x[1])).map(x => 12 * Math.log2(x[1] / 100)), dv = last.filter(x => !isNaN(x[1])).map(x => x[2]);
    const ps = fv.length > 10 ? vmSd(fv) : null, ds = dv.length > 10 ? vmSd(dv) : null;
    $('vmStab').innerHTML = ps == null ? '&nbsp;' : `${R('ゆれ（1秒[びょう]）')}　${R('高[たか]さ')} ±${f2(ps)}${R('半音[はんおん]')}　${R('大[おお]きさ')} ±${f1(ds)}dB　<span class="${ps < 0.3 && ds < 1.5 ? 'vm-good' : ''}">${ps < 0.3 && ds < 1.5 ? R('安定[あんてい]しています') : ''}</span>`;
    this.drawPitch($('vmPitch'), L.tr, t);
    this.drawLoud($('vmLoud'), L.tr, t);
    this.drawSpec($('vmSpec'), L);
  },
  /* キャンバスの 大きさを 画面に 合わせる */
  fit(cv) {
    const w = cv.clientWidth || 320, h = cv.clientHeight || 150, dpr = window.devicePixelRatio || 1;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); return { g, w, h };
  },
  prange: null,
  drawPitch(cv, tr, t, span) {
    if (!cv) return;
    const { g, w, h } = this.fit(cv), goal = vmGoal(), W = span || VM_WIN;
    /* 目もりの 範囲（音名）：はじめは ソ2〜ソ4。はみ出たら 広げる */
    if (!this.prange) this.prange = [43, 67];
    const pr = this.prange;
    tr.forEach(x => { if (!isNaN(x[1])) { const m = vmMidi(x[1]); if (m < pr[0] + 1) pr[0] = Math.floor(m) - 2; if (m > pr[1] - 1) pr[1] = Math.ceil(m) + 2; } });
    if (goal.lo) pr[0] = Math.min(pr[0], goal.lo - 1); if (goal.hi) pr[1] = Math.max(pr[1], goal.hi + 1);
    const x0 = 44, Y = m => h - 6 - (m - pr[0]) / (pr[1] - pr[0]) * (h - 12), X = tt => x0 + (w - x0 - 4) * (1 - (t - tt) / W);
    g.clearRect(0, 0, w, h);
    if (goal.lo && goal.hi && goal.hi > goal.lo) { g.fillStyle = 'rgba(67,160,71,.16)'; g.fillRect(x0, Y(goal.hi), w - x0, Y(goal.lo) - Y(goal.hi)); }
    g.font = '11px sans-serif';
    /* 目もりの 字は 重ならない ように 間引く（1半音の 高さで きめる：広い→ド〜シ、中→ド・ミ・ソ、せまい→ドだけ） */
    const pxs = (h - 12) / (pr[1] - pr[0]), show = pxs >= 7 ? [0, 2, 4, 5, 7, 9, 11] : pxs >= 4 ? [0, 4, 7] : [0];
    for (let m = Math.ceil(pr[0]); m <= pr[1]; m++) {
      const k = m % 12; if ([1, 3, 6, 8, 10].includes(k)) continue;
      const y = Y(m); g.strokeStyle = k === 0 ? '#b9c8b3' : '#e6ede2'; g.lineWidth = 1; g.beginPath(); g.moveTo(x0, y); g.lineTo(w, y); g.stroke();
      if (show.includes(k)) { g.fillStyle = k === 0 ? '#4e6b57' : '#9aa79c'; g.fillText(VM_NOTE[k] + (Math.floor(m / 12) - 1), 2, y + 4); }
    }
    g.strokeStyle = '#2a78d6'; g.lineWidth = 3.5; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); let pen = false, prev = null;
    tr.forEach(x => { if (isNaN(x[1]) || (prev && x[0] - prev > 0.12)) pen = false; if (isNaN(x[1])) return; const px = X(x[0]), py = Y(vmMidi(x[1])); if (pen) g.lineTo(px, py); else { g.moveTo(px, py); pen = true; } prev = x[0]; });
    g.stroke();
  },
  drawLoud(cv, tr, t, span) {
    if (!cv) return;
    const { g, w, h } = this.fit(cv), goal = vmGoal(), W = span || VM_WIN;
    const x0 = 44, Y = d => h - 6 - (Math.max(-70, Math.min(0, d)) + 70) / 70 * (h - 12), X = tt => x0 + (w - x0 - 4) * (1 - (t - tt) / W);
    g.clearRect(0, 0, w, h); g.font = '11px sans-serif';
    [-60, -40, -20, 0].forEach(d => { const y = Y(d); g.strokeStyle = '#e6ede2'; g.beginPath(); g.moveTo(x0, y); g.lineTo(w, y); g.stroke(); g.fillStyle = '#9aa79c'; g.fillText(d + 'dB', 2, y + 4); });
    if (goal.loud) { const y = Y(goal.loud); g.fillStyle = 'rgba(67,160,71,.16)'; g.fillRect(x0, Y(0), w - x0, y - Y(0)); g.strokeStyle = '#43a047'; g.lineWidth = 2; g.beginPath(); g.moveTo(x0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = '#e08a1e'; g.lineWidth = 2.5; g.beginPath(); let pen = false;
    tr.forEach(x => { if (x[2] < -90) { pen = false; return; } const px = X(x[0]), py = Y(x[2]); if (pen) g.lineTo(px, py); else { g.moveTo(px, py); pen = true; } });
    g.stroke();
  },
  /* その場の スペクトログラム：1こまずつ 左へ ずらして 右はしに 書きたす */
  drawSpec(cv, L) {
    if (!cv) return;
    const { g, w, h } = this.fit(cv), dpr = window.devicePixelRatio || 1;
    if (!L.sp || L.sp.width !== cv.width || L.sp.height !== cv.height) { L.sp = document.createElement('canvas'); L.sp.width = cv.width; L.sp.height = cv.height; L.spT = performance.now(); L.spX = 0; }
    const sc = L.sp.getContext('2d'), now = performance.now(), pxs = (w - 44) / VM_WIN * dpr;
    const dx = Math.max(1, Math.round((now - L.spT) / 1000 * pxs)); L.spT = now;
    sc.drawImage(L.sp, -dx, 0);
    const binHz = L.sr / L.an.fftSize, top = Math.min(L.spec.length, Math.ceil(4000 / binHz)), H = L.sp.height, x = L.sp.width - dx;
    for (let k = 0; k < top; k++) {
      const v = Math.max(0, Math.min(1, (L.spec[k] + 100) / 75)), c = Math.round(255 - v * 235);
      sc.fillStyle = `rgb(${c},${c},${Math.min(255, c + 8)})`;
      const y0 = H - (k + 1) / top * H, y1 = H - k / top * H; sc.fillRect(x, y0, dx, Math.ceil(y1 - y0) + 1);
    }
    g.clearRect(0, 0, w, h); g.drawImage(L.sp, 44 * dpr, 0, L.sp.width - 44 * dpr, L.sp.height, 44, 0, w - 44, h);
    g.font = '11px sans-serif'; g.fillStyle = '#9aa79c'; [1000, 2000, 3000].forEach(fq => { const y = h - fq / 4000 * h; g.fillText(fq / 1000 + 'k', 2, y + 4); g.strokeStyle = 'rgba(42,120,214,.25)'; g.beginPath(); g.moveTo(44, y); g.lineTo(w, y); g.stroke(); });
  },
  drawIdle() {
    if (this.live) return;
    const tr = this.lastTr || [], t = this.lastT || VM_WIN;
    this.drawPitch($('vmPitch'), tr, t, this.lastSpan); this.drawLoud($('vmLoud'), tr, t, this.lastSpan);
  },
  /* ---------- とめた あと：録音を しらべる ---------- */
  async done(take) {
    const L = this.live; this.stopLive(); this.idleBtn();
    if (!take) { $('vmState').innerHTML = R('録音[ろくおん]できませんでした。もう一度[いちど] どうぞ'); return; }
    if (this.take && this.take.url) { try { URL.revokeObjectURL(this.take.url); } catch (e) {} }
    this.take = take; $('vmPlay').hidden = false;
    sendVoice(take, '声のモニター（' + (this.takes.length + 1) + '回目）');
    $('vmRec').disabled = true; $('vmState').innerHTML = R('声[こえ]を くわしく しらべて います…');
    await new Promise(r => setTimeout(r, 30));
    let m = null;
    try {
      const d = await hsDecode(take.blob), a = analyzeVoice(d.data, d.sr);
      if (a.segs.length) {
        const det = voiceDetail(d.data, d.sr, a.segs), q = voiceQuality(d.data, d.sr, det);
        const spec = spectrogram(d.data, d.sr, 4000);
        /* 大きさは 声（高さが とれた 所）だけで はかる（出だし・おわりの 小さい 所を 入れない） */
        const vdb = []; for (let i = 0; i < det.f0.length; i++) if (!isNaN(det.f0[i])) vdb.push(det.db[i]);
        const vMean = vdb.length ? vdb.reduce((x, y) => x + y, 0) / vdb.length : det.loud.mean;
        m = { at: Date.now(), dur: a.dur, speech: a.speech, longest: q.longest, f0: det.pitch.mean, lo: det.pitch.lo, hi: det.pitch.hi, range: det.pitch.range, f0sd: det.pitch.sd,
          voiced: det.pitch.voiced, db: vMean, dbMax: det.loud.max, dbSd: vdb.length > 10 ? vmSd(vdb) : det.loud.sd, jitter: q.jitter, shimmer: q.shimmer, shimmerDb: q.shimmerDb, hnr: q.hnr, cpp: q.cpp, periods: q.periods };
        this.lastTr = Array.from(det.f0, (f, i) => [i * det.hop, f, det.db[i]]); this.lastT = det.dur; this.lastSpan = Math.max(1, det.dur);
        this.drawPitch($('vmPitch'), this.lastTr, this.lastT, this.lastSpan); this.drawLoud($('vmLoud'), this.lastTr, this.lastT, this.lastSpan);
        this.drawTakeSpec($('vmSpec'), spec);
      }
    } catch (e) { m = null; }
    $('vmRec').disabled = false;
    if (!m) { $('vmState').innerHTML = R('声[こえ]が 聞[き]こえませんでした。マイクに 近[ちか]づいて もう一度[いちど] どうぞ'); return; }
    $('vmState').innerHTML = R('上[うえ]の 線[せん]は いま 録[と]った 声[こえ] ぜんぶです');
    const prev = vmHist()[0] || null;
    this.takes.push(m);
    const h = vmHist(); h.unshift(m); store.set(vmKey() + '.hist', h.slice(0, 30));
    this.renderRes(m, prev); this.renderHist();
  },
  drawTakeSpec(cv, sp) {
    if (!cv || !sp || !sp.n) return;
    const { g, w, h } = this.fit(cv), x0 = 44, ww = w - x0;
    g.clearRect(0, 0, w, h);
    const img = g.createImageData(Math.max(1, Math.round(ww)), Math.max(1, Math.round(h)));
    for (let x = 0; x < img.width; x++) {
      const f = Math.min(sp.n - 1, Math.floor(x / img.width * sp.n));
      for (let y = 0; y < img.height; y++) {
        const k = Math.min(sp.bins - 1, Math.floor((1 - y / img.height) * sp.bins)), v = Math.max(0, Math.min(1, (sp.mag[f * sp.bins + k] - (sp.top - 70)) / 70)), c = Math.round(255 - v * 235), o = (y * img.width + x) * 4;
        img.data[o] = c; img.data[o + 1] = c; img.data[o + 2] = Math.min(255, c + 8); img.data[o + 3] = 255;
      }
    }
    const dpr = window.devicePixelRatio || 1; g.setTransform(1, 0, 0, 1, 0, 0); g.putImageData(img, x0 * dpr, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (dpr !== 1) { const tmp = document.createElement('canvas'); tmp.width = img.width; tmp.height = img.height; tmp.getContext('2d').putImageData(img, 0, 0); g.clearRect(0, 0, w, h); g.drawImage(tmp, x0, 0, ww, h); }
    g.font = '11px sans-serif'; g.fillStyle = '#9aa79c'; [1000, 2000, 3000].forEach(fq => { const y = h - fq / sp.fmax * h; g.fillText(fq / 1000 + 'k', 2, y + 4); });
  },
  /* 結果の 表：数字・目安・前回との ちがい */
  renderRes(m, prev) {
    const nt = vmNote(m.f0), lo = vmNote(m.lo), hi = vmNote(m.hi);
    const diff = (k, better, dig) => { if (!prev || prev[k] == null || m[k] == null) return ''; const d = m[k] - prev[k]; if (Math.abs(d) < Math.pow(10, -dig) / 2) return '<span class="vm-d">（前回[ぜんかい]と 同[おな]じ）</span>'; const good = better === 0 ? null : (d > 0) === (better > 0); return `<span class="vm-d ${good == null ? '' : good ? 'up' : 'down'}">（前回[ぜんかい]より ${d > 0 ? '+' : ''}${d.toFixed(dig)}）</span>`; };
    const mark = (ok, warn) => ok ? '<span class="vm-ok">目安[めやす]の 中[なか]</span>' : warn ? '<span class="vm-warn">目安[めやす]より 大[おお]きい</span>' : '';
    const row = (k, v, u, note, d) => `<tr><th>${R(k)}</th><td><b>${v}</b>${u ? ' ' + R(u) : ''} ${R(d || '')}<div class="vm-n">${R(note || '')}</div></td></tr>`;
    $('vmRes').innerHTML = `<h3>${R('しらべた 結果[けっか]')}</h3><table class="vm-t">
      ${row('いちばん 長[なが]く 続[つづ]いた 声[こえ]', f1(m.longest), '秒[びょう]', '最長発声持続時間[さいちょうはっせいじぞくじかん]（MPT）の 目安[めやす]。息[いき]を 吸[す]って「あー」と できるだけ 長[なが]く', diff('longest', 1, 1))}
      ${row('声[こえ]を 出[だ]していた 時間[じかん]', f1(m.speech) + ' / ' + f1(m.dur), '秒[びょう]', '', '')}
      ${row('高[たか]さ（平均[へいきん]）', m.f0 ? Math.round(m.f0) : '—', 'Hz', nt ? nt.ja + '（' + nt.en + '）' : '', diff('f0', 0, 0))}
      ${row('高[たか]さの 幅[はば]', f1(m.range), '半音[はんおん]', lo && hi ? lo.ja + '〜' + hi.ja + '（' + Math.round(m.lo) + '〜' + Math.round(m.hi) + 'Hz）　のばした 声[こえ]では 小[ちい]さいほど 安定[あんてい]' : '', diff('range', 0, 1))}
      ${row('高[たか]さの ゆれ', f2(m.f0sd), '半音[はんおん]', '標準偏差[ひょうじゅんへんさ]。のばした 声[こえ]では 小[ちい]さいほど 安定[あんてい]', diff('f0sd', -1, 2))}
      ${row('大[おお]きさ（平均[へいきん]／最大[さいだい]）', f1(m.db) + ' / ' + f1(m.dbMax), 'dB', 'マイクの いちばん 大[おお]きい 音[おと]を 0 と した 目安[めやす]', diff('db', 1, 1))}
      ${row('大[おお]きさの ゆれ', f1(m.dbSd), 'dB', '小[ちい]さいほど 大[おお]きさが そろっている', diff('dbSd', -1, 1))}
      ${row('ジッター（高[たか]さの こまかい ゆれ）', f2(m.jitter), '%', (m.jitter == null ? 'のばした 声[こえ]が 短[みじか]いと 出[で]ません　' : '') + '目安[めやす]：1.04% より 小[ちい]さい　' + mark(m.jitter != null && m.jitter < 1.04, m.jitter != null && m.jitter >= 1.04), diff('jitter', -1, 2))}
      ${row('シマー（大[おお]きさの こまかい ゆれ）', f2(m.shimmer), '%', (m.shimmerDb != null ? f2(m.shimmerDb) + 'dB　' : '') + '目安[めやす]：3.81% より 小[ちい]さい　' + mark(m.shimmer != null && m.shimmer < 3.81, m.shimmer != null && m.shimmer >= 3.81), diff('shimmer', -1, 2))}
      ${row('HNR（声[こえ]と 雑音[ざつおん]の 比[ひ]）', f1(m.hnr), 'dB', '大[おお]きいほど かすれ・息[いき]もれが 少[すく]ない。目安[めやす]：20dB 以上[いじょう]　' + (m.hnr == null ? '' : m.hnr >= 20 ? '<span class="vm-ok">目安[めやす]の 中[なか]</span>' : '<span class="vm-warn">目安[めやす]より 小[ちい]さい</span>'), diff('hnr', 1, 1))}
      ${row('CPP（声[こえ]の はっきりさ）', f1(m.cpp), 'dB', '大[おお]きいほど 周期[しゅうき]が はっきりした 声[こえ]。この アプリ どうしで くらべます', diff('cpp', 1, 1))}
    </table><p class="vm-small">${R('目安[めやす]は「あー」を のばした 声[こえ]を しらべる ときの 一般的[いっぱんてき]な 値[あたい]です（Praat などで 使[つか]われる もの）。話[はな]し声[ごえ]・まわりの 音[おと]・端末[たんまつ]・マイクで 変[か]わるので、同[おな]じ 場所[ばしょ]・同[おな]じ 端末[たんまつ]で くらべて ください。')}</p>`;
    $('vmRes').hidden = false;
  },
  renderHist() {
    const h = vmHist().slice(0, 8);
    if (!h.length) { $('vmHist').innerHTML = ''; return; }
    const d = t => { const x = new Date(t); return (x.getMonth() + 1) + '/' + x.getDate() + ' ' + x.getHours() + ':' + String(x.getMinutes()).padStart(2, '0'); };
    $('vmHist').innerHTML = `<h3>${R('これまでの 記録[きろく]（この 端末[たんまつ]）')}</h3><div class="vm-tw"><table class="vm-h"><thead><tr><th>${R('日時[にちじ]')}</th><th>${R('続[つづ]いた 声[こえ]')}</th><th>${R('高[たか]さ')}</th><th>${R('大[おお]きさ')}</th><th>${R('ジッター')}</th><th>${R('シマー')}</th><th>HNR</th><th>CPP</th></tr></thead><tbody>
      ${h.map(m => `<tr><td>${d(m.at)}</td><td>${f1(m.longest)}${R('秒[びょう]')}</td><td>${m.f0 ? Math.round(m.f0) + 'Hz' : '—'}</td><td>${f1(m.db)}dB</td><td>${f2(m.jitter)}%</td><td>${f2(m.shimmer)}%</td><td>${f1(m.hnr)}</td><td>${f1(m.cpp)}</td></tr>`).join('')}
    </tbody></table></div><button class="vm-clr" type="button" data-vmclr>${R('記録[きろく]を 消[け]す')}</button>`;
  },
  /* 成績として メニューに 渡す（点数は なし。1回ずつの 数字） */
  report() {
    if (!this.takes.length) return;
    const it = (m, i) => `${i + 1}回目：続いた声 ${f1(m.longest)}秒・高さ ${m.f0 ? Math.round(m.f0) : '—'}Hz（幅 ${f1(m.range)}半音・ゆれ ${f2(m.f0sd)}）・大きさ ${f1(m.db)}dB（ゆれ ${f1(m.dbSd)}）・ジッター ${f2(m.jitter)}%・シマー ${f2(m.shimmer)}%・HNR ${f1(m.hnr)}dB・CPP ${f1(m.cpp)}dB`;
    try { window.parent.postMessage({ gg: 'result', typeName: '声のモニター', levelName: '', score: 0, max: 0, marks: '', items: this.takes.map(it), sec: Math.round((Date.now() - this.t0) / 1000) }, '*'); } catch (e) {}
    this.takes = [];
  },
};
/* 題名の 画面の「声の モニター」は 練習（問題）に しないで モニターを 開く。職員が 宿題で「声の モニター」に したときは すぐ 開く */
document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('.level[data-type="free"]'); if (!b) return; e.stopPropagation(); e.preventDefault(); VM.open(false); }, true);
document.addEventListener('DOMContentLoaded', () => { if (HS_FREE_FIX) VM.open(true); });
