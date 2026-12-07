"""成績一覧「ふりかえり」の「前と くらべて」のテスト（2026-12-08 松本さん「直接 比較できるように」）
   ・同じ 練習・難しさ・種類の 記録どうしだけで くらべる（難しさが ちがえば 別の 行で、くらべない）
   ・指定の 宿題と 復習は くらべない（空欄）
   ・「先週 50% → 今週 90%」の 数字を 出す
   ・問題の 数が 少ないと、ちがいが 大きくても 矢印を 出さない（たまたまの ぶれより 大きい ときだけ ↑↓）"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
from playwright.sync_api import sync_playwright
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); errs = []
    pg = b.new_page(viewport={"width": 1100, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:8765/seiseki.html"); pg.wait_for_timeout(800)
    pg.evaluate("""() => {
      const now = new Date(), cur = new Date(now.getTime() - 60 * 1000), prev = new Date(cur.getTime() - 7 * 864e5);
      let k = 0;
      /* n 回 × 1回 q 問、正解 c 問（1回ごとに 同じ 割合）*/
      const add = (at, app, appId, level, type, n, q, c) => { for (let i = 0; i < n; i++) rows.push({ recv: at, at: new Date(at.getTime() - i * 60000), user: 'Z7', app, appId, type, level,
        score: c, max: q, marks: '〇'.repeat(c) + '×'.repeat(q - c), items: '', sec: 30, uid: 'c' + (k++), ex: {} }); };
      // A 助詞 ふつう・絵：先週 20問中 10（50%）→ 今週 20問中 18（90%）… 数が 足りるので ↑
      add(prev, '助詞の練習', 'joshi', '普通', '絵を 見て', 4, 5, 2.5); add(cur, '助詞の練習', 'joshi', '普通', '絵を 見て', 4, 5, 4.5);
      // B 助詞 むずかしい：先週 5問中 3（60%）→ 今週 5問中 4（80%）… 20ポイント ちがうが 数が 少ないので 矢印なし
      add(prev, '助詞の練習', 'joshi', '難しい', '絵を 見て', 1, 5, 3); add(cur, '助詞の練習', 'joshi', '難しい', '絵を 見て', 1, 5, 4);
      // C 助詞 やさしい：今週だけ
      add(cur, '助詞の練習', 'joshi', '簡単', '絵を 見て', 1, 5, 5);
      // D 指定の 宿題：先週も 今週も（くらべない）
      add(prev, '名詞の練習', 'meishi', '宿題（指定 5問）', '', 2, 5, 1); add(cur, '名詞の練習', 'meishi', '宿題（指定 3問）', '', 2, 3, 3);
      // E 復習：先週も 今週も（くらべない）
      add(prev, '名詞の練習（復習）', 'meishifk', '復習', '', 2, 5, 1); add(cur, '名詞の練習（復習）', 'meishifk', '復習', '', 2, 5, 5);
      // F 動詞：先週は やさしい 100%、今週は むずかしい 60%（前は「下がりました」と 出ていた）→ 別の 行で くらべない
      add(prev, '動詞の練習', 'doushi', '簡単', '', 3, 5, 5); add(cur, '動詞の練習', 'doushi', '難しい', '', 3, 5, 3);
      // G 名詞 ふつう：先週 100問中 90 → 今週 100問中 70 … ↓
      add(prev, '名詞の練習', 'meishi', '普通', '', 10, 10, 9); add(cur, '名詞の練習', 'meishi', '普通', '', 10, 10, 7);
      // H ×→〇：動詞 普通。りんご（先週 × → 今週 〇）、ばなな（先週 × → 今週 × → 復習で 〇）、みかん（先週も 〇 なので 出ない）、
      //   ぶどう（先週は 簡単 で ×、今週は 普通 で 〇 … 難しさが ちがうので 出ない）
      const it = (at, app, appId, level, items, ex) => rows.push({ recv: at, at, user: 'Z7', app, appId, type: '', level, score: (items.match(/〇/g) || []).length, max: items.split('／').length,
        marks: items.replace(/[^〇△×]/g, ''), items, sec: 20, uid: 'h' + (k++), ex: ex || {} });
      it(new Date(prev.getTime() - 3600e3), '動詞の練習', 'doushi', '普通', 'りんごを［食べる］×（3秒・えらんだ：飲む）／みかんを［むく］〇（2秒）／ばななを［買う］×（4秒）');
      it(new Date(prev.getTime() - 7200e3), '動詞の練習', 'doushi', '簡単', 'ぶどうを［洗う］×（5秒）');
      it(new Date(cur.getTime() - 3600e3), '動詞の練習', 'doushi', '普通', 'りんごを［食べる］〇（2秒）／みかんを［むく］〇（2秒）／ばななを［買う］×（3秒）／ぶどうを［洗う］〇（2秒）');
      it(new Date(cur.getTime() - 1800e3), '動詞の練習（復習）', 'doushifk', '復習', 'ばななを［買う］〇（2秒）', { qk: ['normal::b1'] });
      renderUsers();
    }""")
    pg.click("#t-fb"); pg.wait_for_timeout(300)
    pg.select_option("#fbUser", "Z7"); pg.wait_for_timeout(400)
    trs = pg.evaluate("""() => [...document.querySelectorAll('.fb-tbl tbody tr')].map(tr => [...tr.children].map(td => { const c = td.cloneNode(true); c.querySelectorAll('rt').forEach(x => x.remove()); return c.innerText.replace(/\\s+/g, ' ').trim(); }))""")
    for t in trs: print("   ", t)
    row = lambda *keys: next((t for t in trs if all(k in t[0] for k in keys)), None)
    a = row("助詞", "普通")
    check("A：同じ 難しさ・種類 → 数字と ↑", a and "先週 50% → 今週 90%" in a[3] and "上がりました" in a[3], a)
    bb = row("助詞", "難しい")
    check("B：問題が 少ないと 20ポイント ちがっても 矢印なし（数字は 出る）", bb and "先週 60% → 今週 80%" in bb[3] and "同じくらい" in bb[3] and "↑" not in bb[3], bb)
    c = row("助詞", "簡単")
    check("C：先週に 同じ 条件が なければ 空欄", c and c[3] == "", c)
    d = row("名詞", "宿題")
    check("D：指定の 宿題は 1行に まとめて くらべない", d and d[3] == "" and d[1] == "2回" and len([t for t in trs if "宿題" in t[0]]) == 1, d)
    e = row("名詞", "復習")
    check("E：復習は くらべない", e and e[3] == "", e)
    f1, f2 = row("動詞", "難しい"), row("動詞", "簡単")
    check("F：難しさが ちがう 記録とは くらべない（下がりました が 出ない）", f1 and f1[3] == "" and f2 is None and not any("下がりました" in t[3] for t in trs if "動詞" in t[0]), [f1, f2])
    g = row("名詞", "普通")
    check("G：数が 多くて はっきり 下がれば ↓", g and "先週 90% → 今週 70%" in g[3] and "下がりました" in g[3], g)
    goods = pg.evaluate("""() => [...document.querySelectorAll('.fb-good li')].map(li => { const c = li.cloneNode(true); c.querySelectorAll('rt').forEach(x => x.remove()); return c.innerText.replace(/\\s+/g, ' ').trim(); })""")
    for t in goods: print("   ", t)
    goods = [t.replace(" ", "") for t in goods]
    gq = lambda w: next((t for t in goods if w in t), None)
    check("×→〇：りんご（先週 × → 今週 〇）", gq("りんご") and "先週×→今週〇" in gq("りんご"), goods)
    check("×→〇：復習で できた ばななも（今週 ×〇）", gq("ばなな") and "今週×〇" in gq("ばなな"), goods)
    check("×→〇：先週も できた みかん・難しさが ちがう ぶどうは 出ない", not gq("みかん") and not gq("ぶどう") and len(goods) == 2, goods)
    check("×→〇：全部 〇の りんごが 先", goods and "りんご" in goods[0], goods)
    pg.uncheck("#fbGood"); pg.wait_for_timeout(200)
    check("×→〇を 外せる", pg.locator(".fb-good").count() == 0)
    pg.check("#fbGood"); pg.wait_for_timeout(200)
    check("表の 下に くらべかたの 説明", "たまたまの ちがいより" in pg.evaluate("(document.querySelector('.fb-tnote') || {}).innerText || ''").replace("\n", ""))
    pg.click("#fbAuto"); pg.wait_for_timeout(200)
    note = pg.input_value("#fbNote")
    check("ひとことの例：はっきり 上がった 行（難しさ つき）", "助詞の練習（普通・絵を 見て）" in note and "50% → 90%" in note, note)
    check("ひとことの例：×→〇の 問題", "まちがえた「りんごを［食べる］」「ばななを［買う］」が" in note, note)
    # 前の 週を えらぶと「前の 週 → この 週」
    pg.select_option("#fbWhen", "1"); pg.wait_for_timeout(300)
    check("前の 週を えらんだ ときは「先週・今週」と 書かない", "今週" not in pg.inner_text(".fb-tbl"), pg.inner_text(".fb-tbl")[:200])
    pg.select_option("#fbWhen", "0"); pg.wait_for_timeout(300)
    pg.locator(".fb-sheet").screenshot(path=f"{SHOTS}/fb_compare.png")
    check("ページの エラーなし", not errs, errs[:3])
    b.close()
print("BAD", BAD)
raise SystemExit(1 if BAD else 0)
