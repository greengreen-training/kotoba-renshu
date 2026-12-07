"""指定の 宿題の つづき（2026-12-06）のテスト
   1. 中身が 変わる 問題を 細かく 決める（音を選ぶ練習（上級）の 空白・仲間えらびの カード・音ごとの発声の 同じ 文）
   2. 宿題・復習の 記録を、ふだんの 難しさ・種類に 分けて 見る（1問ごとの しるし qk）
   4. 1問ずつ えらべる 練習を ふやす（50音ならべ・風船ことば・説明ことば・文をつくろう・語想起などの「えらんだ 順」）
   5. まちがえた 問題を そのまま 宿題に（問題別の 推移の ＋宿題） """
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json, subprocess, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright
DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
APPS = "http://localhost:8766/"
GAS = "http://localhost:8799/"
srv = subprocess.Popen(["node", f"{ROOT}/scripts/gas_server.js", f"{ROOT}/work/deliver/成績受け取りスクリプト.gs", "8799", "testpass"], stdout=subprocess.PIPE)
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
def h(s):
    x = 0x811c9dc5
    for c in s:
        x ^= ord(c); x = (x * 0x01000193) & 0xffffffff
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; o = ""
    while True:
        o = d[x % 36] + o; x //= 36
        if not x: break
    return o
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        errs = []
        st = b.new_context(viewport={"width": 1200, "height": 1000}); st.route("https://script.google.com/**", gas)
        sp = st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:" + str(e)))
        sp.goto(BASE + "seiseki.html")
        PK = sp.evaluate("PICKDEF")
        check("一覧：文をつくろう・風船ことば・説明ことばが 入る", len(PK.get("bun", [])) > 30 and len(PK.get("fusen", [])) > 100 and len(PK.get("setsumei", [])) > 100, {k: len(v) for k, v in PK.items()})
        drink = [x for x in PK["aos"] if x[1].startswith("水を 飲む")]
        check("音ごとの発声：「水を 飲む」が 2つに 分かれる（ま行・ざ行）", len(drink) == 2 and len({x[0] for x in drink}) == 2 and any("（ざ行）" in x[1] for x in drink), drink)

        def app(name, fix, wait=600):
            pg = st.new_page(); pg.on("pageerror", lambda e: errs.append(name + ":" + str(e)))
            pg.add_init_script("window.GG_FIX = " + json.dumps(fix) + "; window.GG_USER = 'T1';")
            pg.goto(APPS + name + ".html"); pg.wait_for_timeout(wait)
            return pg
        # ---------- 1. 細かく 決める ----------
        o2 = [x for x in PK["oto2"] if x[0].startswith("normal:") and len(x[1]) == 4][:2]
        pg = app("oto2", {"lv": "", "pick": [o2[0][0], o2[1][0]], "pickx": ["b1.3", ""], "n": 2})
        q = pg.evaluate("() => ({ pick: !!S.pick, w: S.qs.map(q => q.word), bl: S.qs.map(q => q.blanks), ok: S.qs[0].opts.includes([...S.qs[0].word][0]) && S.qs[0].opts.includes([...S.qs[0].word][2]), ins: document.getElementById('instr').innerText })")
        check("音（上級）：決めた 空白（1・3文字目）で 出る", q["pick"] and q["w"] == [o2[0][1], o2[1][1]] and q["bl"][0] == [0, 2] and len(q["bl"][1]) == 2 and q["ok"], q)
        # 1問を こたえて、成績の しるしを たしかめる
        pg.evaluate("() => { window.__res = null; const o = window.parent.postMessage.bind(window.parent); window.parent.postMessage = (m, t) => { if (m && m.gg === 'result') window.__res = m; o(m, t); }; }")
        for k in range(2):
            pg.evaluate("() => { const q = S.qs[S.i], m = [...q.word]; q.blanks.forEach(i => { const b = [...document.querySelectorAll('#choices .ch')].find(x => x._v === m[i] && !x.disabled); if (b) b.click(); }); }"); pg.wait_for_timeout(250)
            pg.click("#next"); pg.wait_for_timeout(250)
        res = pg.evaluate("window.__res")
        check("音（上級）：成績に 1問ごとの しるし（qk）", res and res["qk"] == [o2[0][0], o2[1][0]] and res["levelName"] == "宿題（指定 2問）" and "ねらい：1・3" in res["items"][0], res and [res.get("qk"), res.get("items")])
        pg.close()
        pg = app("oto2", {"pick": [o2[0][0]], "pickx": ["b2"], "n": 1})
        q = pg.evaluate("() => ({ bl: S.qs[0].blanks, ins: document.getElementById('instr').innerText, left: document.getElementById('leftNote').innerText })")
        check("音（上級）：空白 1つも できる（1つ えらんで・のこり 1）", q["bl"] == [1] and "1つ" in q["ins"] and "1" in q["left"], q)
        pg.close()
        fruit = next(x for x in PK["nakama"] if x[0].startswith("normal:") and x[1] == "くだもの")
        pg = app("nakama", {"pick": [fruit[0], fruit[0]], "pickx": ["t012-50", ""], "n": 2})
        q = pg.evaluate("() => S.qs.map(q => ({ hit: q.cards.filter(c => c.hit).map(c => P(c.it[1])), miss: q.cards.filter(c => !c.hit).map(c => P(c.it[1])), n: q.cards.length }))")
        check("仲間えらび：決めた カード（りんご・バナナ・ぶどう＋犬）", sorted(q[0]["hit"]) == sorted(["りんご", "バナナ", "ぶどう"]) and "犬" in q[0]["miss"] and q[0]["n"] == 8, q[0])
        check("仲間えらび：決めて いない ほうは おまかせ（4まい・8まい）", len(q[1]["hit"]) == 4 and q[1]["n"] == 8, q[1])
        pg.close()
        pg = app("aos", {"type": "phrase", "pick": [drink[0][0], drink[1][0]], "n": 2})
        q = pg.evaluate("() => S.qs.map(q => [APP.itemLabel(q), q.snd])")
        check("音ごとの発声：2つの「水を 飲む」を 別々に 出せる", len(q) == 2 and {x[1] for x in q} == {"m", "z"} and q[0][0] != q[1][0], q)
        pg.close()
        # ---------- 4. 1問ずつ えらべる 練習を ふやす ----------
        pg = app("gojuon", {"pick": ["normal::" + h("か・さ"), "hard::" + h("あ・い")], "pickx": ["w1-さか", "w0-いあ"], "n": 2})
        q = pg.evaluate("() => S.qs.map(q => ({ st: q.start, k: q.k, ans: q.ans, n: q.opts.length, l: APP.itemLabel(q) }))")
        check("50音ならべ：作った 問題（か行〜な行で か・さ／難しい あ・い）", len(q) == 2 and q[0]["st"] == 1 and q[0]["k"] == 3 and q[0]["ans"] == ["か", "さ"] and q[0]["n"] == 6 and q[1]["k"] == 5 and q[1]["ans"] == ["あ", "い"], q)
        pg.close()
        def kOf(app_, lab, lv=None):
            return next(x[0] for x in PK[app_] if x[1] == lab and (lv is None or x[0].startswith(lv + ":")))
        for name, w1, w2 in [("fusen", "犬", "顕微鏡"), ("setsumei", "犬", "フクロウ")]:
            k1, k2 = kOf(name, w1), kOf(name, w2)
            pg = app(name, {"pick": [k2, k1], "n": 2}, 1200)
            q = pg.evaluate("() => window.ggPeek()")
            check(name + "：えらんだ ことばを えらんだ 順に（難しさは ことばごと）", q["t"] == [w2, w1] and q["set"] == 2 and q["qk"] == [k2, k1] and all(n >= 2 for n in q["opt"]), q)
            pg.close()
        bk = [x for x in PK["bun"] if x[0].startswith("easy:")][:2]
        pg = app("bun", {"pick": [bk[1][0], bk[0][0]], "n": 2})
        q = pg.evaluate("() => S.qs.map(q => APP.itemLabel(q))")
        check("文をつくろう：えらんだ 話題を えらんだ 順に", q == [bk[1][1], bk[0][1]], [q, bk])
        pg.close()
        pg = app("goso", {"lv": "easy", "type": "cat", "topics": ["cat:野菜", "cat:魚", "cat:動物"], "ord": True, "n": 0}, 900)
        q = pg.evaluate("() => G.items.map(o => P(o.w))")
        check("語想起：えらんだ 順に 1つずつ", q == ["野菜", "魚", "動物"], q)
        pg.close()
        pg = app("goso", {"lv": "easy", "type": "cat", "topics": ["cat:野菜", "cat:魚"], "n": 4}, 900)
        q = pg.evaluate("() => G.items.length")
        check("語想起：えらんだ 順に しない ときは いつもどおり（4つ）", q == 4, q)
        pg.close()

        # ---------- 成績一覧：設定 ----------
        sp.click("#t-setup")
        sp.fill("#cfgUrl", f"https://script.google.com/macros/s/{DEP}/exec"); sp.fill("#cfgKey", "testpass"); sp.fill("#cfgApp", BASE)
        sp.click("#saveCfg"); sp.wait_for_timeout(800)
        sp.click("#t-menu"); sp.fill("#mNew", "8"); sp.click("#mPick"); sp.wait_for_timeout(300)
        row = lambda name: sp.locator(".m-row", has=sp.locator(".m-on span", has_text=name)).first
        def openPick(name):
            m = row(name); m.locator("input[data-f=on]").check(); sp.wait_for_timeout(100)
            m.locator("[data-detopen]").click(); sp.wait_for_timeout(100)
            m.locator("[data-popen]").first.click(); sp.wait_for_timeout(150)
        # 音（上級）：1問 えらんで 空白を 決める
        openPick("音を選ぶ練習（上級）")
        row("音を選ぶ練習（上級）").locator(f'[data-pk="{o2[0][0]}"]').check(); sp.wait_for_timeout(150)
        row("音を選ぶ練習（上級）").locator("[data-pxopen]").first.click(); sp.wait_for_timeout(150)
        row("音を選ぶ練習（上級）").locator("[data-pxb$=':2']").click(); sp.wait_for_timeout(120)
        row("音を選ぶ練習（上級）").locator("[data-pxb$=':4']").click(); sp.wait_for_timeout(120)
        txt = row("音を選ぶ練習（上級）").locator(".m-psel").inner_text()
        check("成績一覧：音（上級）の 空白を 決める（2・4文字目）", "空白：2・4文字目" in txt, txt)
        sp.screenshot(path=f"{SHOTS}/pick2_oto2.png")
        # 仲間えらび：くだもの（普通）の カード
        openPick("仲間えらび")
        row("仲間えらび").locator("[data-pq]").fill("くだもの"); sp.wait_for_timeout(200)
        row("仲間えらび").locator(f'[data-pk="{fruit[0]}"]').check(); sp.wait_for_timeout(150)
        row("仲間えらび").locator("[data-pxopen]").first.click(); sp.wait_for_timeout(150)
        for x in ["0", "1"]: row("仲間えらび").locator(f'[data-pxt$=":{x}"]').click(); sp.wait_for_timeout(120)
        row("仲間えらび").locator("details.m-pxd", has_text="動物").locator("summary").click(); sp.wait_for_timeout(100)
        row("仲間えらび").locator('[data-pxd$=":5:1"]').click(); sp.wait_for_timeout(120)
        txt = row("仲間えらび").locator(".m-psel").inner_text()
        check("成績一覧：仲間えらびの カードを 決める（仲間2・まちがい1）", "仲間 2まい・まちがい 1まいを 決めた" in txt, txt)
        sp.screenshot(path=f"{SHOTS}/pick2_nakama.png")
        # 50音ならべ：問題を 作る
        openPick("50音ならべ")
        g = row("50音ならべ")
        g.locator("[data-gjst]").select_option("2"); sp.wait_for_timeout(150)
        row("50音ならべ").locator('[data-gjc$=":し"]').click(); sp.wait_for_timeout(100)
        row("50音ならべ").locator('[data-gjc$=":た"]').click(); sp.wait_for_timeout(100)
        row("50音ならべ").locator("[data-gjadd]").click(); sp.wait_for_timeout(150)
        txt = row("50音ならべ").locator(".m-psel").inner_text()
        check("成績一覧：50音ならべの 問題を 作る（さ行〜な行で し・た）", "し・た（さ行〜な行・普通）" in txt, txt)
        sp.screenshot(path=f"{SHOTS}/pick2_gojuon.png")
        # 語想起：えらんだ 順に 1つずつ
        m = row("語想起タイムアタック"); m.locator("input[data-f=on]").check(); sp.wait_for_timeout(100)
        m.locator("[data-detopen]").click(); sp.wait_for_timeout(100)
        row("語想起タイムアタック").locator("[data-ordopen]").click(); sp.wait_for_timeout(150)
        for t in ["cat:魚", "cat:野菜"]:
            row("語想起タイムアタック").locator(f'[data-tk="{t}"]').check(); sp.wait_for_timeout(120)
        txt = row("語想起タイムアタック").inner_text()
        check("成績一覧：語想起を えらんだ 順に（魚→野菜）", "1問ずつ 2問（えらんだ順）" in txt or "えらんだ 順に 1つずつ" in txt, txt[:300])
        sp.click("#mSave"); sp.wait_for_timeout(900)
        mm = get("menu=8"); its = {it["app"]: it for it in mm.get("items", [])}
        check("保存：細かい 決め方（pickx）・えらんだ 順（ord）", its.get("oto2", {}).get("pickx") == ["b2.4"] and its.get("nakama", {}).get("pickx") == ["t01-51"]
              and its.get("gojuon", {}).get("pickx") == ["w2-した"] and its.get("gojuon", {}).get("pick") == ["normal::" + h("し・た")]
              and its.get("goso", {}).get("ord") is True and its.get("goso", {}).get("topics") == ["cat:魚", "cat:野菜"], its)
        # 利用者の アプリで 開く（受け取り先 → メニュー → 練習）
        uc = b.new_context(viewport={"width": 420, "height": 900}); uc.route("https://script.google.com/**", gas)
        up = uc.new_page(); up.on("pageerror", lambda e: errs.append("app:" + str(e)))
        up.goto(BASE + f"?u=8&s={DEP}"); up.wait_for_timeout(1500)
        up.click("#doorHw"); up.wait_for_timeout(300)
        up.locator(".hb-go").first.click(); up.wait_for_timeout(1500)
        fr = up.frames[1]
        q = fr.evaluate("() => ({ px: window.GG_FIX.pickx, bl: S && S.qs ? S.qs.map(q => q.blanks) : null })")
        check("アプリ：メニューから 開くと 決めた 空白（2・4文字目）", q["px"] == ["b2.4"] and q["bl"] == [[1, 3]], q)
        uc.close()

        # ---------- 2. 宿題の 記録を ふだんの 難しさ・種類に ----------
        # 名前で さがす 確かめなので、名前が 1つしか ない 問題を つかう（組み立てるたびに 並びが かわり、同じ名前が 普通と 難しいの 両方に ある ことが あるため）
        _uniq = lambda x: sum(1 for y in PK["meishi"] if y[1] == x[1]) == 1
        mk = [x for x in PK["meishi"] if x[0].startswith("normal:") and _uniq(x)][:3]; mh = [x for x in PK["meishi"] if x[0].startswith("hard:") and _uniq(x)][:2]
        R = sp.evaluate("""([mk, mh]) => {
          const d = (dd, hh) => new Date(2026, 11, dd, hh, 0);
          const rec = (at, level, items, marks, ex, app) => ({ recv: at, at, user: 'Q1', app: app || '名詞の練習', type: '', level, score: [...marks].filter(c => c === '〇').length, max: marks.length, marks, items: items.join('／'), sec: 100, uid: 'u' + at.getTime() + level, appId: 'meishi', ex: ex || {} });
          rows = [rec(d(1, 10), '普通', [mk[0][1] + '〇（2秒）', mk[1][1] + '×（5秒・えらんだ：x）'], '〇×'),
                  rec(d(2, 10), '宿題（指定 3問）', [mk[1][1] + '〇（3秒）', mh[0][1] + '×（6秒）', mk[2][1] + '〇（2秒）'], '〇×〇', { qk: [mk[1][0], mh[0][0], mk[2][0]] }),
                  rec(d(3, 10), '宿題（指定 2問）', [mk[0][1] + '×（4秒）', mh[1][1] + '〇（3秒）'], '×〇'),
                  rec(d(4, 10), '難しい', [mh[0][1] + '〇（3秒）'], '〇')];
          audios = []; document.getElementById('range').value = '0'; selected = 'Q1'; document.getElementById('t-data').click(); qaApp = null; qaC = { ty: null, lv: null }; renderDetail();
          const pr = [...document.querySelectorAll('.prac')].map(p => ({ h: p.querySelector('h3').textContent, sub: p.querySelector('.sub').textContent, lv: [...p.querySelectorAll('.lv-t tbody th')].map(t => t.textContent.trim()) }));
          const lvOpts = [...document.querySelectorAll('#qaLv option')].map(o => o.textContent);
          return { pr, lvOpts, parts: splitAll(rows).map(r => [r.level, r.max, r.marks]) };
        }""", [mk, mh])
        check("記録を 分ける：宿題の 1回が 普通・難しいの 部分に（前の 記録も 名前で）", R["parts"] == [["普通", 2, "〇×"], ["普通", 2, "〇〇"], ["難しい", 1, "×"], ["普通", 1, "×"], ["難しい", 1, "〇"], ["難しい", 1, "〇"]], R["parts"])
        mp = [x for x in R["pr"] if x["h"].startswith("名詞の練習")]
        check("練習の カードが 1つ（宿題で 分かれない）・4回", len(mp) == 1 and "4回" in mp[0]["sub"], mp)
        check("難しさの 表に「宿題（指定）」が ない", mp and all("宿題" not in x for x in mp[0]["lv"]) and any(x.endswith("普通") for x in mp[0]["lv"]) and any(x.endswith("難しい") for x in mp[0]["lv"]), mp and mp[0]["lv"])
        check("問題別の 推移の 難しさにも「宿題（指定）」が ない", R["lvOpts"] and not any("宿題" in x for x in R["lvOpts"]), R["lvOpts"])
        sp.locator("#qaBox").screenshot(path=f"{SHOTS}/pick2_qa.png")

        # ---------- 5. まちがえた 問題を 宿題に ----------
        sp.select_option("#qaLv", "普通"); sp.wait_for_timeout(200)
        n_btn = sp.locator("[data-qahw]").count()
        sp.locator("#qaBox tr", has_text=mk[1][1]).locator("[data-qahw]").click(); sp.wait_for_timeout(400)
        D = sp.evaluate("() => ({ tab: !document.getElementById('p-menu').hidden, u: mUser, d: draft.filter(x => x.app === 'meishi').map(x => ({ on: x.on, pick: x.pick, px: x.pickx })), msg: document.getElementById('mSaveMsg').textContent })")
        md = [x for x in D["d"] if x["pick"]]
        check("＋宿題：練習メニューの 下書きに 入る（まだ 保存しない）", D["tab"] and D["u"] == "Q1" and md and md[0]["pick"] == [mk[1][0]] and md[0]["on"] and "まだ 保存して いません" in D["msg"], [n_btn, D])
        sp.click("#t-data"); sp.wait_for_timeout(300)
        sp.evaluate("() => { selected = 'Q1'; renderDetail(); }"); sp.wait_for_timeout(200)
        has = sp.locator("#qaBox tr", has_text=mk[1][1]).locator(".qa-in").count()
        check("＋宿題：入れた 問題は「宿題に 入って いる」", has == 1, has)
        sp.click("#qaHwAll"); sp.wait_for_timeout(400)
        D = sp.evaluate("() => draft.filter(x => x.app === 'meishi' && x.pick.length).map(x => x.pick)")
        check("まとめて：まちがえた ことの ある 問題を 全部（ふえる）", D and len(D[0]) >= 2 and D[0][0] == mk[1][0], D)
        # 音（上級）：まちがえた ときと 同じ 空白で
        sp.evaluate("""(o) => { const at = new Date(2026, 11, 5, 10, 0);
          rows.push({ recv: at, at, user: 'Q1', app: '音を選ぶ練習（上級）', type: '', level: '普通', score: 0, max: 1, marks: '×', items: o + '×（4秒・ねらい：1・3・えらんだ：か（1文字目は さ））', sec: 30, uid: 'o2x', appId: 'oto2', ex: {} });
          qaApp = '音を選ぶ練習（上級）'; selected = 'Q1'; document.getElementById('t-data').click(); renderDetail(); }""", o2[0][1])
        sp.wait_for_timeout(200)
        sp.locator("#qaBox [data-qahw]").first.click(); sp.wait_for_timeout(400)
        D = sp.evaluate("() => draft.filter(x => x.app === 'oto2' && x.pick.length).map(x => [x.pick, x.pickx])")
        check("＋宿題（音（上級））：まちがえた ときと 同じ 空白（b1.3）", D and o2[0][0] in D[0][0] and D[0][1][D[0][0].index(o2[0][0])] == "b1.3", D)
        check("ページの エラーなし", not errs, errs[:5])
        b.close()
finally:
    srv.terminate()
print("BAD", BAD)
