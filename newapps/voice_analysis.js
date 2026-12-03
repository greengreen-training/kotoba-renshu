/* ===== 声を しらべる 計算（成績一覧と「声を 出す 練習」で 同じものを 使う。組み立てのとき 入る） ===== */
/* 話している区間・黙っている区間：10ミリ秒ごとの 声の大きさから 決める
   （まわりの音の 大きさを 下から1割の ところで はかり、それより はっきり 大きい所を 話している所とする） */
function analyzeVoice(data, sr) {
  const hop = Math.max(1, Math.round(sr * 0.01)), win = hop * 2, n = Math.max(0, Math.floor((data.length - win) / hop) + 1), db = new Float32Array(n);
  for (let f = 0; f < n; f++) { let s = 0; const o = f * hop; for (let i = 0; i < win; i++) { const v = data[o + i]; s += v * v; } db[f] = 10 * Math.log10(s / win + 1e-12); }
  const sorted = Array.from(db).sort((a, b) => a - b), q = p => sorted.length ? sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * p))] : -120;
  const floor = q(0.1), peak = q(0.98), thr = Math.max(floor + 8, floor + (peak - floor) * 0.3, -55);
  let segs = [], st = -1;
  for (let f = 0; f <= n; f++) { const on = f < n && db[f] > thr; if (on && st < 0) st = f; if (!on && st >= 0) { segs.push([st * hop / sr, (f * hop + win) / sr]); st = -1; } }
  const merged = [];
  segs.forEach(s => { const l = merged[merged.length - 1]; if (l && s[0] - l[1] < 0.2) l[1] = s[1]; else merged.push(s.slice()); });
  segs = merged.filter(s => s[1] - s[0] >= 0.08);
  const dur = data.length / sr, pauses = [];
  for (let i = 1; i < segs.length; i++) { const g = segs[i][0] - segs[i - 1][1]; if (g >= 0.25) pauses.push(g); }
  const speech = segs.reduce((a, s) => a + (s[1] - s[0]), 0);
  return { dur, segs, pauses, speech, onset: segs.length ? segs[0][0] : null, end: segs.length ? segs[segs.length - 1][1] : null, thr, floor, peak };
}
/* ---------- 声の大きさ・高さ（選んだ録音だけ。発声の練習のため） ----------
   大きさ：10ミリ秒ごとの 大きさ（dB。マイクの いちばん大きい音を 0 とした 目安）。
   高さ：YIN という やり方で 基本周波数（F0）を 60〜500Hz の 間で 求める。声の ない所・はっきりしない所は 出さない */
