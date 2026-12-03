"""音ごとの発声（AOS）と 職員の お手本の 録音の テスト
   練習：段階（①〜⑤）・ねらいの 音（お題）で 出る 問題 → 成績一覧で お手本を 録音・保存（受け取りスクリプト 版7）→ 利用者の アプリが その 声を 使う"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json, subprocess, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright
DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
GAS = "http://localhost:8797/"
srv = subprocess.Popen(["node", f"{ROOT}/scripts/gas_server.js", f"{ROOT}/work/deliver/成績受け取りスクリプト.gs", "8797", "testpass"], stdout=subprocess.PIPE)
srv.stdout.readline()
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)
def gas(route):
    req = route.request; q = urllib.parse.urlparse(req.url).query
    r = urllib.request.urlopen(urllib.request.Request(GAS, data=(req.post_data or "").encode(), method="POST")) if req.method == "POST" else urllib.request.urlopen(GAS + "?" + q)
    route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}, body=r.read())
def get(q): return json.loads(urllib.request.urlopen(GAS + "?" + q).read())
ARGS = ["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"]
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS)
        errs = []
        # ---------- 練習 ----------
        ctx = b.new_context(viewport={"width": 390, "height": 844}, permissions=["microphone"])
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append("aos:" + str(e)))
        pg.goto("http://localhost:8766/aos.html"); pg.wait_for_timeout(500)
        t = pg.evaluate("() => [...document.querySelectorAll('#levels .level')].map(b => b.dataset.type)")
        check("段階の ボタン（①〜⑤と まぜる）", t == ["rep", "comb", "head", "mid", "phrase", "mix"], t)
        d = pg.evaluate("""() => { const keys = AOS_ALL.map(q => q.say); return { n: AOS_ALL.length, snd: AOS_DATA.length, long: keys.filter(k => k.length > 40), kanji: keys.filter(k => /[一-鿿]/.test(k)), br: AOS_ALL.filter(q => /[\\[\\]]/.test(q.plain)).length,
          per: AOS_DATA.map(s => [s.key, AOS_STAGES.map(([st]) => AOS_ALL.filter(q => q.snd === s.key && q.st === st).length).join(',')]) }; }""")
        check(f"問題の 一覧（{d['snd']}音・{d['n']}問。読みは かなだけ）", d["snd"] >= 13 and d["n"] > 250 and not d["long"] and not d["kanji"] and d["br"] == 0 and all(all(int(x) >= 3 for x in v.split(",")) for _, v in d["per"]), d)
        pg.click('.level[data-type="rep"]'); pg.wait_for_timeout(300)
        q = pg.evaluate("() => ({ n: S.qs.length, st: [...new Set(S.qs.map(q => q.st))], big: document.querySelector('.sw-big').innerText, instr: document.getElementById('instr').innerText })")
        check("① くり返し：「ぱ・ぱ・ぱ」の 形・3回 くり返す 説明", q["n"] == 10 and q["st"] == ["rep"] and q["big"].count("・") == 2 and "3回" in q["instr"], q)
        pg.screenshot(path=f"{SHOTS}/aos_rep.png", full_page=True)
        pg.close()
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append("aos:" + str(e)))
        pg.add_init_script("window.GG_FIX = { type: 'phrase', topics: ['k'] };")
        pg.goto("http://localhost:8766/aos.html"); pg.wait_for_timeout(500)
        q = pg.evaluate("() => S && ({ st: [...new Set(S.qs.map(q => q.st))], snd: [...new Set(S.qs.map(q => q.snd))], ruby: !!document.querySelector('.sw-big ruby'), lab: APP.itemLabel(S.qs[0]) })")
        check("職員が 決めた 段階（⑤文）と 音（か行）だけ・ふりがな付き", q and q["st"] == ["phrase"] and q["snd"] == ["k"] and q["ruby"] and "[" not in q["lab"], q)
        pg.screenshot(path=f"{SHOTS}/aos_phrase.png", full_page=True)
        pg.close()
        # ---------- 職員：お手本の 録音 ----------
        st = b.new_context(viewport={"width": 1200, "height": 1000}, permissions=["microphone"]); st.route("https://script.google.com/**", gas)
        sp = st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:" + str(e)))
        sp.goto(BASE + "seiseki.html")
        sp.click("#t-model"); sp.wait_for_timeout(200)
        check("読みこむ 前は 案内が 出る", "読みこむ" in sp.inner_text("#mdMsg"), sp.inner_text("#mdMsg"))
        sp.click("#t-setup")
        sp.fill("#cfgUrl", f"https://script.google.com/macros/s/{DEP}/exec"); sp.fill("#cfgKey", "testpass"); sp.fill("#cfgApp", BASE)
        sp.click("#saveCfg"); sp.wait_for_timeout(800)
        sp.click("#t-data"); sp.click("#reload"); sp.wait_for_timeout(800)
        sp.click("#t-model"); sp.select_option("#mdSnd", "p"); sp.wait_for_timeout(200)
        n = sp.locator(".md-row").count()
        check("ぱ行の 問題が 段階ごとに 並ぶ", n >= 20 and sp.locator(".md-st h3").count() == 5 and "0 こ" in sp.inner_text("#mdMsg"), [n, sp.inner_text("#mdMsg")])
        row = sp.locator('.md-row[data-md="ぱぱぱ"]')
        row.locator("[data-mdrec]").click(); sp.wait_for_timeout(1500)
        check("録音中は「とめる」", "とめる" in row.locator("[data-mdrec]").inner_text(), row.inner_text())
        row.locator("[data-mdrec]").click(); sp.wait_for_timeout(600)
        check("録った あと：まだ 保存して いない・保存できる", "まだ 保存" in row.inner_text() and row.locator("[data-mdsave]").is_enabled(), row.inner_text())
        row.locator("[data-mdsave]").click(); sp.wait_for_timeout(800)
        check("保存すると ✓ 保存ずみ", "保存ずみ" in row.inner_text() and "保存しました" in sp.inner_text("#mdMsg"), [row.inner_text(), sp.inner_text("#mdMsg")])
        sp.screenshot(path=f"{SHOTS}/aos_staff.png", full_page=False)
        # もう1つ 録って 消す
        r2 = sp.locator('.md-row[data-md="ぴぴぴ"]')
        r2.locator("[data-mdrec]").click(); sp.wait_for_timeout(800); r2.locator("[data-mdrec]").click(); sp.wait_for_timeout(500)
        r2.locator("[data-mdsave]").click(); sp.wait_for_timeout(800)
        sp.once("dialog", lambda dlg: dlg.accept())
        r2.locator("[data-mddel]").click(); sp.wait_for_timeout(800)
        check("消すと「まだ ありません」", "まだ ありません" in r2.inner_text(), r2.inner_text())
        mm = get("menu=7")
        check("受け取り先：利用者の メニューに お手本の 名前（版7）", mm.get("v") == 7 and mm.get("models") == ["ぱぱぱ"], mm.get("models"))
        md = get("model=" + urllib.parse.quote("ぱぱぱ"))
        check("受け取り先：?model= で 声が 読める（パスワード なし）", md.get("ok") and md.get("data"), md)
        check("受け取り先：ない 名前は notfound", get("model=" + urllib.parse.quote("ぴぴぴ")).get("error") == "notfound", "")
        bad = json.loads(urllib.request.urlopen(urllib.request.Request(GAS, data=json.dumps({"action": "setmodel", "key": "wrong", "name": "x", "data": "AAAA"}).encode(), method="POST")).read())
        check("受け取り先：パスワードが ちがうと 保存できない", bad.get("error") == "password", bad)
        # ---------- 利用者の アプリ ----------
        uc = b.new_context(viewport={"width": 420, "height": 900}, permissions=["microphone"]); uc.route("https://script.google.com/**", gas)
        up = uc.new_page(); up.on("pageerror", lambda e: errs.append("app:" + str(e)))
        up.goto(BASE + f"?u=7&s={DEP}"); up.wait_for_timeout(1500)
        up.locator('.app[data-app="aos"]').click(); up.wait_for_timeout(1200)
        fr = up.frames[1]
        g = fr.evaluate("() => ({ m: window.GG_MODELS, src: typeof window.GG_MODEL_SRC === 'string' && window.GG_MODEL_SRC.endsWith('?model=') })")
        check("アプリ：練習に お手本の 一覧と 読み先が 渡る", g["m"] == {"ぱぱぱ": True} and g["src"], g)
        u = fr.evaluate("() => modelSrc('ぱぱぱ')")
        check("アプリ：STの 声を 受け取り先から 読む", isinstance(u, str) and u.startswith("data:audio/"), str(u)[:60])
        fr.click('.level[data-type="rep"]'); up.wait_for_timeout(300)
        fr.evaluate("() => { S.qs[0] = Object.assign({}, AOS_ALL.find(q => q.say === 'ぱぱぱ')); renderQ(); }"); up.wait_for_timeout(200)
        check("アプリ：STの 声が ある 問題は お手本に「ST」の しるし", fr.locator("#modelBtn .sw-st").count() == 1 and fr.evaluate("playModel('ぱぱぱ', 'ぱぱぱ')") == "st", fr.inner_text("#modelBtn"))
        up.screenshot(path=f"{SHOTS}/aos_app.png", full_page=False)
        check("ページの エラーなし", not errs, errs[:5])
        b.close()
finally:
    srv.terminate()
print("BAD", BAD)
