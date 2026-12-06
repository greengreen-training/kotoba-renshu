"""聞いて えらぼう（聴覚的理解）と 絵の名前を言おう（呼称）のテスト（2026-12-06〜）
   聞く：4つの 種類 × 3つの 難しさで 最後まで 進む・聞き直しの 回数が 記録に 残る・こたえる 前は 文字を 見せない
   呼称：ヒントの 段階で 〇△× と 記録の ひとこと（ヒントなし・意味ヒントで・語頭音ヒントで・復唱…）"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json
from playwright.sync_api import sync_playwright
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)
CATCH = "() => { window.__res = null; const o = window.parent.postMessage.bind(window.parent); window.parent.postMessage = (m, t) => { if (m && m.gg === 'result') window.__res = m; o(m, t); }; }"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width": 420, "height": 860})
    for ty in ["word", "yn", "cmd", "story"]:
        for lv in ["easy", "normal", "hard"]:
            pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.add_init_script("window.GG_FIX = " + json.dumps({"lv": lv, "type": ty}) + ";")
            pg.goto("http://localhost:8766/kiku.html"); pg.wait_for_timeout(500); pg.evaluate(CATCH)
            hidden = pg.evaluate("document.getElementById('kkText').hidden")
            n = pg.evaluate("S.qs.length"); dist = pg.evaluate("S.qs.every(q => q.t !== 'word' || new Set(q.opts.map(o => o[1])).size === q.opts.length)")
            for k in range(n):
                if k == 1:
                    pg.click("#kkListen"); pg.click("#kkListen")
                pg.evaluate("""() => { const q = S.qs[S.i];
                  if (q.t === 'cmd') { const bs = [...document.querySelectorAll('#choices .kk-tok')]; q.tg.forEach(i => bs[i].click()); }
                  else { const b = [...document.querySelectorAll('#choices .ch')].find(x => x._ok); b.click(); } }""")
                pg.wait_for_timeout(40)
                if k == 0: shown = pg.evaluate("!document.getElementById('kkText').hidden && document.getElementById('kkText').innerText.length > 0")
                if k == 0 and lv == "normal": pg.screenshot(path=f"{SHOTS}/kiku_{ty}.png")
                pg.click("#next"); pg.wait_for_timeout(40)
            r = pg.evaluate("window.__res")
            check(f"聞く：{ty}・{lv}（{n}問 さいごまで・こたえる まで 文字なし・こたえたら 文字・聞き直し 2回）",
                  r and r["score"] == n and r["max"] == n and hidden and shown and dist and "聞き直し 2回" in r["items"][1], [r and r["items"][:2], hidden, shown, dist])
            pg.close()
    # まちがえると えらんだものが 残る（指示：ちがう 形を 押す）
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("window.GG_FIX = " + json.dumps({"lv": "hard", "type": "cmd", "n": 1}) + ";")
    pg.goto("http://localhost:8766/kiku.html"); pg.wait_for_timeout(400); pg.evaluate(CATCH)
    q = pg.evaluate("() => { const q = S.qs[0], bs = [...document.querySelectorAll('#choices .kk-tok')]; bs[q.tg[1]].click(); return q.order; }")
    pg.wait_for_timeout(50)
    note = pg.inner_text("#fb")
    check("聞く：指示（難しい）は 順番を まちがえると もう一度", q and "もう一度" in note, note)
    pg.close()
    for lv in ["easy", "hard"]:
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script("window.GG_FIX = " + json.dumps({"lv": lv, "n": 5}) + ";")
        pg.goto("http://localhost:8766/koshou.html"); pg.wait_for_timeout(500); pg.evaluate(CATCH)
        steps = []
        for k in range(5):
            h = min(k, 3)
            for _ in range(h): pg.click("#hintKs"); pg.wait_for_timeout(40)
            steps.append(pg.evaluate("document.getElementById('ksHint').innerText"))
            if k == 2 and lv == "easy": pg.screenshot(path=f"{SHOTS}/koshou_hint.png")
            pg.click("#doneBtn"); pg.click("#jNg" if k == 4 else "#jOk"); pg.wait_for_timeout(60)
            pg.click("#next"); pg.wait_for_timeout(40)
        r = pg.evaluate("window.__res")
        notes = [x.split("・", 1)[1] if "・" in x else "" for x in r["items"]]
        check(f"呼称：{lv} 〇△△××（ヒントなし・意味・語頭音・復唱・言えなかった）", r["marks"] == "〇△△××" and r["score"] == 2 and r["max"] == 5
              and "ヒントなし" in r["items"][0] and "意味ヒントで" in r["items"][1] and "語頭音ヒントで" in r["items"][2] and "復唱で 言えた" in r["items"][3] and "むずかしかった" in r["items"][4], r["items"])
        check(f"呼称：{lv} ヒントの 出かた（はじめは 何も なし → 意味 → はじめの 音 → ことば）", steps[0] == "" and "で はじまる" not in steps[1] and "で はじまる" in steps[2], steps[:3])
        pg.close()
    # お題（仲間）で しぼる
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("window.GG_FIX = " + json.dumps({"lv": "normal", "topics": ["fruit"]}) + ";")
    pg.goto("http://localhost:8766/koshou.html"); pg.wait_for_timeout(400)
    cats = pg.evaluate("[...new Set(S.qs.map(q => q.cat))]")
    check("呼称：お題（くだもの）だけ", cats == ["fruit"], cats)
    pg.close()
    check("ページの エラーなし", not errs, errs[:5])
    b.close()
print("BAD", BAD)