function voiceDetail(data, sr, segs) {
  const hop = Math.round(sr * 0.01), W = Math.round(sr * 0.04), n = Math.max(0, Math.floor((data.length - W) / hop) + 1);
  const inSeg = t => segs.some(s => t >= s[0] && t <= s[1]);
  const db = new Float32Array(n), f0 = new Float32Array(n);
  const tMin = Math.floor(sr / 500), tMax = Math.ceil(sr / 60), d = new Float32Array(tMax + 1);
  for (let f = 0; f < n; f++) {
    const o = f * hop; let s = 0;
    for (let i = 0; i < W; i++) { const v = data[o + i]; s += v * v; }
    db[f] = 10 * Math.log10(s / W + 1e-12);
    f0[f] = NaN;
    if (!inSeg((o + W / 2) / sr)) continue;
    /* YIN：ずらして くらべた 差 → 平均で ならす → しきい値より 小さい 最初の 谷 */
    const L = W - tMax; if (L < 32) continue;
    for (let tau = 1; tau <= tMax; tau++) { let acc = 0; for (let i = 0; i < L; i++) { const x = data[o + i] - data[o + i + tau]; acc += x * x; } d[tau] = acc; }
    let run = 0, best = -1;
    for (let tau = 1; tau <= tMax; tau++) { run += d[tau]; d[tau] = run ? d[tau] * tau / run : 1; }
    for (let tau = tMin; tau <= tMax; tau++) { if (d[tau] < 0.15) { while (tau + 1 <= tMax && d[tau + 1] < d[tau]) tau++; best = tau; break; } }
    if (best > tMin && best < tMax - 1) {   // 範囲の 端に 張りついた 値は 信用しない
      const a = d[best - 1], b = d[best], c = d[Math.min(tMax, best + 1)], den = a - 2 * b + c;
      const t = den ? best + (a - c) / (2 * den) : best;
      f0[f] = sr / t;
    }
  }
  /* 小さい音の所（いちばん大きい所から 30dB 以上 小さい）は 高さを 出さない。
     となり同士で 中央の値を とって 平らにし、全体の 真ん中から 1オクターブ 以上 はなれた 値（倍・半分の 読みちがい）は 除く */
  let top = -200; for (let f = 0; f < n; f++) if (inSeg((f * hop + W / 2) / sr) && db[f] > top) top = db[f];
  for (let f = 0; f < n; f++) if (!isNaN(f0[f]) && db[f] < top - 30) f0[f] = NaN;
  const sm = Float32Array.from(f0);
  for (let f = 0; f < n; f++) { if (isNaN(f0[f])) continue; const w = []; for (let k = -2; k <= 2; k++) { const v = f0[f + k]; if (v != null && !isNaN(v)) w.push(v); } w.sort((x, y) => x - y); sm[f] = w[Math.floor(w.length / 2)]; }
  const all = Array.from(sm).filter(v => !isNaN(v)).sort((x, y) => x - y), med = all.length ? all[Math.floor(all.length / 2)] : 0;
  for (let f = 0; f < n; f++) { f0[f] = sm[f]; if (!isNaN(f0[f]) && (f0[f] > med * 2 || f0[f] < med / 2)) f0[f] = NaN; }
  const sp = [], vf = [];
  for (let f = 0; f < n; f++) { if (inSeg((f * hop + W / 2) / sr)) sp.push(db[f]); if (!isNaN(f0[f])) vf.push(f0[f]); }
  const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  const sd = a => { const m = mean(a); return a.length > 1 ? Math.sqrt(a.reduce((x, y) => x + (y - m) * (y - m), 0) / (a.length - 1)) : null; };
  const pct = (a, p) => { if (!a.length) return null; const s = a.slice().sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * p))]; };
  const st = vf.map(h => 12 * Math.log2(h / 100));   // 半音（100Hz を 0）
  const lo = pct(vf, 0.1), hi = pct(vf, 0.9);
  return { hop: hop / sr, db, f0, dur: data.length / sr,
    loud: { mean: mean(sp), max: sp.length ? Math.max(...sp) : null, sd: sd(sp) },
    pitch: { n: vf.length, voiced: sp.length ? vf.length / sp.length : 0, mean: vf.length ? 100 * Math.pow(2, mean(st) / 12) : null, lo, hi,
      range: lo && hi ? 12 * Math.log2(hi / lo) : null, sd: sd(st) } };
}
/* ---------- スペクトログラム（選んだ録音だけ。発声の練習のため） ----------
   10ミリ秒ごとに 約25〜40ミリ秒の 区間を FFT して、0〜5000Hz の 強さ（dB）を 並べる。
   倍音の しま模様が 見える 長さの 窓（声の 高さ・かすれ・息もれを 見るため） */
