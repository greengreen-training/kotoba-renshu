/* 成績一覧の「音の分析」のための「表記 → 読み」の対応表を、練習のデータから作る
   （名詞・動詞（上級）・絵合わせ：'着[き]る' の書き方。動詞：VERBS の rubyHtml）。
   同じ表記で 読みが 2つ以上 あるもの（開く＝あく／ひらく など）は 入れない（まちがえて 数えないため） */
const fs = require('fs'), path = require('path');
const ROOT = process.env.KR_ROOT || path.resolve(__dirname, '..');
const KANA = /^[ぁ-ゖァ-ヶー]+$/;
const map = {}, bad = new Set();
const put = (k, r) => { if (!k || !r || KANA.test(k) || !KANA.test(r)) return; if (map[k] && map[k] !== r) bad.add(k); else map[k] = r; };
for (const f of ['newapps/apps/meishi.js', 'newapps/apps/doushi2.js', 'newapps/apps/eawase.js']) {
  const src = fs.readFileSync(path.join(ROOT, f), 'utf8');
  for (const m of src.matchAll(/['`"]([^'`"\n\s]{1,14})['`"]/g)) {
    const s = m[1]; if (!/\[[ぁ-ゖー]+\]/.test(s)) continue;
    put(s.replace(/\[[ぁ-ゖー]+\]/g, ''), s.replace(/[一-鿿々〆ヶ]+\[([ぁ-ゖー]+)\]/g, '$1'));
  }
}
const d = fs.readFileSync(path.join(ROOT, 'src/doushi.html'), 'utf8');
for (const m of d.matchAll(/"([^"\n]{1,10})":\s*\{\s*rubyHtml:\s*'([^']+)'/g))
  put(m[1], m[2].replace(/<ruby>[^<]*<rt>([^<]*)<\/rt><\/ruby>/g, '$1').replace(/<[^>]+>/g, ''));
bad.forEach(k => delete map[k]);
process.stdout.write(JSON.stringify(map));
