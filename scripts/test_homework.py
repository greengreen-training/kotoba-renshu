import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
"""宿題（お題・問題数・選択肢・回数・期限）を、職員ページ → 受け取りスクリプト（本物の .gs をにせものの上で動かす）→ 利用者のアプリ まで通して確かめる"""
import json, subprocess, time, urllib.request, urllib.parse, re
from playwright.sync_api import sync_playwright

DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
GAS = "http://localhost:8799/"
srv = subprocess.Popen(["node", f"{ROOT}/scripts/gas_server.js", f"{ROOT}/work/deliver/成績受け取りスクリプト.gs", "8799", "testpass"], stdout=subprocess.PIPE)
srv.stdout.readline()
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, info if not ok or info else "")
    if not ok: BAD.append(name)

def gas(route):
    req = route.request
    q = urllib.parse.urlparse(req.url).query
    if req.method == "POST":
        r = urllib.request.urlopen(urllib.request.Request(GAS, data=(req.post_data or "").encode(), method="POST"))
    else:
        r = urllib.request.urlopen(GAS + "?" + q)
    route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}, body=r.read())

def get(q): return json.loads(urllib.request.urlopen(GAS + "?" + q).read())

try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        errs = []
        st = b.new_context(viewport={"width": 1200, "height": 1000})
        st.route("https://script.google.com/**", gas)
        sp = st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:" + str(e)))
        sp.goto(BASE + "seiseki.html")
        sp.click("#t-setup") if sp.locator("#t-setup").count() else None
        sp.fill("#cfgUrl", f"https://script.google.com/macros/s/{DEP}/exec"); sp.fill("#cfgKey", "testpass"); sp.fill("#cfgApp", BASE)
        sp.click("#saveCfg"); sp.wait_for_timeout(800)
        sp.click("#t-menu"); sp.fill("#mNew", "3"); sp.click("#mPick"); sp.wait_for_timeout(300)
        row = lambda name: sp.locator(".m-row", has=sp.locator(".m-on span", has_text=name)).first
        for name in ["ことば並べ替え（初級）", "仲間えらび", "語想起タイムアタック"]:
            row(name).locator("input[data-f=on]").check(); sp.wait_for_timeout(100)
        # まとめて：難しさを「難しい」
        sp.click("[data-blv=hard]"); sp.wait_for_timeout(150)
        lvs = [row(n).locator("select[data-f=lv]").input_value() for n in ["ことば並べ替え（初級）", "仲間えらび", "語想起タイムアタック"]]
        check("まとめて 難しさ", lvs == ["hard"] * 3, lvs)
        # ［詳細設定］：押すまでは 問題数などの 欄は 出ない → 押すと 出る（言語課題には 答えられる回数・制限時間・文字の大きさ）
        check("詳細設定：押すまでは 出ない", row("ことば並べ替え（初級）").locator("select[data-f=times]").count() == 0 and row("ことば並べ替え（初級）").locator("[data-detopen]").count() == 1)
        for nm in ["ことば並べ替え（初級）", "仲間えらび", "語想起タイムアタック"]:
            row(nm).locator("[data-detopen]").click(); sp.wait_for_timeout(120)
        nr = row("ことば並べ替え（初級）")
        check("詳細設定：言語課題の項目", nr.locator("select[data-f=tries]").count() == 1 and nr.locator("select[data-f=limit]").count() == 1 and nr.locator("select[data-f=big]").count() == 1
              and nr.locator("select[data-f=hint]").count() == 0 and row("語想起タイムアタック").locator("select[data-f=tries]").count() == 0)
        sp.select_option("#mBulkTimes", "2"); sp.wait_for_timeout(150)
        check("まとめて 回数", [row(n).locator("select[data-f=times]").input_value() for n in ["ことば並べ替え（初級）", "仲間えらび"]] == ["2", "2"])
        # 語想起：簡単・カテゴリ・お題（魚・野菜）・お題の数2・3回
        g = row("語想起タイムアタック")
        g.locator("select[data-f=lv]").select_option("easy"); sp.wait_for_timeout(100)
        g.locator("select[data-f=type]").select_option("cat"); sp.wait_for_timeout(100)
        g = row("語想起タイムアタック"); g.locator("[data-topen]").first.click(); sp.wait_for_timeout(150)
        g = row("語想起タイムアタック")
        groups = g.locator(".m-tg legend").all_inner_texts()
        check("語想起 カテゴリだけ出る", all(x.startswith("カテゴリ") for x in groups) and len(groups) == 3, groups)
        for t in ["魚", "野菜"]: g.locator(".m-tp", has_text=re.compile("^" + t + "$")).locator("input").check(); sp.wait_for_timeout(80)
        row("語想起タイムアタック").locator("select[data-f=n]").select_option("2"); sp.wait_for_timeout(100)
        row("語想起タイムアタック").locator("select[data-f=times]").select_option("3"); sp.wait_for_timeout(100)
        # 並べ替え：まぜる字 0、回数 1
        row("ことば並べ替え（初級）").locator("select[data-f=opts]").select_option("0"); sp.wait_for_timeout(100)
        row("ことば並べ替え（初級）").locator("select[data-f=times]").select_option("1"); sp.wait_for_timeout(100)
        row("ことば並べ替え（初級）").locator("select[data-f=tries]").select_option("1"); sp.wait_for_timeout(80)
        row("ことば並べ替え（初級）").locator("select[data-f=limit]").select_option("30"); sp.wait_for_timeout(80)
        row("ことば並べ替え（初級）").locator("select[data-f=big]").select_option("1"); sp.wait_for_timeout(80)
        row("ことば並べ替え（初級）").locator("[data-detopen]").click(); sp.wait_for_timeout(100)
        check("詳細設定：とじると まとめが出る", "1回で こたえる" in row("ことば並べ替え（初級）").inner_text() and "30秒まで" in row("ことば並べ替え（初級）").inner_text() and row("ことば並べ替え（初級）").locator("select[data-f=times]").count() == 0, row("ことば並べ替え（初級）").inner_text()[:200])
        # 仲間えらび：カード5枚、お題は「全部」→ 回数なし
        n = row("仲間えらび"); n.locator("select[data-f=opts]").select_option("5"); sp.wait_for_timeout(100)
        row("仲間えらび").locator("[data-topen]").first.click(); sp.wait_for_timeout(100)
        row("仲間えらび").locator("[data-tg$=':all']").first.click(); sp.wait_for_timeout(100)
        row("仲間えらび").locator("select[data-f=times]").select_option("0"); sp.wait_for_timeout(100)
        sp.fill("#mDue", "2026-12-01"); sp.dispatch_event("#mDue", "change")
        sp.click("#mSave"); sp.wait_for_timeout(900)
        msg = sp.inner_text("#mSaveMsg")
        check("保存", "宿題が出ます" in msg, msg)
        m = get("menu=3")
        items = {x["app"]: x for x in m["items"]}
        check("受け取り：並び", [x["app"] for x in m["items"]] == ["narabe", "nakama", "goso"], [x["app"] for x in m["items"]])
        check("受け取り：語想起", items["goso"] == {"app": "goso", "lv": "easy", "type": "cat", "topics": ["cat:魚", "cat:野菜"], "times": 3, "n": 2}, items["goso"])
        check("受け取り：並べ替え", items["narabe"].get("opts") == 0 and items["narabe"].get("times") == 1 and items["narabe"]["lv"] == "hard", items["narabe"])
        check("受け取り：くわしい設定（貼り直しなしで 残る）", items["narabe"].get("tries") == 1 and items["narabe"].get("limit") == 30 and items["narabe"].get("big") is True and "hint" not in items["narabe"], items["narabe"])
        check("受け取り：仲間", items["nakama"].get("opts") == 5 and len(items["nakama"].get("topics", [])) == 21 and "times" not in items["nakama"], items["nakama"])
        check("受け取り：期限", m["due"] == "2026-12-01" and m["done"] == [0, 0, 0], (m["due"], m["done"]))
        check("職員：いまの宿題", "宿題" in sp.inner_text("#mNow") and "0 / 3回" in sp.inner_text("#mNow"), sp.inner_text("#mNow")[:300])

        # ---------- 利用者のアプリ ----------
        uc = b.new_context(viewport={"width": 420, "height": 900})
        uc.route("https://script.google.com/**", gas)
        up = uc.new_page(); up.on("pageerror", lambda e: errs.append("app:" + str(e)))
        up.goto(BASE + f"?u=3&s={DEP}"); up.wait_for_timeout(1500)
        # はじめの 画面は 入り口だけ（宿題／いつもの 練習）
        st = up.inner_text("#doorHwSt")
        check("アプリ：入り口だけ（宿題・いつもの 練習）・宿題の 入り口に のこり回数と 期限", up.locator("#doorBox").is_visible() and up.locator("#planBox").is_hidden() and up.locator("#menu .stage:visible").count() == 0
              and "のこり" in st and "4" in st and "12月1日（火）" in st, st)
        up.screenshot(path=f"{SHOTS}/hw_doors.png", full_page=True)
        up.click("#doorHw"); up.wait_for_timeout(300)
        check("アプリ：宿題の 画面（黄色い わく・宿題だけ 2つ・入り口は かくれる）", "is-hw" in up.get_attribute("#planBox", "class") and up.locator("#planBox .app").count() == 2 and up.locator("#doorBox").is_hidden() and up.locator("#viewBar").is_visible(), up.inner_text("#planBox")[:300])
        up.screenshot(path=f"{SHOTS}/hw_top.png", full_page=True)
        check("アプリ：いま出ている宿題の まとめ（回数の ある 2つ）", up.locator("#planBox .plan-sum li").count() == 2 and "あと" in up.inner_text("#planBox .plan-sum"), up.inner_text("#planBox .plan-sum") if up.locator("#planBox .plan-sum").count() else "なし")
        check("アプリ：見出し", up.inner_text("#planTitle").replace("しゅくだい","").replace("\n","") == "あなたの 宿題", up.inner_text("#planTitle"))
        check("アプリ：期限", "12月1日（火）" in up.inner_text(".hw-due"), up.inner_text("#planBox")[:200])
        cards = up.locator("#planBox .app")
        chips = [c.inner_text() for c in up.locator("#planBox .app .chip").all()]
        for want in ["お題：魚・野菜", "2つの お題", "まぜる字 0", "カテゴリ", "簡単", "難しい"]:
            check("アプリ：チップ " + want, want in chips, chips)
        up.click("#viewBack"); up.wait_for_timeout(200); up.click("#doorUsual"); up.wait_for_timeout(300)
        chips2 = [c.inner_text() for c in up.locator("#planBox .app .chip").all()]
        check("アプリ：いつもの 練習（宿題でない 仲間えらび だけ・黄色でない）", up.locator("#planBox .app").count() == 1 and "is-hw" not in up.get_attribute("#planBox", "class") and "カード 5枚" in chips2 and "お題 21こ" in chips2, chips2)
        up.screenshot(path=f"{SHOTS}/hw_usual.png", full_page=True)
        up.click("#viewBack"); up.wait_for_timeout(200); up.click("#doorHw"); up.wait_for_timeout(300)
        check("アプリ：回数の点", up.locator("#planBox .hw").count() == 2 and up.locator(".hw-dots i").count() == 4, up.locator(".hw-dots i").count())

        def view(pg):
            if pg.locator("#doorBox").is_visible(): return "top"
            return "hw" if "宿題" in pg.inner_text("#viewTitle").replace("しゅくだい", "") else "usual"
        def run(app_glyph_text, result, close=True):
            want = "usual" if app_glyph_text == "nakama" else "hw"
            if view(up) != want:
                if up.locator("#viewBack").is_visible(): up.click("#viewBack"); up.wait_for_timeout(200)
                up.click("#doorUsual" if want == "usual" else "#doorHw"); up.wait_for_timeout(300)
            up.locator(f"#planBox .app[data-plan-app={app_glyph_text}]").first.click(); up.wait_for_timeout(1200)
            fr = up.frame_locator("iframe")
            frame = up.frames[1]
            fx = frame.evaluate("window.GG_FIX")
            frame.evaluate("r => parent.postMessage(Object.assign({ gg: 'result' }, r), '*')", result)
            up.wait_for_timeout(300)
            if close:
                up.click("#backBtn"); up.wait_for_timeout(300)
                if up.locator("#leaveScrim").is_visible(): up.click("#leaveBtn")
                up.wait_for_timeout(500)
            return fx, frame
        fx, frame = run("goso", {"typeName": "カテゴリ", "levelName": "簡単", "score": 2, "max": 0, "items": ["魚", "野菜"]})
        check("アプリ：語想起に渡す設定", fx == {"lv": "easy", "type": "cat", "topics": ["cat:魚", "cat:野菜"], "n": 2, "opts": None, "tries": 0, "hint": False, "limit": 0, "big": False, "pick": [], "pickx": [], "ord": False}, fx)
        check("アプリ：1回目を数える", "1 / 3回" in up.inner_text("#planBox"), up.inner_text("#planBox")[:400])
        fx, frame = run("narabe", {"typeName": "", "levelName": "難しい", "score": 1.5, "max": 2, "marks": "〇×", "items": ["ねこ〇（2.1秒）", "うさぎ×（5.3秒・えらんだ：さ、う）"]}, close=False)
        q0 = frame.evaluate("S && S.qs ? S.qs.every(q => q.tiles.length === q.word.length) : null")
        check("アプリ：並べ替え まぜる字0", q0 is True, q0)
        up.click("#backBtn"); up.wait_for_timeout(300)
        if up.locator("#leaveScrim").is_visible(): up.click("#leaveBtn")
        up.wait_for_timeout(500)
        check("アプリ：できた", up.locator("#planBox .app.hw-done").count() == 1 and "✓ できた" in up.inner_text("#planBox"))
        fx, frame = run("nakama", {"typeName": "", "levelName": "難しい", "score": 7, "max": 10, "marks": "〇〇×", "items": ["くだもの〇（3秒）", "野菜×（9秒・えらんだ：りんご）"]}, close=False)
        nk = frame.evaluate("[S.qs.length, [...new Set(S.qs.map(q => q.cards.length))]]")
        check("アプリ：仲間 カード5枚", nk == [10, [5]], nk)
        up.click("#backBtn"); up.wait_for_timeout(300)
        if up.locator("#leaveScrim").is_visible(): up.click("#leaveBtn")
        up.wait_for_timeout(400)
        check("アプリ：まだ ぜんぶ ではない", up.locator(".hw-all").count() == 0)
        for k in range(2):
            run("goso", {"typeName": "カテゴリ", "levelName": "簡単", "score": 2, "max": 0, "items": ["魚", "野菜"]})
        if view(up) != "hw": up.click("#viewBack"); up.wait_for_timeout(200); up.click("#doorHw"); up.wait_for_timeout(300)
        check("アプリ：ぜんぶ できた", up.locator(".hw-all").count() == 1 and "3 / 3回" in up.inner_text("#planBox"), up.inner_text("#planBox")[:300])
        up.wait_for_timeout(2500)
        m = get("menu=3")
        check("受け取り：やった回数", m["done"] == [1, 1, 3], m["done"])
        # 別の端末（記録はこの端末にない）でも、受け取り先の数で ✓ が出る
        u2 = b.new_context(viewport={"width": 420, "height": 900}); u2.route("https://script.google.com/**", gas)
        p2 = u2.new_page(); p2.goto(BASE + f"?u=3&s={DEP}"); p2.wait_for_timeout(1500)
        check("別の端末：入り口に ぜんぶ できました", "ぜんぶ できました" in p2.inner_text("#doorHwSt"), p2.inner_text("#doorHwSt"))
        p2.click("#doorHw"); p2.wait_for_timeout(300)
        check("別の端末：ぜんぶ できた", p2.locator(".hw-all").count() == 1, p2.inner_text("#planBox")[:300])

        # ---------- 職員：進み具合・回数ごと・問題ごと ----------
        sp.click("#t-data") if sp.locator("#t-data").count() else None
        sp.click("#reload"); sp.wait_for_timeout(1000)
        users = sp.inner_text("#users")
        check("職員：一覧の宿題", "宿題 2/2 ✓" in users, users[:300])
        check("職員：一覧に いま出ている課題", sp.locator('.user[data-u="3"] .tasks .tk').count() == 3 and "課題" in sp.inner_text('.user[data-u="3"] .tasks'), sp.inner_text('.user[data-u="3"]')[-200:])
        sp.click(".user[data-u='3']"); sp.wait_for_timeout(600)
        det = sp.inner_text("#detail")
        check("職員：詳しい画面の宿題", "1 / 1回" in det and "3 / 3回" in det, det[:500])
        check("職員：課題ごとだけ（回数ごとは ない）", sp.locator(".seq-chart").count() == 0 and sp.locator(".prac").count() >= 1 and sp.locator(".prac .prac-recs").count() == sp.locator(".prac").count(), [sp.locator(".prac").count(), sp.locator(".prac .prac-recs").count()])
        # 音の分析：答えの わかっている 記録を 足して、数字を 確かめる
        sp.evaluate("""() => { const at = new Date();
          rows.push({ at, user:'Z9', app:'ことば並べ替え（初級）', appId:'narabe', type:'', level:'普通', score:1.5, max:3, marks:'×〇△', sec:10, uid:'t1',
            items:'ばす×（5秒・えらんだ：ぱ（1文字目は ば）、ま（1文字目は ば））／ねこ〇（2秒）／かさ△（3秒・えらんだ：た（1文字目は か））' });
          rows.push({ at, user:'Z9', app:'音を選ぶ練習', appId:'onin', type:'一文字を 埋める', level:'普通', score:1, max:1, marks:'〇', sec:3, uid:'t2', items:'さかな〇（2秒・ねらい：2）' });
          rows.push({ at, user:'Z9', app:'動詞の練習', appId:'doushi', type:'', level:'普通', score:1, max:1, marks:'〇', sec:3, uid:'t3', items:'ごはんを［食べる］〇（2秒）' });
          rows.push({ at, user:'Z9', app:'名詞の練習', appId:'meishi', type:'', level:'普通', score:0, max:1, marks:'×', sec:3, uid:'t4', items:'［水］を飲む×（4秒・えらんだ：本、服）' });
          selected = 'Z9'; renderDetail(); }""")
        if sp.locator("#phSel").count(): sp.select_option("#phSel", ""); sp.wait_for_timeout(300)   # はじめは 1つの 練習に しぼるので、混ぜて 見る
        ph = sp.inner_text("#phBox") if sp.locator("#phBox").count() else ""
        row = lambda g, k: sp.locator("#phBox .ph-g", has=sp.locator("h4", has_text=g)).locator("tr", has=sp.locator("th", has_text=k)).first.inner_text().replace("\t", " ")
        check("音の分析：出る", "音の 分析" in ph, ph[:200])
        check("音の分析：字単位 破裂音（ば×・こ〇・か×・さかなの か〇）", sp.locator("#phSel").count() == 1 and "50%" in row("構音法", "破裂音") and " 4" in row("構音法", "破裂音") and "0%" in row("構音点", "両唇"), row("構音法", "破裂音") if ph else "")
        check("音の分析：位置（語中＝さかなの か）", "100%" in row("位置", "語中") and " 1" in row("位置", "語中"), row("位置", "語中") if ph else "")
        check("音の分析：誤りの種類", "清音・濁音・半濁音の 取りちがえ" in ph and "子音の 構音法が ちがう" in ph and "子音の 構音点だけ ちがう" in ph and "ば → ぱ" in ph, ph[-600:])
        sp.select_option("#phSel", label="動詞の練習"); sp.wait_for_timeout(300)
        check("音の分析：動詞のモーラ数（食べる＝3モーラ）", "100%" in row("モーラ数", "3モーラ") and sp.locator("#phBox .ph-g", has=sp.locator("h4", has_text="構音法")).count() == 0, row("モーラ数", "3モーラ"))
        sp.select_option("#phSel", label="名詞の練習"); sp.wait_for_timeout(300)
        check("音の分析：名詞のモーラ数（水＝2モーラ）", "0%" in row("モーラ数", "2モーラ") and " 1" in row("モーラ数", "2モーラ"), row("モーラ数", "2モーラ"))
        sp.select_option("#phSel", label="ことば並べ替え（初級）"); sp.wait_for_timeout(300)
        check("音の分析：練習で しぼる", "2モーラ" in sp.inner_text("#phBox") and sp.input_value("#phSel") == "ことば並べ替え（初級）")
        sp.locator("#phBox").screenshot(path=f"{SHOTS}/phon.png")
        sp.evaluate("() => { rows = rows.filter(r => r.user !== 'Z9'); phApp = ''; selected = '3'; renderDetail(); }")
        check("職員：問題別の正誤の推移（見出し）", "問題別の 正誤の 推移" in sp.inner_text("#qaBox") if sp.locator("#qaBox").count() else False)
        check("職員：問題ごと", sp.locator("#qaBox .qa-t tbody tr").count() >= 2, sp.locator("#qaBox").inner_text()[:300] if sp.locator("#qaBox").count() else "なし")
        sp.select_option("#qaSel", label="ことば並べ替え（初級）") if sp.locator("#qaSel option", has_text="並べ替え").count() else None
        sp.wait_for_timeout(300)
        qa = sp.inner_text("#qaBox")
        check("職員：問題ごとの中身", "うさぎ" in qa and "ねこ" in qa, qa[:300])
        sp.check("#qaMiss"); sp.wait_for_timeout(300)
        qa = sp.inner_text("#qaBox")
        check("職員：まちがえた問題だけ", "うさぎ" in qa and "ねこ" not in qa, qa[:300])
        sp.screenshot(path=f"{SHOTS}/staff_detail.png", full_page=True)
        # ---------- ふりかえり ----------
        sp.click("#t-fb"); sp.wait_for_timeout(300)
        sp.select_option("#fbUser", "3"); sp.wait_for_timeout(300)
        sh = sp.inner_text("#fbSheet")
        check("ふりかえり：週", "ご自宅での 課題　ふりかえり" in sh.replace("じたく","").replace("かだい","").replace("\n","") and "〜" in sp.inner_text(".fb-top .fb-when") and "3 様" not in sh and "〜" in sh and "（今週）" not in sh and sp.locator(".fb-who.blank").count() == 1, sh[:400])
        check("ふりかえり：名前がない注意", sp.locator("#fbNameBox").is_visible() and "名前が まだ" in sp.inner_text("#fbNameBox"))
        sp.fill("#fbName", "山田 花子"); sp.click("#fbNameRow [data-savename]"); sp.wait_for_timeout(300)
        sh = sp.inner_text("#fbSheet")
        check("ふりかえり：名前が出る", "山田 花子 様" in sh and "さん" not in sp.inner_text(".fb-who") and sp.locator(".fb-who.blank").count() == 0 and "名前が まだ" not in sp.inner_text("#fbNameBox"), sh[:200])
        check("名前：一覧にも出る", "山田 花子" in sp.inner_text("#users"))
        check("ふりかえり：項目ごとの成績の見出し", "項目" in sh and "ようす" not in sh)
        check("ふりかえり：練習ごと", sp.locator(".fb-tbl tbody tr").count() == 3 and "70%" in sh, sp.locator(".fb-tbl tbody tr").count())
        check("ふりかえり：ふりがな", sp.locator(".fb-sheet ruby").count() > 10)
        check("ふりかえり：宿題", sp.locator(".fb-hw .fb-ok").count() >= 1 and "達成" in sh and "うち" in sp.inner_text(".fb-hw-sum"), sh[-300:])
        sp.evaluate("""() => { const it = menus['3'].items.find(x => x.times); it._t = it.times; it.times = it.times + 4; renderFb(); }""")
        ng = sp.inner_text(".fb-hw li.ng") if sp.locator(".fb-hw li.ng").count() else ""
        check("ふりかえり：未達成", "未達成" in ng and "あと 4回" in ng.replace("みたっせい",""), ng)
        sp.locator(".fb-hw").screenshot(path=f"{SHOTS}/fb_hw_ng.png")
        sp.evaluate("""() => { const it = menus['3'].items.find(x => x._t); it.times = it._t; delete it._t; renderFb(); }""")
        check("ふりかえり：1週目はグラフなし", sp.locator(".fb-trend").count() == 0)
        # 2週前の記録を1つ足すと、グラフ（3週ぶん・いまの週が濃い色）が出る
        sp.evaluate("""() => { const r = rows.find(x => x.user === '3'); const o = Object.assign({}, r); o.at = new Date(r.at.getTime() - 14 * 864e5); o.uid = r.uid + 'w2'; rows.push(o); renderFb(); }""")
        check("ふりかえり：2週目からグラフ", sp.locator(".fb-trend .fb-tc").count() == 3 and sp.locator(".fb-trend .fb-tc").first.locator(".bar").count() == 3 and sp.locator(".fb-trend .bar.now").count() == 3, sp.locator(".fb-trend .bar").count())
        sp.locator(".fb-sheet").screenshot(path=f"{SHOTS}/fb_week_graph.png")
        # 復習の記録（「〇〇（復習）」・ID に fk）は、項目ごとの成績に 読みがな付きで出て、宿題の回数には 数えない
        hw0 = sp.evaluate("JSON.stringify(hwCounts('3'))")
        sp.evaluate("""() => { const r = rows.find(x => x.user === '3' && x.appId); const o = Object.assign({}, r); o.app = r.app + '（復習）'; o.appId = r.appId + 'fk'; o.uid = r.uid + 'fk'; o.level = '復習'; rows.push(o); renderFb(); }""")
        fkrow = [t for t in sp.locator(".fb-tbl tbody tr td:first-child").all_inner_texts() if "復習" in t]
        check("ふりかえり：復習の記録", len(fkrow) == 1 and sp.locator(".fb-tbl tbody tr td:first-child ruby", has_text="復習").count() == 1 and sp.evaluate("JSON.stringify(hwCounts('3'))") == hw0, [fkrow, hw0])
        sp.uncheck("#fbGraph"); sp.wait_for_timeout(200)
        check("ふりかえり：グラフを外せる", sp.locator(".fb-trend").count() == 0)
        sp.check("#fbGraph"); sp.wait_for_timeout(200)
        sp.click("#fbAuto"); sp.wait_for_timeout(200)
        note = sp.input_value("#fbNote")
        check("ふりかえり：ひとことの例", "練習できました" in note and note in sp.inner_text("#fbNoteOut"), note)
        sp.check("input[name=fbKind][value=month]"); sp.wait_for_timeout(300)
        check("ふりかえり：月", "月" in sp.inner_text(".fb-top .fb-when") and sp.locator(".fb-month .fb-day").count() >= 28, sp.inner_text(".fb-who"))
        sp.check("input[name=fbKind][value=week]"); sp.wait_for_timeout(300)
        sp.locator(".fb-sheet").screenshot(path=f"{SHOTS}/fb_week.png")
        sp.emulate_media(media="print"); sp.evaluate("document.body.classList.add('print-fb')")
        check("ふりかえり：印刷では資料だけ", sp.locator("#fbSheet").is_visible() and not sp.locator(".tabs").is_visible() and not sp.locator("#fbUser").is_visible())
        sp.emulate_media(media="screen"); sp.evaluate("document.body.classList.remove('print-fb')")
        # ---------- 毎週くり返す 宿題（くり返し：毎週）----------
        import datetime as _dt
        dow = (_dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9))).weekday() + 1) % 7   # 0＝日曜
        sp.click("#t-menu"); sp.wait_for_timeout(300); sp.select_option("#mUser", "3"); sp.wait_for_timeout(400)
        sp.select_option("#mRepeat", f"w{dow}"); sp.wait_for_timeout(200)
        check("くり返し：毎週に すると 期限の欄は 使えない", sp.locator("#mDue").is_disabled())
        sp.click("#mSave"); sp.wait_for_timeout(1200)
        mm = get("menu=3")
        check("受け取り：くり返しを保存・版5・今週のはじまり", mm.get("extra", {}).get("repeat") == f"w{dow}" and mm.get("v", 0) >= 5 and mm.get("from", "").endswith("15:00:00.000Z") and mm.get("due") == "", {k: mm.get(k) for k in ("extra", "v", "from", "due")})
        check("くり返し：保存の知らせ（版5なら 注意は 出ない）", "前のまま" not in sp.inner_text("#mSaveMsg"), sp.inner_text("#mSaveMsg"))
        up.reload(); up.wait_for_timeout(1500)
        up.click("#doorHw"); up.wait_for_timeout(300)
        ttl = up.inner_text("#planTitle").replace("こんしゅう", "").replace("しゅくだい", "").replace("\n", "")
        check("アプリ：今週の宿題・期限は今週の最後の日", "今週の 宿題" in ttl and "までに" in up.inner_text("#planBox"), [ttl, up.inner_text("#planBox")[:120]])
        # 成績一覧：先週の 結果（3週間前に 決めた 人・先週 2回・今週 1回）
        W = sp.evaluate(f"""() => {{ const now = new Date(), d = n => new Date(now.getTime() - n * 864e5);
          const pf = periodFrom({{ extra: {{ repeat: 'w{dow}' }} }});
          menus.Z8 = {{ items: [{{ app: 'narabe', lv: '', type: '', times: 2 }}], at: d(21).toISOString(), voice: false, due: '', extra: {{ repeat: 'w{dow}' }} }};
          const add = t => rows.push({{ at: t, user: 'Z8', app: 'ことば並べ替え（初級）', appId: 'narabe', type: '', level: '普通', score: 1, max: 1, marks: '〇', sec: 1, uid: 'w' + t.getTime(), items: '' }});
          add(new Date(pf.getTime() - 2 * 864e5)); add(new Date(pf.getTime() - 3 * 864e5)); add(new Date(pf.getTime() + 60e3));
          const r = {{ now: hwCounts('Z8'), html: hwHTML('Z8') }}; delete menus.Z8; rows = rows.filter(x => x.user !== 'Z8'); return r; }}""")
        check("成績一覧：今週の回数と 先週の結果", W["now"] == [1] and "毎週" in W["html"] and "先週" in W["html"] and "1つの うち <b>1つ 達成</b>" in W["html"], W)
        # もとに もどす（あとの テストの ため）
        sp.select_option("#mRepeat", ""); sp.wait_for_timeout(150); sp.fill("#mDue", "2026-12-01"); sp.dispatch_event("#mDue", "change"); sp.click("#mSave"); sp.wait_for_timeout(1000)
        sp.click("#t-data"); sp.wait_for_timeout(300)
        # ---------- 受け取りスクリプト：録音の文字起こしを「録音」シートに保存（settext）----------
        def post(o): return json.loads(urllib.request.urlopen(urllib.request.Request(GAS, data=json.dumps(o).encode(), method="POST")).read())
        post({"action": "setvoice", "key": "testpass", "user": "T9", "voice": True})
        ra = post({"action": "audio", "user": "T9", "uid": "tx-test-1", "ts": "2026-11-30T01:00:00Z", "appName": "セリフをいいましょう", "label": "テスト", "mime": "audio/wav", "dur": 1, "data": "UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA="})
        fid = [r for r in get("key=testpass")["audio"] if r[8] == "tx-test-1"]
        fid = fid[0][7] if fid else ""
        r1 = post({"action": "settext", "key": "wrong", "id": fid, "text": "x"})
        r2 = post({"action": "settext", "key": "testpass", "id": fid, "text": "こんにちは、きょうは =いい てんき"})
        r3 = post({"action": "settext", "key": "testpass", "id": "nai", "text": "x"})
        row = [r for r in get("key=testpass")["audio"] if r[8] == "tx-test-1"]
        check("受け取り：文字起こしを保存", ra.get("ok") and r1.get("error") == "password" and r2.get("ok") and r2.get("text") is True and r3.get("error") == "notfound"
              and row and len(row[0]) >= 10 and row[0][9] == "こんにちは、きょうは =いい てんき", [ra, r1, r2, r3, row[:1]])
        check("受け取り：版が6より 新しい", get("menu=T9").get("v") >= 6)
        # ---------- 録音の 評価（〇△× と ひとこと）→ 利用者の アプリの「職員からの ひとこと」----------
        NT = lambda: json.loads(urllib.request.urlopen(GAS + "__notify").read())
        post({"action": "setvoice", "key": "testpass", "user": "3", "voice": True})
        post({"action": "audio", "user": "3", "uid": "fb-test-1", "ts": "2026-12-02T01:00:00Z", "appName": "セリフをいいましょう", "label": "駅で（1問目）", "mime": "audio/wav", "dur": 2, "data": "UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA="})
        afid = [r for r in get("key=testpass")["audio"] if r[8] == "fb-test-1"][0][7]
        check("評価：パスワードがないと 保存できない", post({"action": "setfb", "key": "x", "id": afid, "mark": "〇", "comment": "a"}).get("error") == "password")
        sp.click("#t-data"); sp.click("#reload"); sp.wait_for_timeout(900)
        check("職員：一覧に 未評価の録音", "未評価の 録音" in sp.inner_text('.user[data-u="3"]'), sp.inner_text('.user[data-u="3"]')[-120:])
        sp.click('.user[data-u="3"]'); sp.wait_for_timeout(500)
        sp.locator(f'[data-fbm="{afid}"][data-k="〇"]').click(); sp.locator(f'[data-fbc="{afid}"]').fill("はっきり 言えました")
        sp.locator(f'[data-fbsave="{afid}"]').click(); sp.wait_for_timeout(800)
        mf = get("menu=3")
        check("評価を 保存（録音シート）→ アプリ用の ひとこと", mf.get("v") >= 6 and mf.get("fb") and mf["fb"][0]["mark"] == "〇" and mf["fb"][0]["comment"] == "はっきり 言えました" and mf["fb"][0]["id"] == afid, mf.get("fb"))
        check("自分の録音は 聞ける・ほかの人のは 聞けない", get(f"menu=3&audio={afid}").get("ok") and get(f"menu=4&audio={afid}").get("error") == "notfound")
        up.reload(); up.wait_for_timeout(1500)
        fbt = up.inner_text("#fbBox") if up.locator("#fbBox").is_visible() else ""
        check("アプリ：職員からの ひとこと（新しい印）", "はっきり 言えました" in fbt and up.locator("#fbBox .fb-item.new").count() == 1 and "あたらしい" in fbt, fbt[:200])
        up.click("#fbSeen"); up.wait_for_timeout(300)
        check("アプリ：見ました で 新しい印が 消える", up.locator("#fbBox .fb-item.new").count() == 0 and up.locator("#fbBox .fb-item").count() == 1)
        # ---------- LINE WORKS への 知らせ ----------
        check("知らせ：まちがった アドレスは はじく", post({"action": "setnotify", "key": "testpass", "url": "https://example.com/x", "mode": "d30", "items": ["audio"]}).get("error") == "url")
        sp.click("#t-setup"); sp.wait_for_timeout(300)
        sp.fill("#ntUrl", "https://webhook.worksmobile.com/message/test-id")
        for k, on in (("audio", True), ("rec", False), ("hw", True)):
            (sp.check if on else sp.uncheck)(f'[data-nt="{k}"]')
        sp.select_option("#ntMode", "d30"); sp.click("#ntTest"); sp.wait_for_timeout(900)
        nt = NT()
        check("知らせ：保存して ためしに 送る（30分ごとの しかけ）", "送りました" in sp.inner_text("#ntMsg") and nt["sent"] and "ためし" in nt["sent"][-1]["body"]["body"]["text"] and nt["triggers"] == [{"fn": "notifyTick", "every": "30min"}]
              and nt["sent"][-1]["url"].endswith("test-id"), [sp.inner_text("#ntMsg"), nt])
        post({"action": "setnotify", "key": "testpass", "mode": "d30", "items": ["audio", "hw"], "staff": "https://greengreen-training.github.io/kotoba-renshu/seiseki.html", "test": True})
        check("知らせ：成績一覧を 開く ボタン（https の とき）", NT()["sent"][-1]["body"].get("button") == {"label": "成績一覧を開く", "url": "https://greengreen-training.github.io/kotoba-renshu/seiseki.html"}, NT()["sent"][-1]["body"])
        g = get("key=testpass").get("notify", {})
        check("知らせ：設定の 読み出しに アドレスは 出ない", g.get("hasUrl") is True and g.get("mode") == "d30" and "url" not in g and "test-id" not in json.dumps(get("key=testpass")), g)
        n0 = len(NT()["sent"])
        post({"action": "audio", "user": "3", "uid": "fb-test-2", "ts": "2026-12-02T02:00:00Z", "appName": "挨拶語のトレーニング", "label": "朝", "mime": "audio/wav", "dur": 1, "data": "UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA="})
        check("知らせ：まとめて のときは すぐ 送らない", len(NT()["sent"]) == n0)
        urllib.request.urlopen(GAS + "__tick").read(); nt = NT()
        check("知らせ：まとめて 送る（番号だけ・録音）", len(nt["sent"]) == n0 + 1 and "3番：録音 1こ" in nt["sent"][-1]["body"]["body"]["text"] and "山田" not in nt["sent"][-1]["body"]["body"]["text"], nt["sent"][-1]["body"]["body"]["text"])
        urllib.request.urlopen(GAS + "__tick").read()
        check("知らせ：新しく 届いた ものが ないときは 送らない", len(NT()["sent"]) == n0 + 1)
        # すぐ 送る・宿題を ぜんぶ 終えた
        post({"action": "setnotify", "key": "testpass", "mode": "now", "items": ["rec", "hw"]})
        check("知らせ：すぐ に すると しかけは 消える", NT()["triggers"] == [])
        post({"action": "setmenu", "key": "testpass", "user": "H1", "items": [{"app": "joshi", "lv": "easy", "type": "", "times": 1}], "due": ""})
        n1 = len(NT()["sent"])
        post({"records": [{"uid": "hw-done-1", "user": "H1", "ts": _dt.datetime.now(_dt.timezone.utc).isoformat(), "app": "joshi", "appName": "助詞の練習", "typeName": "", "levelName": "簡単", "score": 9, "max": 10, "marks": "〇", "items": "", "sec": 30}]})
        nt = NT(); tx = nt["sent"][-1]["body"]["body"]["text"] if len(nt["sent"]) > n1 else ""
        check("知らせ：すぐ（成績）・宿題を ぜんぶ 終えた", len(nt["sent"]) == n1 + 1 and "H1番：助詞の練習 1回" in tx and "★宿題を ぜんぶ 終えました" in tx, tx)
        post({"records": [{"uid": "hw-done-2", "user": "H1", "ts": _dt.datetime.now(_dt.timezone.utc).isoformat(), "app": "joshi", "appName": "助詞の練習", "typeName": "", "levelName": "簡単", "score": 9, "max": 10, "marks": "〇", "items": "", "sec": 30}]})
        tx2 = NT()["sent"][-1]["body"]["body"]["text"]
        check("知らせ：宿題を 終えた 知らせは 1回だけ", "宿題" not in tx2 and "H1番：助詞の練習 1回" in tx2, tx2)
        post({"action": "setnotify", "key": "testpass", "mode": "off", "items": []})
        sp.click("#t-data"); sp.wait_for_timeout(200)
        # ---------- ST経過記録へ渡すファイル（名前は入らない）→ st_import.py で「おうちの課題」の形に ----------
        sp.click("#t-data"); sp.wait_for_timeout(300)
        with sp.expect_download() as dl:
            sp.click("#stFile")
        stf = f"{SHOTS}/st_file.json"; dl.value.save_as(stf)
        txt = open(stf, encoding="utf-8").read(); stj = json.loads(txt)
        check("ST用ファイル：名前なし・番号と成績", "山田" not in txt and "花子" not in txt and stj["kind"] == "kotoba-renshu-records" and len(stj["records"]) >= 3 and all(x["user"] for x in stj["records"]), len(stj["records"]))
        import subprocess, tempfile, glob as _g
        tmp = tempfile.mkdtemp(); _os.makedirs(f"{tmp}/pat"); _os.makedirs(f"{tmp}/have")
        json.dump({"name": "（テスト）", "ggId": 3}, open(f"{tmp}/pat/p-3.json", "w"))
        json.dump({"name": "（テスト）", "ggId": 4}, open(f"{tmp}/pat/p-4.json", "w"))
        first = stj["records"][0]; json.dump({}, open(f"{tmp}/have/kr-{first['uid']}.json", "w"))
        out = subprocess.run(["python3", "-I", f"{ROOT}/scripts/st_import.py", stf, f"{tmp}/pat", f"{tmp}/out", f"{tmp}/have"], capture_output=True, text=True)
        sm = json.load(open(f"{tmp}/out/summary.json", encoding="utf-8"))
        docs = [json.load(open(f, encoding="utf-8")) for f in _g.glob(f"{tmp}/out/kr-*.json")]
        mine3 = [x for x in stj["records"] if str(x["user"]) == "3"]
        check("ST読みこみ：番号で結ぶ・二重に入れない", sm["skipped_existing"] == 1 and sm["made"] == len(mine3) - 1 and all(d["patientId"] == "p-3" for d in docs), [out.stdout, out.stderr[-300:], sm["made"], len(mine3)])
        d0 = next((d for d in docs if d["max"] and d["items"]), None)
        check("ST読みこみ：録音の練習は点数なし", all(d["score"] is None and d["max"] is None for d in docs if d["appId"].startswith("goso")) and any(d["appId"].startswith("goso") for d in docs))
        check("ST読みこみ：おうちの課題の形", d0 is not None and d0["date"][:4] == "2026" and d0["t"] > 0 and all("q" in i for i in d0["items"]) and any("r" in i for i in d0["items"]) and "山田" not in json.dumps(docs, ensure_ascii=False), d0)
        up.screenshot(path=f"{SHOTS}/app_plan.png", full_page=True)
        check("ページのエラーなし", not errs, errs[:5])
        b.close()
finally:
    srv.terminate()
print("BAD", BAD)