function spectrogram(data, sr, fmaxWant) {
  let N = 1; while (N < sr * 0.025) N *= 2;
  const hop = Math.max(1, Math.round(sr * 0.01)), fmax = Math.min(fmaxWant || 5000, sr / 2), bins = Math.max(1, Math.min(N / 2, Math.ceil(fmax / (sr / N))));
  const n = Math.max(0, Math.floor((data.length - N) / hop) + 1), mag = new Float32Array(n * bins);
  const win = new Float32Array(N); for (let i = 0; i < N; i++) win[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (N - 1));
  const rev = new Uint32Array(N); for (let i = 0, j = 0; i < N; i++) { rev[i] = j; let bit = N >> 1; while (j & bit) { j ^= bit; bit >>= 1; } j |= bit; }
  const re = new Float32Array(N), im = new Float32Array(N);
  let top = -200;
  for (let f = 0; f < n; f++) {
    const o = f * hop;
    for (let i = 0; i < N; i++) { re[rev[i]] = data[o + i] * win[i]; im[rev[i]] = 0; }
    for (let size = 2; size <= N; size *= 2) {
      const half = size / 2, step = -2 * Math.PI / size;
      for (let s = 0; s < N; s += size) for (let k = 0; k < half; k++) {
        const c = Math.cos(step * k), si = Math.sin(step * k), a = s + k, b = a + half;
        const tr = re[b] * c - im[b] * si, ti = re[b] * si + im[b] * c;
        re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
      }
    }
    for (let k = 0; k < bins; k++) { const v = 10 * Math.log10((re[k] * re[k] + im[k] * im[k]) / N + 1e-12); mag[f * bins + k] = v; if (v > top) top = v; }
  }
  return { hop: hop / sr, dur: data.length / sr, n, bins, fmax: bins * sr / N, mag, top };
}
/* ---------- 声の 質（声を 出そう の「声の モニター」と 成績一覧） ----------
   voiceDetail の 高さ（f0、10ミリ秒ごと）を 手がかりに、声の 出ている 所だけで はかる。のばした「あー」で いちばん 正確。
   ・続いた 声：高さが とれた フレームが 0.1秒より 長く とぎれずに 続いた 長さ（いちばん 長いもの＝最長発声持続時間の 目安）
   ・ジッター（%）：1周期ずつの 長さの となり同士の ちがいの 平均 ÷ 周期の 平均（波形を ずらして 重ねて 周期を 決める）
   ・シマー（% と dB）：1周期ずつの 振幅（山から 谷）の となり同士の ちがい
   ・HNR（dB）：周期の ずれ での 自己相関 r（窓の 形で 割って 直す。Boersma の やり方）から 10・log10(r ÷ (1−r))
   ・CPP（dB）：ケプストラムの 山が、まわりの 回帰直線より どれだけ 高いか（高いほど 周期が はっきりした 声）
   数字は 端末・マイク・まわりの 音で 変わる 目安。 */
