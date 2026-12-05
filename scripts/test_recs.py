"""録音の 月ごとの 一覧・CSV・消す（受け取りスクリプト v8）と、iPhone で 録り おわったら マイクを 閉じる ことの テスト"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json, subprocess, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright
DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
GAS = "http://localhost:8796/"
srv = subprocess.Popen(["node", f"{ROOT}/scripts/gas_server.js", f"{ROOT}/work/deliver/成績受け取りスクリプト.gs", "8796", "testpass"], stdout=subprocess.PIPE)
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
def post(b): return json.loads(urllib.request.urlopen(urllib.request.Request(GAS, data=json.dumps(b).encode(), method="POST")).read())
WAV = "UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA="
try:
    post({"action": "setvoice", "key": "testpass", "user": "R1", "voice": True})
    for i, ts in enumerate(["2026-10-05T01:00:00Z", "2026-11-03T01:00:00Z", "2026-11-20T01:00:00Z", "2026-12-01T01:00:00Z", "2026-12-04T01:00:00Z", "2026-12-04T02:00:00Z"]):
        r = post({"action": "audio", "user": "R1", "uid": f"m-{i}", "ts": ts, "appName": "名詞の練習（録音）", "label": f"問{i}", "mime": "audio/wav", "dur": 2, "data": WAV})
        assert r.get("ok"), r
    check("受け取り：版8", get("menu=R1").get("v") == 8)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        errs = []
        st = b.new_context(viewport={"width": 1200, "height": 1000}, accept_downloads=True); st.route("https://script.google.com/**", gas)
        sp = st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:" + str(e)))
        sp.goto(BASE + "seiseki.html")
        sp.click("#t-setup")
        sp.fill("#cfgUrl", f"https://script.google.com/macros/s/{DEP}/exec"); sp.fill("#cfgKey", "testpass"); sp.fill("#cfgApp", BASE)
        sp.click("#saveCfg"); sp.wait_for_timeout(500)
        sp.click("#t-data"); sp.select_option("#range", "30"); sp.click("#reload"); sp.wait_for_timeout(800)
        sp.evaluate("() => { selected = 'R1'; renderDetail(); }"); sp.wait_for_timeout(200)
        mons = sp.evaluate("() => [...document.querySelectorAll('.rec-mon')].map(b => b.innerText.replace(/\\s+/g, ' '))")
        check("月の ボタン（新しい 順・数つき。期間の 設定とは べつに 10月も 出る）", mons == ["2026年12月 3", "2026年11月 2", "2026年10月 1"], mons)
        check("はじめは いちばん 新しい 月（12月の 3こ）", sp.locator(".rec-a").count() == 3 and "2026年12月の 録音" in sp.inner_text(".recs"), sp.locator(".rec-a").count())
        sp.click('[data-recmon="2026-10"]'); sp.wait_for_timeout(200)
        check("10月を 押すと 10月の 録音（期間の 外でも）", sp.locator(".rec-a").count() == 1 and "問0" in sp.inner_text(".rec-t"), sp.inner_text(".rec-t")[:100])
        sp.click('[data-recmon="2026-11"]'); sp.wait_for_timeout(200)
        with sp.expect_download() as dl: sp.click("[data-reccsv]")
        path = dl.value.path(); csv = open(path, encoding="utf-8-sig").read()
        check("この月の 一覧を CSV（11月の 2こ・利用者番号）", dl.value.suggested_filename == "録音_R1_2026-11.csv" and csv.count("\n") == 2 and "問1" in csv and "問2" in csv and "R1" in csv and "問3" not in csv, [dl.value.suggested_filename, csv])
        sp.screenshot(path=f"{SHOTS}/recs_month.png", full_page=False)
        # 消す
        sp.click('[data-recmon="2026-12"]'); sp.wait_for_timeout(200)
        fid = sp.evaluate("() => audios.find(a => a.label === '問5').id")
        sp.once("dialog", lambda d: d.accept())
        sp.click(f'[data-adel="{fid}"]'); sp.wait_for_timeout(800)
        rows = [r for r in get("key=testpass")["audio"] if r[2] == "R1"]
        check("消すと 受け取り先の「録音」シートから 消える", len(rows) == 5 and not [r for r in rows if r[4] == "問5"], [r[4] for r in rows])
        check("画面からも 消え、12月は 2こ", sp.locator(".rec-a").count() == 2 and "2026年12月 2" in sp.inner_text(".rec-mons").replace("\n", " "), sp.inner_text(".rec-mons"))
        sp.once("dialog", lambda d: d.dismiss())
        sp.locator("[data-adel]").first.click(); sp.wait_for_timeout(300)
        check("確認で「キャンセル」なら 消さない", len([r for r in get("key=testpass")["audio"] if r[2] == "R1"]) == 5, "")
        bad = post({"action": "delaudio", "key": "wrong", "id": rows[0][7]})
        check("パスワードが ちがうと 消せない", bad.get("error") == "password", bad)
        # iPhone：録り おわったら マイクを 閉じる・mp4 を 先に えらぶ
        ic = b.new_context(viewport={"width": 390, "height": 844}, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
        ip = ic.new_page(); ip.on("pageerror", lambda e: errs.append("ios:" + str(e)))
        ip.add_init_script("""(() => { window.__tracks = []; const fake = () => { const ctx = new AudioContext(), o = ctx.createOscillator(), d = ctx.createMediaStreamDestination(); o.connect(d); o.start(); d.stream.getTracks().forEach(t => window.__tracks.push(t)); return d.stream; };
          navigator.mediaDevices.getUserMedia = async () => fake(); })();""")
        ip.goto("http://localhost:8766/meishirec.html"); ip.wait_for_timeout(400)
        ip.click('.level[data-lv="normal"]'); ip.wait_for_timeout(200)
        ip.click("#recBtn"); ip.wait_for_timeout(800)
        live = ip.evaluate("() => window.__tracks.filter(t => t.readyState === 'live').length")
        ip.click("#recBtn"); ip.wait_for_timeout(600)
        after = ip.evaluate("() => ({ live: window.__tracks.filter(t => t.readyState === 'live').length, ios: REC.ios, play: !document.getElementById('playBtn').hidden })")
        check("iPhone：録音中は マイクが 開き、とめると 閉じる（声が 受話口から 出ない ように）", live == 1 and after["live"] == 0 and after["ios"] and after["play"], [live, after])
        check("ページの エラーなし", not errs, errs[:5])
        b.close()
finally:
    srv.terminate()
print("BAD", BAD)
