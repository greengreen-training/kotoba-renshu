"""録音の 練習：スマホ（390×598・375×520）で 1画面に おさまるか（2026-12-21 松本さん「スマホで1画面で見れるスマートなレイアウトに」）
   問題の 画面（はじめ・録音の あと・〇を つけた あと）、結果の 画面、五十音れんしゅう（録音）の 行の 画面"""
import os as _os
from playwright.sync_api import sync_playwright
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)
FITS = "() => ({ h: document.documentElement.scrollHeight, ih: innerHeight })"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    errs = []
    for W, H in [(390, 598), (375, 520)]:
        for app, k in [("koshou", 0), ("meishirec", 0), ("onseki", 0), ("aos", 0), ("hassei", 1), ("serifu2", 0), ("bun", 0)]:
            c = b.new_context(viewport={"width": W, "height": H + 66}, is_mobile=True, has_touch=True)
            pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f"http://localhost:8765/index.html#{app}"); pg.wait_for_timeout(1500)
            fr = pg.frames[1]
            fr.locator("#levels .level").nth(k).click(); pg.wait_for_timeout(1200)
            r = fr.evaluate(FITS); ok = [r["h"] <= r["ih"] + 1]
            fr.click("#recBtn"); pg.wait_for_timeout(1500); fr.click("#recBtn"); pg.wait_for_timeout(1300)
            r2 = fr.evaluate(FITS); ok.append(r2["h"] <= r2["ih"] + 1)
            if fr.locator("#jOk:visible").count():
                fr.click("#jOk"); pg.wait_for_timeout(1000); r3 = fr.evaluate(FITS); ok.append(r3["h"] <= r3["ih"] + 1)
            check(f"{W}×{H} {app}：問題の 画面が 1画面に おさまる", all(ok), [r, r2])
            c.close()
        c = b.new_context(viewport={"width": W, "height": H + 66}, is_mobile=True, has_touch=True)
        pg = c.new_page(); pg.goto("http://localhost:8765/index.html#gojuonrec"); pg.wait_for_timeout(1500)
        fr = pg.frames[1]
        fr.locator("#rows .rowbtn").first.click(); pg.wait_for_timeout(700)
        fr.locator("#ctrl .big").first.click(); pg.wait_for_timeout(1500); fr.locator("#ctrl .big").first.click(); pg.wait_for_timeout(1200)
        r = fr.evaluate(FITS)
        check(f"{W}×{H} 五十音れんしゅう（録音）：録音の あとも 1画面（録音の 一覧は 中で スクロール）", r["h"] <= r["ih"] + 1 and fr.locator("#takes").is_visible(), r)
        c.close()
    # タブレットの 大きさでは 今までどおり（2列に しない）
    c = b.new_context(viewport={"width": 820, "height": 1100}); pg = c.new_page(); pg.goto("http://localhost:8765/index.html#koshou"); pg.wait_for_timeout(1500)
    cols = pg.frames[1].evaluate("() => getComputedStyle(document.getElementById('levels')).gridTemplateColumns.split(' ').length")
    check("タブレットでは 難しさの ボタンは 1列の まま", cols == 1, cols)
    c.close()
    check("ページの エラーなし", not errs, errs[:3])
    b.close()
print("BAD", BAD)
raise SystemExit(1 if BAD else 0)
