"""まちがえた問題の復習（common.js の しくみ）を、選ぶ形の練習 全部で確かめる
   ・どの難しさ・しゅるいの問題も ためられ、復習で そのまま出せる（ページのエラーが出ない）
   ・復習で〇になった問題は消え、×のままの問題は残る
   ・復習の成績は review:true・難しさ「復習」で送られる
   ・声で こたえる練習（文をつくろう・セリフをいいましょう）には 付かない
   ・並べ替えは 復習でも 字が ことばの順のまま 出ない"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
B = "http://localhost:8766/"
APPS = ["eawase", "oto", "oto2", "gojuon", "narabe", "narabe2", "nakama", "meishi", "joshi", "doushi", "doushi2", "serifu", "kiku"]
NO_REVIEW = ["bun", "serifu2", "hassei"]

SEED = """() => {
  localStorage.clear();
  window.__msgs = []; window.addEventListener('message', e => { if (e.data && e.data.gg === 'result') window.__msgs.push(e.data); });
  const types = APP.types ? APP.types.map(t => t.key) : [null];
  let made = 0;
  for (const lv of ['easy', 'normal', 'hard']) for (const ty of types) {
    curType = ty; const qs = APP.make(lv, ty);
    fkSave(qs[0], lv, ty, 0); fkSave(qs[1], lv, ty, 0.5); made += 2;
  }
  curType = types[0]; renderTitle();
  return { made, saved: fkList().length };
}"""

def main():
    bad = 0
    def check(name, ok, info=""):
        nonlocal bad
        bad += not ok
        print("OK " if ok else "NG ", name, info if not ok else "")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for app in APPS:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(B + app + ".html"); pg.wait_for_timeout(400)
            r = pg.evaluate(SEED)
            n = min(r["saved"], 10)
            check(f"{app} ためる", r["saved"] == min(r["made"], 30), r)
            check(f"{app} はじめの画面のボタン", pg.locator("#fkTitle").is_visible() and f"{n}" in pg.inner_text("#fkTitle"), pg.inner_text("#fkTitle"))
            pg.click("#fkTitle"); pg.wait_for_timeout(250)
            check(f"{app} 復習中の印", pg.inner_text("#qno").startswith("復習"), pg.inner_text("#qno"))
            shown = 0
            for k in range(n):
                ok = pg.locator("#quiz").is_visible() and pg.evaluate("document.querySelector('#stage').innerHTML.length + document.querySelector('#choices').innerHTML.length") > 0
                if app in ("narabe", "narabe2"):
                    ok = ok and pg.evaluate("(() => { const q = S.qs[S.i], w = [...q.word], set = new Set(w); return q.tiles.filter(c => set.has(c)).join('') !== w.join(''); })()")
                shown += ok
                pg.evaluate(f"API.score({0 if k == 0 else 1})")   # 1問目だけ ×、ほかは 〇
                pg.wait_for_timeout(60); pg.click("#next"); pg.wait_for_timeout(120)
            check(f"{app} 復習で {n}問 出せる", shown == n, f"{shown}/{n} {errs[:2]}")
            res = pg.evaluate("({ meta: document.querySelector('#rMeta').textContent, left: fkList().length, msg: window.__msgs[window.__msgs.length - 1] || null })")
            check(f"{app} 〇は消え ×は残る", res["left"] == r["saved"] - (n - 1), res["left"])
            m = res["msg"] or {}
            check(f"{app} 復習の成績", m.get("review") is True and m.get("levelName") == "復習" and m.get("max") == n and "復習" in res["meta"], m)
            check(f"{app} 結果の画面のボタン", pg.locator("#fkResult").is_visible() == (res["left"] > 0))
            check(f"{app} 復習のあとは もう一度を出さない", not pg.locator("#again").is_visible())
            if app == "narabe": pg.screenshot(path=f"{SHOTS}/review_result.png")
            check(f"{app} ページのエラーなし", not errs, errs[:3])
            pg.close()
        for app in NO_REVIEW:
            pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(B + app + ".html"); pg.wait_for_timeout(400)
            r = pg.evaluate("() => { localStorage.clear(); const qs = APP.make('easy', APP.types ? APP.types[0].key : null); fkSave(qs[0], 'easy', null, 0); renderTitle(); return fkList().length; }")
            check(f"{app} 声の練習には付かない", r == 0 and not pg.locator("#fkTitle").is_visible() and not errs, [r, errs[:2]])
            pg.close()
        # 音の分析のための 記録の書き方（何文字目で 何を えらんだか・ねらい）
        pg = b.new_page(); pg.goto(B + "narabe.html"); pg.wait_for_timeout(400)
        w = pg.evaluate("() => { localStorage.clear(); start('easy'); const q = S.qs[0], c = [...q.word]; const btn = [...document.querySelectorAll('#choices .ch')].find(x => x.textContent !== c[0]); btn.click(); return S.wrong[0] || ''; }")
        check("並べ替え：まちがえた字の書き方", bool(__import__("re").match(r"^.+（(順番ちがい・)?1文字目は .+）$", w)), w)
        pg.goto(B + "oto.html"); pg.wait_for_timeout(400)
        w = pg.evaluate("() => { localStorage.clear(); curType = 'single'; start('easy'); const q = S.qs[0], c = [...q.word][q.blank]; const btn = [...document.querySelectorAll('#choices .ch')].find(x => x.textContent !== c); btn.click(); return [S.wrong[0] || '', APP.itemTarget(q), q.blank + 1]; }")
        check("音を選ぶ：まちがえた字の書き方・ねらい", bool(__import__("re").match(r"^.+（\d+文字目は .+）$", w[0])) and w[1] == str(w[2]), w)
        pg.goto(B + "gojuon.html"); pg.wait_for_timeout(400)
        w = pg.evaluate("() => { localStorage.clear(); start('easy'); const q = S.qs[0]; const btn = [...document.querySelectorAll('#choices .ch')].find(x => x.textContent !== q.ans[0]); btn.click(); return S.wrong[0] || ''; }")
        check("50音ならべ：まちがえた字の書き方", bool(__import__("re").match(r"^.+（正しくは .+）$", w)), w)
        pg.close()
        # ふだんの練習で〇になったら消える
        pg = b.new_page(); pg.goto(B + "meishi.html"); pg.wait_for_timeout(400)
        left = pg.evaluate("() => { localStorage.clear(); const q = APP.make('easy')[0]; S = { lv:'easy', qs:[q], i:0 }; fkSave(q, 'easy', null, 0); const a = fkList().length; fkSave(q, 'easy', null, 1); return [a, fkList().length]; }")
        check("ふだんの練習で〇なら消える", left == [1, 0], left)
        pg.goto(B + "narabe.html"); pg.wait_for_timeout(400)
        pg.evaluate(SEED); pg.click("#fkTitle"); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{SHOTS}/review_quiz.png")
        pg.close()
        # メニューの「まちがえた 問題の 復習」：ためた練習だけ ボタンが出て、押すと すぐ 復習
        pg = b.new_page(viewport={"width": 900, "height": 1100}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://localhost:8765/"); pg.wait_for_timeout(800)
        check("メニュー：ためる前は 復習の欄なし", not pg.locator("#fkBox").is_visible())
        pg.click('.app[data-app="narabe"]'); pg.wait_for_timeout(800)
        fr = pg.frames[1]
        fr.evaluate("() => { const qs = APP.make('easy'); S = { lv:'easy', qs, i:0 }; qs.slice(0, 3).forEach(q => fkSave(q, 'easy', null, 0)); renderTitle(); }")
        wait = fr.evaluate("() => { const b = document.getElementById('fkTitle'); return { vis: !b.hidden, dis: b.disabled, txt: b.innerText }; }")
        check("3問では まだ 復習できない（あと 2問）", wait["vis"] and wait["dis"] and "あと 2" in wait["txt"].replace("もん", "").replace("\n", " "), wait)
        fr.evaluate("toMenu()"); pg.wait_for_timeout(500)
        check("メニュー：3問では 復習の欄なし", not pg.locator("#fkBox").is_visible())
        pg.click('.app[data-app="narabe"]'); pg.wait_for_timeout(800); fr = pg.frames[1]
        fr.evaluate("() => { const qs = APP.make('normal'); S = { lv:'normal', qs, i:0 }; qs.slice(0, 2).forEach(q => fkSave(q, 'normal', null, 0)); }")
        fr.evaluate("toMenu()"); pg.wait_for_timeout(500)
        btns = pg.locator("#fkBox .fk-go")
        check("メニュー：5問 たまると 並べ替えの 復習", pg.locator("#fkBox").is_visible() and btns.count() == 1 and btns.first.get_attribute("data-fk") == "narabe" and "5" in btns.first.inner_text(), [btns.count(), pg.inner_text("#fkBox")[:120] if pg.locator("#fkBox").count() else ""])
        pg.locator("#fkBox").screenshot(path=f"{SHOTS}/menu_review.png")
        btns.first.click(); pg.wait_for_timeout(900)
        fr = pg.frames[1]
        st = fr.evaluate("() => ({ review: !!(S && S.review), n: S ? S.qs.length : 0, qno: document.getElementById('qno').textContent, quiz: !document.getElementById('quiz').hidden })")
        check("メニュー：押すと すぐ 復習", st["review"] and st["n"] == 5 and st["quiz"] and st["qno"].startswith("復習"), st)
        for k in range(5):
            fr.evaluate("API.score(1)"); fr.wait_for_timeout(60); fr.click("#next"); fr.wait_for_timeout(120)
        check("メニュー：復習のあと メニューへ もどる", "メニューへ" in fr.inner_text("#home") and not fr.locator("#again").is_visible())
        fr.click("#home"); pg.wait_for_timeout(500)
        check("メニュー：全部 〇なら 欄が消える", not pg.locator("#menu").is_hidden() and not pg.locator("#fkBox").is_visible())
        check("メニュー：ページのエラーなし", not errs, errs[:3])
        pg.close()
        # 利用者ごとの くわしい 設定（成績一覧の［詳細設定］→ GG_FIX）
        pg = b.new_page(); pg.add_init_script("window.GG_FIX = { lv: 'easy', type: '', topics: [], n: 3, opts: null, tries: 1, hint: false, limit: 0, big: true };")
        pg.goto(B + "narabe.html"); pg.wait_for_timeout(500)
        r1 = pg.evaluate("""() => { const q = S.qs[0], c = [...q.word]; const w = [...document.querySelectorAll('#choices .ch')].find(x => !c.includes(x.textContent));
          const before = document.documentElement.classList.contains('gg-big'); if (w) w.click(); else { const o = [...document.querySelectorAll('#choices .ch')].find(x => x.textContent !== c[0]); o.click(); }
          return { big: before, res: S.res.slice(), n: S.qs.length, maxMiss: maxMiss() }; }""")
        check("詳細設定：1回だけ（1回まちがえると ×）・大きい字", r1["big"] and r1["maxMiss"] == 1 and r1["res"] == [0] and r1["n"] == 3, r1)
        pg.close()
        pg = b.new_page(); pg.add_init_script("window.GG_FIX = { lv: 'normal', type: '', topics: [], n: 2, opts: null, tries: 0, hint: true, limit: 0, big: false };")
        pg.goto(B + "meishi.html"); pg.wait_for_timeout(500)
        r2 = pg.evaluate("""() => { const h = document.getElementById('hintBtn'); if (!h) return { hint: false };
          const n0 = [...document.querySelectorAll('#choices .ch')].filter(b => !b.disabled).length; h.click();
          const n1 = [...document.querySelectorAll('#choices .ch')].filter(b => !b.disabled).length, gone = [...document.querySelectorAll('#choices .ch.hinted')].every(b => b._ok === false);
          [...document.querySelectorAll('#choices .ch')].find(b => b._ok).click(); return { hint: true, n0, n1, gone, res: S.res.slice() }; }""")
        check("詳細設定：ヒント（まちがいが 1つ 消える・正解でも △）", r2["hint"] and r2["n1"] == r2["n0"] - 1 and r2["gone"] and r2["res"] == [0.5], r2)
        pg.close()
        pg = b.new_page(); pg.add_init_script("window.GG_FIX = { lv: 'easy', type: '', topics: [], n: 2, opts: null, tries: 0, hint: false, limit: 10, big: false };")
        pg.goto(B + "joshi.html"); pg.wait_for_timeout(500)
        bar = pg.locator("#limitBar").is_visible()
        pg.wait_for_timeout(10800)
        r3 = pg.evaluate("() => ({ res: S.res.slice(), late: S.det && S.det[0] && S.det[0].late, next: !document.getElementById('next').hidden })")
        check("詳細設定：制限時間（時間が来たら ×・時間切れ）", bar and r3["res"] == [0] and r3["late"] and r3["next"], [bar, r3])
        pg.close()
        # 版の表示：アプリと成績一覧で 同じ 版（組み立てた日時）
        import re as _re
        pg = b.new_page(); pg.goto("http://localhost:8765/"); pg.wait_for_timeout(500); va = pg.inner_text("#appVer")
        pg.goto("http://localhost:8765/seiseki.html"); pg.wait_for_timeout(500); vs = pg.inner_text("#staffVer"); pg.close()
        check("版の表示（アプリと成績一覧で同じ）", bool(_re.fullmatch(r"版 \d{4}-\d{2}-\d{2} \d{2}:\d{2}", va)) and va == vs, [va, vs])
        b.close()
    print("BAD", bad)

main()
