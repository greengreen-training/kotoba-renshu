"""名詞の練習（録音）・動詞の練習（録音）のテスト
   文 ぜんぶを 声に 出して 言う：録音 → 自分の 声 → ヒント（簡単：選択肢／普通：はじめの 1字）→ こたえ → 〇× と 記録の 名前"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok
    print("OK " if ok else "NG ", name, "" if ok else info)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, permissions=["microphone"])
    errs = []
    for app, nm in [("meishirec", "名詞"), ("doushirec", "動詞")]:
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://localhost:8766/{app}.html"); pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__msgs = []; window.addEventListener('message', e => { if (e.data && e.data.gg) window.__msgs.push(e.data.gg + ':' + (e.data.label || '')); }); }")
        pg.click('.level[data-lv="normal"]'); pg.wait_for_timeout(300)
        st = pg.evaluate("() => ({ n: S.qs.length, blank: !!document.getElementById('blank'), rec: !!document.getElementById('recBtn'), choices: document.querySelectorAll('#choices .choice').length, instr: document.getElementById('instr').innerText })")
        check(f"{nm}：空欄の 文・録音の ボタン・選択肢なし（10問）", st["n"] == 10 and st["blank"] and st["rec"] and st["choices"] == 0 and "声" in st["instr"], st)
        pg.click("#recBtn"); pg.wait_for_timeout(1500); pg.click("#recBtn"); pg.wait_for_timeout(800)
        lab = pg.evaluate("APP.itemLabel(S.qs[0])")
        r = pg.evaluate("() => ({ play: !document.getElementById('playBtn').hidden, msgs: window.__msgs })")
        check(f"{nm}：録音 → 自分の 声を 聞ける・声を メニューに 渡す（名前は 問題の 名前）", r["play"] and ("audio:" + lab) in r["msgs"], [lab, r])
        pg.click("#sayHintBtn"); pg.wait_for_timeout(100)
        h = pg.evaluate("() => ({ t: document.getElementById('sayHint').innerText, ans: P(S.qs[0].a || S.qs[0].answer) })")
        check(f"{nm}：普通の ヒントは はじめの 1字", "はじめの" in h["t"] and "…" in h["t"], h)
        pg.click("#ansBtn"); pg.wait_for_timeout(200)
        a = pg.evaluate("() => ({ filled: document.getElementById('blank').classList.contains('filled'), judge: !document.getElementById('judge').hidden })")
        check(f"{nm}：こたえを 見ると 空欄が うまり 〇×が 出る", a["filled"] and a["judge"], a)
        pg.click("#jOk"); pg.wait_for_timeout(200)
        check(f"{nm}：ヒントの あとの 〇 は △（0.5点）", pg.evaluate("S.res[0]") == 0.5 and "ヒント" in pg.inner_text("#fb"), pg.inner_text("#fb"))
        pg.click("#next"); pg.wait_for_timeout(200)
        pg.click("#ansBtn"); pg.click("#jNg"); pg.wait_for_timeout(200)
        check(f"{nm}：× は こたえの 文を 出す", pg.evaluate("S.res[1]") == 0 and "こたえ" in pg.inner_text("#fb"), pg.inner_text("#fb"))
        pg.screenshot(path=f"{SHOTS}/sayrec_{app}.png", full_page=True)
        pg.evaluate("() => { show('title'); start('easy'); }"); pg.wait_for_timeout(200)
        pg.click("#sayHintBtn"); pg.wait_for_timeout(100)
        o = pg.evaluate("() => ({ n: document.querySelectorAll('#sayHint .sh-o').length })")
        check(f"{nm}：簡単の ヒントは えらぶ ことば（3つ）", o["n"] == 3, o)
        pg.screenshot(path=f"{SHOTS}/sayrec_{app}_easy.png", full_page=True)
        # 全部の 問題で 文が 作れる（ふりがなの 形・ラベル）
        allq = pg.evaluate("""() => { const out = []; ['easy','normal','hard'].forEach(lv => { for (let k = 0; k < 30; k++) APP.make(lv).forEach(q => out.push(APP.itemLabel(q))); }); return [...new Set(out)]; }""")
        check(f"{nm}：問題の 名前に 空欄の こたえ［…］が 入る（{len(allq)}問）", len(allq) > 20 and all("［" in x and "］" in x and "[" not in x for x in allq), allq[:5])
        pg.close()
    check("ページの エラーなし", not errs, errs[:3])
    b.close()
print("BAD", bad)
