/* 指定の 宿題で えらべる 問題の 一覧を 作る（組み立てのとき。成績一覧に 入る）
   各練習（src/gg/〇〇.html）を ブラウザで 開き、APP.make を くり返して 出る 問題を 集める。
   1問は「難しさ:種類:問題の名前の しるし（ggHash）」で 表す。練習の 中（common.js）も 同じ 計算で 問題を 見つける。
   問題の 名前が 毎回 変わる 練習（並び方などが 名前に 入るもの）は 見つけられないので のぞく。 */
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');
const ROOT = process.env.KR_ROOT || path.resolve(__dirname, '..');
const APPS = { eawase: 'eawase', onin: 'oto', oto2: 'oto2', narabe: 'narabe', narabe2: 'narabe2', nakama: 'nakama', meishi: 'meishi', meishirec: 'meishirec', joshi: 'joshi', doushi: 'doushi', doushirec: 'doushirec', doushi2: 'doushi2', serifu: 'serifu', serifu2: 'serifu2', onseki: 'onseki', tango2: 'tango2', bun: 'bun', kiku: 'kiku', shoji: 'shoji', koshou: 'koshou', aos: 'aos' };
(async () => {
  const exe = process.env.CHROME || undefined;
  const b = await chromium.launch(exe ? { executablePath: exe } : {});
  const out = {}, types = {};
  for (const [id, file] of Object.entries(APPS)) {
    const f = path.join(ROOT, 'src', 'gg', file + '.html'); if (!fs.existsSync(f)) continue;
    const pg = await b.newPage();
    await pg.goto('file://' + f); await pg.waitForTimeout(150);
    const r = await pg.evaluate(() => {
      if (typeof APP === 'undefined' || !APP.make || !APP.itemLabel || typeof ggHash !== 'function') return null;
      const lvs = APP.nolv ? ['normal'] : LEVELS.map(l => l.key), types = APP.types ? APP.types.map(t => t.key).filter(k => k !== 'mix') : [''];
      const items = [], seen = new Set(), skipped = []; let unstable = false;
      for (const lv of lvs) for (const ty of types) {
        const got = new Map(); let at60 = 0;
        for (let k = 0; k < 120; k++) { if (k === 60) at60 = got.size; let qs = []; try { qs = APP.make(lv, ty || null); } catch (e) { break; } qs.forEach(q => { const l = APP.itemLabel(q); if (l && !got.has(l)) got.set(l, q); }); }
        if (got.size > at60 * 1.05 + 2) { if (APP.types) { skipped.push(lv + ':' + ty); continue; } unstable = true; }   // 種類が ある 練習は その 種類・難しさだけ のぞく
        got.forEach((q, l) => { const key = lv + ':' + ty + ':' + ggHash(l); if (seen.has(key)) return; seen.add(key); items.push([key, l]); });
      }
      const tnames = APP.types ? Object.fromEntries(APP.types.map(t => [t.key, P(t.name)])) : null;
      return unstable ? { unstable: true } : { items, tnames, skipped };
    });
    await pg.close();
    if (!r) continue;
    if (r.unstable) { process.stderr.write('のぞいた（問題の名前が変わる）：' + id + '\n'); continue; }
    out[id] = r.items;
    if (r.skipped && r.skipped.length) process.stderr.write('のぞいた（問題の名前が変わる）：' + id + ' ' + r.skipped.join(' ') + '\n');
    if (r.tnames) types[id] = r.tnames;
  }
  /* 細かく 決める 画面（成績一覧）で 使う データ：仲間えらびの 仲間と カード、50音ならべの 表と 難しさ */
  const spec = {};
  for (const [id, file, fn] of [['nakama', 'nakama', () => ({ cats: Object.keys(CATS).map(k => [k, P(CATS[k].name), CATS[k].items.map(it => [it[0], P(it[1])])]), nk: NK })],
                                 ['gojuon', 'gojuon', () => ({ table: GOJUON, gj: GJ })]]) {
    const pg = await b.newPage();
    await pg.goto('file://' + path.join(ROOT, 'src', 'gg', file + '.html')); await pg.waitForTimeout(150);
    spec[id] = await pg.evaluate(fn);
    await pg.close();
  }
  await b.close();
  /* 風船ことば・説明ことば（元の アプリ）：ことばの 一覧から 作る。難しさ＝頻度帯（簡単＝高頻度・普通＝中頻度・難しい＝低頻度）。
     しるしは 元の 表記の ggHash（職員が 表記を 変えても 同じ ことばを 出す） */
  const vm = require('vm'), LVB = { 1: 'easy', 2: 'normal', 3: 'hard' };
  const ggHash = s => { let h = 0x811c9dc5; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(36); };
  for (const [id, ti, bi] of [['fusen', 1, 2], ['setsumei', 0, 1]]) {
    const h = fs.readFileSync(path.join(ROOT, 'src', id + '.html'), 'utf8'), i0 = h.indexOf('const WORD_DATA = ['), i1 = h.indexOf('];', i0);
    if (i0 < 0 || i1 < 0) throw new Error('WORD_DATA がない：' + id);
    const ctx = {}; vm.createContext(ctx); vm.runInContext(h.slice(i0, i1 + 2).replace('const WORD_DATA', 'globalThis.WD') , ctx);
    const seen = new Set();
    out[id] = [1, 2, 3].flatMap(bd => ctx.WD.filter(w => w[bi] === bd).map(w => String(w[ti]).trim()).filter(t => t && !seen.has(bd + t) && seen.add(bd + t)).map(t => [LVB[bd] + '::' + ggHash(t), t]));
  }
  /* picks：{ 練習: [[しるし, 問題の名前], …] }　types：{ 練習: { 種類: 記録に 出る 種類の 名前 } }（宿題の 記録を 分けるのに 使う） */
  process.stdout.write(JSON.stringify({ picks: out, types, spec }));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
