/* 指定の 宿題で えらべる 問題の 一覧を 作る（組み立てのとき。成績一覧に 入る）
   各練習（src/gg/〇〇.html）を ブラウザで 開き、APP.make を くり返して 出る 問題を 集める。
   1問は「難しさ:種類:問題の名前の しるし（ggHash）」で 表す。練習の 中（common.js）も 同じ 計算で 問題を 見つける。
   問題の 名前が 毎回 変わる 練習（並び方などが 名前に 入るもの）は 見つけられないので のぞく。 */
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');
const ROOT = process.env.KR_ROOT || path.resolve(__dirname, '..');
const APPS = { eawase: 'eawase', onin: 'oto', oto2: 'oto2', gojuon: 'gojuon', narabe: 'narabe', narabe2: 'narabe2', nakama: 'nakama', meishi: 'meishi', meishirec: 'meishirec', joshi: 'joshi', doushi: 'doushi', doushirec: 'doushirec', doushi2: 'doushi2', serifu: 'serifu', serifu2: 'serifu2', onseki: 'onseki', tango2: 'tango2', aos: 'aos' };
(async () => {
  const exe = process.env.CHROME || undefined;
  const b = await chromium.launch(exe ? { executablePath: exe } : {});
  const out = {};
  for (const [id, file] of Object.entries(APPS)) {
    const f = path.join(ROOT, 'src', 'gg', file + '.html'); if (!fs.existsSync(f)) continue;
    const pg = await b.newPage();
    await pg.goto('file://' + f); await pg.waitForTimeout(150);
    const r = await pg.evaluate(() => {
      if (typeof APP === 'undefined' || !APP.make || !APP.itemLabel || typeof ggHash !== 'function') return null;
      const lvs = APP.nolv ? ['normal'] : LEVELS.map(l => l.key), types = APP.types ? APP.types.map(t => t.key).filter(k => k !== 'mix') : [''];
      const items = [], seen = new Set(); let unstable = false;
      for (const lv of lvs) for (const ty of types) {
        const got = new Map(); let at60 = 0;
        for (let k = 0; k < 120; k++) { if (k === 60) at60 = got.size; let qs = []; try { qs = APP.make(lv, ty || null); } catch (e) { break; } qs.forEach(q => { const l = APP.itemLabel(q); if (l && !got.has(l)) got.set(l, q); }); }
        if (got.size > at60 * 1.05 + 2) unstable = true;
        got.forEach((q, l) => { const key = lv + ':' + ty + ':' + ggHash(l); if (seen.has(key)) return; seen.add(key); items.push([key, l]); });
      }
      return unstable ? { unstable: true } : { items };
    });
    await pg.close();
    if (!r) continue;
    if (r.unstable) { process.stderr.write('のぞいた（問題の名前が変わる）：' + id + '\n'); continue; }
    out[id] = r.items;
  }
  await b.close();
  process.stdout.write(JSON.stringify(out));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
