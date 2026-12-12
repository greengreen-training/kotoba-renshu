"""指定の 宿題（職員が 問題を 1問ずつ えらぶ）のテスト
   成績一覧で えらぶ → 受け取りスクリプト（本物の .gs を にせもので）→ 利用者の アプリの いちばん上に 大きく 出る → えらんだ 問題だけが えらんだ 順に 出る"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json, subprocess, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright
DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
GAS = "http://localhost:8798/"
srv = subprocess.Popen(["node", f"{ROOT}/scripts/gas_server.js", f"{ROOT}/work/deliver/成績受け取りスクリプト.gs", "8798", "testpass"], stdout=subprocess.PIPE)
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
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        errs = []
        st = b.new_context(viewport={"width": 1200, "height": 1000}); st.route("https://script.google.com/**", gas)
        sp = st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:" + str(e)))
        sp.goto(BASE + "seiseki.html")
        sp.click("#t-setup")
        sp.fill("#cfgUrl", f"https://script.google.com/macros/s/{DEP}/exec"); sp.fill("#cfgKey", "testpass"); sp.fill("#cfgApp", BASE)
        sp.click("#saveCfg"); sp.wait_for_timeout(800)
        pd = sp.evaluate("() => ({ meishi: PICKDEF.meishi.length, doushi2: PICKDEF.doushi2.length, gojuon: !!PICKDEF.gojuon })")
        check("えらべる 問題の 一覧（名詞・動詞（上級）あり、50音ならべは なし）", pd["meishi"] > 50 and pd["doushi2"] > 50 and not pd["gojuon"], pd)
        sp.click("#t-menu"); sp.fill("#mNew", "7"); sp.click("#mPick"); sp.wait_for_timeout(300)
        row = lambda name: sp.locator(".m-row", has=sp.locator(".m-on span", has_text=name)).first
        m = row("名詞の練習")
        m.locator("input[data-f=on]").check(); sp.wait_for_timeout(100)
        m.locator("[data-detopen]").click(); sp.wait_for_timeout(100)
        m.locator("[data-popen]").first.click(); sp.wait_for_timeout(150)
        check("問題を えらぶ 欄が 出る（難しさごと）", m.locator("[data-pk]").count() == pd["meishi"] and m.locator(".m-picks legend").count() == 3, m.locator("[data-pk]").count())
        m.locator("[data-pq]").fill("飲む"); sp.wait_for_timeout(200)
        m = row("名詞の練習")
        n_drink = m.locator("[data-pk]").count()
        check("ことばで さがす（飲む）", 1 <= n_drink < 10 and all("飲む" in t for t in [x.inner_text() for x in m.locator(".m-picks .m-tp").all()]), n_drink)
        keys, labels = [], []
        for k in range(2):
            cb = row("名詞の練習").locator("[data-pk]").nth(k); keys.append(cb.get_attribute("data-pk")); labels.append(row("名詞の練習").locator(".m-picks .m-tp").nth(k).inner_text()); cb.check(); sp.wait_for_timeout(120)
        row("名詞の練習").locator("[data-pq]").fill(""); sp.wait_for_timeout(200)
        # 「難しい」の まとまりから 1問 足す（えらんだ 順： 飲む2つ → 難しい1つ）
        hard = row("名詞の練習").locator(".m-picks fieldset", has_text="難しい").locator("[data-pk]")
        for k in range(hard.count()):
            if not hard.nth(k).is_checked():
                keys.append(hard.nth(k).get_attribute("data-pk")); labels.append(row("名詞の練習").locator(".m-picks fieldset", has_text="難しい").locator(".m-tp").nth(k).inner_text()); hard.nth(k).check(); break
        sp.wait_for_timeout(150)
        check("えらんだ 順の 一覧（3問）", row("名詞の練習").locator(".m-psel li").count() == 3 and "3問" in row("名詞の練習").locator(".m-pn").inner_text(), row("名詞の練習").locator(".m-psel").inner_text())
        sp.screenshot(path=f"{SHOTS}/pick_staff.png", full_page=False)
        row("名詞の練習").locator("select[data-f=times]").select_option("2"); sp.wait_for_timeout(100)
        sp.click("#mSave"); sp.wait_for_timeout(800)
        mm = get("menu=7")
        it = mm["items"][0] if mm.get("items") else {}
        check("保存：pick（えらんだ 順）・問題数・回数", it.get("pick") == keys and it.get("n") == 3 and it.get("times") == 2, it)
        check("いまの メニューの 文", "指定の 宿題 3問" in sp.inner_text("#mNow"), sp.inner_text("#mNow")[:200])
        # ---------- 利用者の アプリ ----------
        uc = b.new_context(viewport={"width": 420, "height": 900}); uc.route("https://script.google.com/**", gas)
        up = uc.new_page(); up.on("pageerror", lambda e: errs.append("app:" + str(e)))
        up.goto(BASE + f"?u=7&s={DEP}"); up.wait_for_timeout(1500)
        check("アプリ：はじめは 入り口だけ（宿題・いつもの 練習）", up.locator("#doorBox").is_visible() and not up.locator("#hwBig").is_visible() and up.locator("#menu .stage:visible").count() == 0, up.inner_text("#menu")[:200])
        up.click("#doorHw"); up.wait_for_timeout(300)
        hb = up.locator("#hwBig")
        top = up.evaluate("() => { const h = document.getElementById('hwBig'), f = document.getElementById('fbBox'), pl = document.getElementById('planBox'); return h.compareDocumentPosition(pl) & 4; }")
        check("アプリ：いちばん上に 大きな 宿題（3問・あと2回）", hb.is_visible() and "3" in hb.inner_text() and "あと 2" in hb.inner_text() and top, hb.inner_text() if hb.count() else "")
        fs = up.evaluate("() => parseFloat(getComputedStyle(document.querySelector('#hwBig h2')).fontSize)")
        check("アプリ：見出しの 字が 大きい（30px 以上）", fs >= 30, fs)
        up.screenshot(path=f"{SHOTS}/pick_app.png", full_page=False)
        up.locator(".hb-go").first.click(); up.wait_for_timeout(1500)
        fr = up.frames[1]
        q = fr.evaluate("() => ({ fix: window.GG_FIX.pick, pick: !!(S && S.pick), labels: S.qs.map(q => APP.itemLabel(q)), qno: document.getElementById('qno').innerText, quiz: !document.getElementById('quiz').hidden })")
        check("練習：えらんだ 問題だけが えらんだ 順に 出る", q["pick"] and q["quiz"] and q["labels"] == labels and q["qno"].startswith("宿題 1 / 3"), [q, labels])
        fr.evaluate("() => { window.__res = null; const orig = window.parent.postMessage.bind(window.parent); window.parent.postMessage = (m, o) => { if (m && m.gg === 'result') window.__res = m; orig(m, o); }; }")
        for k in range(3):
            fr.evaluate("() => { const q = S.qs[S.i], b = [...document.querySelectorAll('#choices .ch')].find(x => x._ok); b.click(); }"); up.wait_for_timeout(250)
            fr.click("#next"); up.wait_for_timeout(250)
        res = fr.evaluate("window.__res")
        check("練習：記録は「宿題（指定 3問）」", res and res["levelName"] == "宿題（指定 3問）" and res["max"] == 3 and res["score"] == 3, res)
        check("練習：もう一度は 同じ 3問", "同じ 3問" in fr.inner_text("#again").replace("おな", ""), fr.inner_text("#again"))
        up.click("#backBtn"); up.wait_for_timeout(300)
        if up.locator("#leaveScrim").is_visible(): up.click("#leaveBtn")
        up.wait_for_timeout(800)
        check("アプリ：1回 やると あと1回", "あと 1" in up.inner_text("#hwBig"), up.inner_text("#hwBig"))
        # いつもの 練習：全部が 宿題でも、全部の 練習は 出さない。宿題に 出した 練習だけ（宿題の 回数・えらんだ 問題 なし）（2026-12-12）
        up.click("#viewBack"); up.wait_for_timeout(300); up.click("#doorUsual"); up.wait_for_timeout(400)
        cards = up.locator("#planBox .app")
        check("アプリ：いつもの 練習は 指定の 練習だけ（全部の 練習は 出ない）", up.locator("#menu .stage:visible").count() == 0 and up.locator("#planBox").is_visible() and cards.count() == 1
              and "名詞" in cards.first.inner_text() and "宿題" not in cards.first.inner_text().replace("しゅくだい", ""), [up.locator("#menu .stage:visible").count(), cards.count(), up.inner_text("#planBox")[:200]])
        up.evaluate("() => { location.hash = '#hassei'; }"); up.wait_for_timeout(600)
        check("アプリ：指定して いない 練習（声を出そう）は 開かない", up.locator("#shell").is_hidden() if up.locator("#shell").count() else True, up.inner_text("body")[:120])
        cards.first.click(); up.wait_for_timeout(1500)
        fx = up.frames[1].evaluate("() => window.GG_FIX && { pick: window.GG_FIX.pick || null, times: window.GG_FIX.times || null }")
        check("アプリ：いつもの 練習では 宿題の えらんだ 問題を 使わない", fx is not None and not fx["pick"] and not fx["times"], fx)
        up.click("#backBtn"); up.wait_for_timeout(300)
        if up.locator("#leaveScrim").is_visible(): up.click("#leaveBtn")
        up.wait_for_timeout(500)
        # ---------- セラピストの 評価（録音の 〇△×）が 成績の グラフに 出る ----------
        G = sp.evaluate("""() => {
          const d = (h, m) => new Date(2026, 11, 2, h, m), R = (at, app, score, max, sec) => ({ recv: at, at, user: 'S1', app, type: '', level: '普通', score, max, marks: '', items: '', sec, uid: 'u' + at.getTime(), appId: '' });
          rows = [R(d(10, 10), '名詞の練習（録音）', 8, 10, 300), R(d(11, 10), '名詞の練習（録音）', 9, 10, 300), R(d(10, 30), '文をつくろう', 0, 0, 200), R(d(11, 30), '文をつくろう', 0, 0, 200)];
          const A = (at, app, mark) => ({ at, user: 'S1', app, label: 'x', dur: 3, name: 'a.webm', id: 'f' + at.getTime(), text: '', mark, comment: '', fat: mark ? at : null });
          audios = [A(d(10, 8), '名詞の練習（録音）', '〇'), A(d(10, 9), '名詞の練習（録音）', '×'), A(d(11, 8), '名詞の練習（録音）', '〇'), A(d(11, 9), '名詞の練習（録音）', ''),
                    A(d(10, 29), '文をつくろう', '△'), A(d(11, 29), '文をつくろう', '〇'), A(d(9, 0), '名詞の練習（録音）', '×')];
          document.getElementById('range').value = '0'; selected = 'S1'; document.getElementById('t-data').click(); renderDetail();
          const pr = [...document.querySelectorAll('.prac')].map(p => ({ h: p.querySelector('h3').textContent, st: p.querySelectorAll('.chart .ln.st').length, dia: [...p.querySelectorAll('.chart title')].filter(t => t.textContent.includes('ST評価')).map(t => t.textContent), sub: p.querySelector('.sub').textContent }));
          return { pr, s1: stOf(rows[0]), s2: stOf(rows[1]) };
        }""")
        meishi = next((x for x in G["pr"] if x["h"] == "名詞の練習（録音）"), {}); bun = next((x for x in G["pr"] if x["h"] == "文をつくろう"), {})
        check("ST評価：その回の 録音の 評価の 平均（〇×→50%・〇と未評価→100%）", G["s1"] and round(G["s1"]["pct"]) == 50 and G["s1"]["n"] == 2 and G["s2"]["pct"] == 100 and G["s2"]["all"] == 2, [G["s1"], G["s2"]])
        check("ST評価：点数の ある 練習の グラフに 紫の 線と ◆", meishi.get("st") == 1 and len(meishi.get("dia", [])) == 2 and "ST評価" in meishi.get("sub", ""), meishi)
        check("ST評価：点数の ない 録音の 練習にも グラフが 出る", bun.get("st") == 1 and len(bun.get("dia", [])) == 2 and "平均 75%" in bun.get("sub", ""), bun)
        sp.locator(".prac", has_text="文をつくろう").first.screenshot(path=f"{SHOTS}/st_graph.png")
        check("ページの エラーなし", not errs, errs[:5])
        b.close()
finally:
    srv.terminate()
print("BAD", BAD)