function voiceQuality(data, sr, det) {
  const hop = det.hop, f0 = det.f0, n = f0.length, hs = Math.round(hop * sr);
  /* 続いた 声（0.1秒 以下の すき間は つなぐ） */
  const runs = []; let st = -1, gap = 0;
  for (let f = 0; f <= n; f++) {
    const v = f < n && !isNaN(f0[f]);
    if (v) { if (st < 0) st = f; gap = 0; }
    else if (st >= 0) { gap++; if (gap > 10 || f === n) { const e = f - gap + 1; if (e - st >= 5) runs.push([st, e]); st = -1; gap = 0; } }
  }
  const runSec = runs.map(r => (r[1] - r[0]) * hop), longest = runSec.length ? Math.max(...runSec) : 0;
  const f0At = s => { const f = Math.min(n - 1, Math.max(0, Math.round(s / hs - 2))); for (let k = 0; k < 4; k++) { const v = f0[f + k] || f0[f - k]; if (v && !isNaN(v)) return v; } return NaN; };
  /* 周期を 1つずつ 取る：今の 周期の 波形と いちばん よく 重なる 次の 位置を さがす */
  const T = [], A = [];
  let budget = Math.round(sr * 30);   // 長すぎる 録音は 声の 30秒ぶん まで
  runs.forEach(([a, b]) => {
    let i = a * hs + Math.round(0.02 * sr); const end = b * hs;
    let f = f0At(i); if (isNaN(f)) return;
    let P = sr / f;
    /* 最初の 周期の いちばん 高い 山から はじめる */
    let best = i, bv = -1e9; for (let k = 0; k < P; k++) if (data[i + k] > bv) { bv = data[i + k]; best = i + k; } i = best;
    let prevT = 0;
    while (i + 2.6 * P < end && budget > 0) {
      const L = Math.round(P), lo = Math.round(0.8 * P), hi = Math.round(1.25 * P);
      let bk = -1, bc = -2; const cs = [];
      let ea = 0; for (let k = 0; k < L; k++) ea += data[i + k] * data[i + k];
      for (let k = lo; k <= hi; k++) {
        let c = 0, eb = 0; for (let m = 0; m < L; m++) { const x = data[i + k + m]; c += data[i + m] * x; eb += x * x; }
        const r = c / Math.sqrt(ea * eb + 1e-20); cs.push(r); if (r > bc) { bc = r; bk = k; }
      }
      if (bc < 0.6) { i += L; prevT = 0; f = f0At(i); if (isNaN(f)) break; P = sr / f; continue; }
      const j = bk - lo, y0 = cs[j - 1], y1 = cs[j], y2 = cs[j + 1];
      const off = y0 != null && y2 != null && (y0 - 2 * y1 + y2) ? (y0 - y2) / (2 * (y0 - 2 * y1 + y2)) : 0;
      const per = bk + Math.max(-0.5, Math.min(0.5, off));
      let mx = -1e9, mn = 1e9; for (let m = 0; m < L; m++) { const x = data[i + m]; if (x > mx) mx = x; if (x < mn) mn = x; }
      if (prevT && (per / prevT > 1.3 || prevT / per > 1.3)) { T.push(null); A.push(null); }   // 周期が 急に 変わった 所では 区切る
      T.push(per / sr); A.push(mx - mn); prevT = per;
      i += bk; P = per; budget -= bk;
    }
    T.push(null); A.push(null);
  });
  const pairs = (arr, fn) => { const o = []; for (let k = 1; k < arr.length; k++) if (arr[k] != null && arr[k - 1] != null) o.push(fn(arr[k - 1], arr[k])); return o; };
  const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  const Tv = T.filter(x => x != null), Av = A.filter(x => x != null);
  const dT = pairs(T, (x, y) => Math.abs(x - y)), dA = pairs(A, (x, y) => Math.abs(x - y)), dAdb = pairs(A, (x, y) => Math.abs(20 * Math.log10(y / x)));
  const jitter = dT.length >= 10 ? mean(dT) / mean(Tv) * 100 : null;
  const shimmer = dA.length >= 10 ? mean(dA) / mean(Av) * 100 : null, shimmerDb = dAdb.length >= 10 ? mean(dAdb) : null;
  /* HNR：周期の 4.5倍の 窓（ハン窓）で 自己相関、窓の 自己相関で 割る */
  const hnrs = [];
  for (let f = 0; f < n; f += 2) {
    const fr = f0[f]; if (isNaN(fr)) continue;
    const P = sr / fr, W = Math.round(Math.max(4.5 * P, 0.03 * sr)), o = f * hs + Math.round(hs / 2) - Math.round(W / 2);
    if (o < 0 || o + W + Math.round(1.1 * P) >= data.length) continue;
    const x = new Float32Array(W); let s = 0; for (let k = 0; k < W; k++) s += data[o + k]; const mu = s / W;
    for (let k = 0; k < W; k++) x[k] = (data[o + k] - mu) * (0.5 - 0.5 * Math.cos(2 * Math.PI * k / (W - 1)));
    let r0 = 0; for (let k = 0; k < W; k++) r0 += x[k] * x[k];
    if (r0 <= 0) continue;
    let br = -1;
    for (let lag = Math.round(0.95 * P); lag <= Math.round(1.05 * P); lag++) {
      let c = 0, w = 0; for (let k = 0; k + lag < W; k++) c += x[k] * x[k + lag];
      for (let k = 0; k + lag < W; k++) { const a = 0.5 - 0.5 * Math.cos(2 * Math.PI * k / (W - 1)), b = 0.5 - 0.5 * Math.cos(2 * Math.PI * (k + lag) / (W - 1)); w += a * b; }
      let w0 = 0; for (let k = 0; k < W; k++) { const a = 0.5 - 0.5 * Math.cos(2 * Math.PI * k / (W - 1)); w0 += a * a; }
      const r = (c / r0) / (w / w0); if (r > br) br = r;
    }
    br = Math.min(0.9999, br); if (br > 0) hnrs.push(10 * Math.log10(br / (1 - br)));
  }
  /* CPP：約40ミリ秒の 窓ごとに、dB の スペクトルを もう一度 FFT して（ケプストラム）、60〜500Hz に あたる 山の 高さ − 回帰直線 */
  let N = 1; while (N < sr * 0.04) N *= 2;
  const win = new Float32Array(N); for (let k = 0; k < N; k++) win[k] = 0.5 - 0.5 * Math.cos(2 * Math.PI * k / (N - 1));
  const fft = (re, im) => {
    for (let a = 0, j = 0; a < N; a++) { if (a < j) { [re[a], re[j]] = [re[j], re[a]]; [im[a], im[j]] = [im[j], im[a]]; } let bit = N >> 1; while (j & bit) { j ^= bit; bit >>= 1; } j |= bit; }
    for (let size = 2; size <= N; size *= 2) { const half = size / 2, step = -2 * Math.PI / size;
      for (let s0 = 0; s0 < N; s0 += size) for (let k = 0; k < half; k++) { const c = Math.cos(step * k), si = Math.sin(step * k), a = s0 + k, b = a + half, tr = re[b] * c - im[b] * si, ti = re[b] * si + im[b] * c; re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti; } }
  };
  const cpps = [], qLo = Math.floor(sr / 500), qHi = Math.min(N / 2 - 1, Math.ceil(sr / 60)), q1 = Math.round(0.001 * sr);
  const re = new Float32Array(N), im = new Float32Array(N);
  for (let f = 0; f < n; f += 2) {
    if (isNaN(f0[f])) continue;
    const o = f * hs + Math.round(hs / 2) - N / 2; if (o < 0 || o + N > data.length) continue;
    for (let k = 0; k < N; k++) { re[k] = data[o + k] * win[k]; im[k] = 0; }
    fft(re, im);
    for (let k = 0; k < N; k++) { re[k] = 10 * Math.log10(re[k] * re[k] + im[k] * im[k] + 1e-20); im[k] = 0; }
    fft(re, im);
    const cep = new Float32Array(N / 2); for (let k = 0; k < N / 2; k++) cep[k] = 10 * Math.log10((re[k] * re[k] + im[k] * im[k]) / (N * N) + 1e-20);
    let pk = qLo; for (let k = qLo; k <= qHi; k++) if (cep[k] > cep[pk]) pk = k;
    /* 回帰直線（1ミリ秒〜 窓の 半分） */
    let sx = 0, sy = 0, sxx = 0, sxy = 0, m = 0;
    for (let k = q1; k < N / 2; k++) { sx += k; sy += cep[k]; sxx += k * k; sxy += k * cep[k]; m++; }
    const slope = (m * sxy - sx * sy) / (m * sxx - sx * sx), icpt = (sy - slope * sx) / m;
    cpps.push(cep[pk] - (slope * pk + icpt));
  }
  const med = a => { if (!a.length) return null; const s = a.slice().sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
  return { longest, runs: runSec, voicedSec: runSec.reduce((a, b) => a + b, 0), periods: Tv.length,
    jitter, shimmer, shimmerDb, hnr: hnrs.length >= 5 ? mean(hnrs) : null, cpp: cpps.length >= 5 ? mean(cpps) : null, cppMed: med(cpps) };
}
