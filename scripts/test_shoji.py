"""字を書こう（書字）のテスト：ペン（指）で 書く → なぞり書き・見て書く は 自動で 〇△×、絵を見て書く・聞いて書く は こたえと くらべて 自分で つける"""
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
DRAW = """(mode) => {
  /* いまの 字の 形を 細くした 点を、ペンで 書いた ように 画面の 上から おさえる（mode='bad' は 横線 1本だけ） */
  const q = S.qs[S.i], cv = document.getElementById('sjCv'), r = cv.getBoundingClientRect(), N = 64;
  const k = document.querySelectorAll('#sjDone canvas').length, ch = q.chars[k];
  let pts = [];
  if (mode === 'bad') { for (let x = 0.2; x <= 0.8; x += 0.02) pts.push([x, 0.5]); }
  else { const m = sjGlyph(ch, N), sk = sjThin(m, N); for (let i = 0; i < N * N; i++) if (sk[i]) pts.push([(i % N) / N, Math.floor(i / N) / N]); }
  const ev = (type, p) => cv.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'pen', clientX: r.left + p[0] * r.width, clientY: r.top + p[1] * r.height, pressure: 0.5 }));
  if (mode === 'bad') { ev('pointerdown', pts[0]); pts.slice(1).forEach(p => ev('pointermove', p)); ev('pointerup', pts[pts.length - 1]); }
  else pts.forEach(p => { ev('pointerdown', p); ev('pointerup', p); });
  return pts.length;
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width": 420, "height": 900}, has_touch=True)
    def run(ty, lv, mode="good", n=2, judge="1"):
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script("window.GG_FIX = " + json.dumps({"lv": lv, "type": ty, "n": n}) + ";")
        pg.goto("http://localhost:8766/shoji.html"); pg.wait_for_timeout(900); pg.evaluate(CATCH)
        for qi in range(n):
            nch = pg.evaluate("S.qs[S.i].chars.length")
            for k in range(nch):
                pg.evaluate(DRAW, mode); pg.wait_for_timeout(30)
                if qi == 0 and k == 0: pg.screenshot(path=f"{SHOTS}/shoji_{ty}_{lv}.png")
                pg.click("#sjNext"); pg.wait_for_timeout(60)
            if ty in ("name", "dict"):
                pg.click(f'#sjJudge [data-pt="{judge}"]'); pg.wait_for_timeout(60)
                if qi == 0: pg.screenshot(path=f"{SHOTS}/shoji_{ty}_{lv}_ans.png")
            pg.click("#next"); pg.wait_for_timeout(60)
        r = pg.evaluate("window.__res"); pg.close(); return r
    r = run("trace", "easy")
    check("なぞり書き（ひらがな 1字）：お手本どおり 書くと 〇・一致 %", r and r["marks"] == "〇〇" and all("一致" in x for x in r["items"]), r and r["items"])
    r = run("trace", "easy", "bad")
    check("なぞり書き：横線だけでは 〇に ならない", r and "〇" not in r["marks"], r and r["items"])
    r = run("copy", "normal")
    check("見て書く（2〜4字の ことば）：1字ずつ 書いて 〇", r and r["marks"] == "〇〇" and r["typeName"].startswith("見て 書く"), r and [r["marks"], r["items"], r["typeName"]])
    r = run("copy", "hard")
    check("見て書く（漢字）", r and r["marks"] == "〇〇", r and r["items"])
    r = run("name", "easy", judge="0.5")
    check("絵を見て書く：こたえと くらべて 自分で △（近さ %）", r and r["marks"] == "△△" and all("近さ" in x and "自分で△" in x for x in r["items"]), r and r["items"])
    r = run("dict", "hard", judge="1")
    check("聞いて書く（漢字）：自分で 〇", r and r["marks"] == "〇〇" and all("自分で〇" in x for x in r["items"]), r and r["items"])
    # 書かずに 押すと 進まない
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("window.GG_FIX = {lv:'easy', type:'trace', n:1};"); pg.goto("http://localhost:8766/shoji.html"); pg.wait_for_timeout(600)
    pg.click("#sjNext"); pg.wait_for_timeout(60)
    check("書かずに 押すと「書いてから」", "書いてから" in pg.inner_text("#fb").replace(" ", "") or "書" in pg.inner_text("#fb"), pg.inner_text("#fb"))
    # 1画もどす・消す
    pg.evaluate(DRAW, "bad"); pg.evaluate(DRAW, "bad"); pg.click("#sjUndo"); pg.wait_for_timeout(30)
    pg.click("#sjClear"); pg.wait_for_timeout(30); pg.click("#sjNext"); pg.wait_for_timeout(60)
    check("消すと また 書いてから", pg.evaluate("document.querySelectorAll('#sjDone canvas').length") == 0)
    pg.close()
    check("ページの エラーなし", not errs, errs[:5])
    b.close()
print("BAD", BAD)
