"""録音を まとめて 保存（WAV・Praat 用）と 話す 速さの テスト（2026-12-08〜）
   ・成績一覧の［この月の 録音を まとめて 保存］で ZIP：WAV（Praat で 開ける）・list.csv・kotoba_praat.praat・README.txt
   ・list.csv：言い始め・ポーズ・文字起こし・モーラ数・話す 速さ・構音の 速さ（かな／漢字まじり。漢字は 辞書で 読む）
   ・読めない 録音は 元の 形で 入れ、メモを 書く
   ・中の Praat の スクリプトを 本物の Praat（parselmouth）で 動かし、praat_results.csv が できる
   ・録音の［解析］に モーラ数・話す 速さ。文字起こしを 直すと 速さも かわる"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json, subprocess, urllib.request, urllib.parse, base64, io, wave, zipfile, csv, tempfile, shutil
import numpy as np
from playwright.sync_api import sync_playwright
DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
GAS = "http://localhost:8797/"
# 漢字の 読みの 辞書（kuromoji）：テストでは インターネットの かわりに 手元の ものを 使う（npm で 入れる）
KURO = _os.environ.get("KURO_DIR") or "/home/claude/kuro/node_modules/kuromoji"
if not _os.path.exists(KURO):
    d = tempfile.mkdtemp(); subprocess.run(["npm", "install", "--prefix", d, "kuromoji@0.1.2", "--silent"], check=True); KURO = d + "/node_modules/kuromoji"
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
def kuro(route):
    path = urllib.parse.urlparse(route.request.url).path.split("/kuromoji@0.1.2/")[1]
    route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*"}, body=open(f"{KURO}/{path}", "rb").read())
def get(q): return json.loads(urllib.request.urlopen(GAS + "?" + q).read())
def post(b): return json.loads(urllib.request.urlopen(urllib.request.Request(GAS, data=json.dumps(b).encode(), method="POST")).read())
SR = 16000
def wav_b64(sig):
    a = (np.clip(sig, -1, 1) * 32767).astype("<i2"); bio = io.BytesIO()
    with wave.open(bio, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
    return base64.b64encode(bio.getvalue()).decode()
rng = np.random.default_rng(0)
def voice(f0, d):
    t = np.arange(int(d * SR)) / SR; v = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 6)); return 0.3 * v / np.max(np.abs(v))
quiet = lambda d: rng.normal(0, 0.0008, int(d * SR))
# 0.5秒 だまる → 1.0秒 声 → 0.5秒 ポーズ → 0.8秒 声 → 0.3秒
SIG = np.concatenate([quiet(0.5), voice(150, 1.0), quiet(0.5), voice(150, 0.8), quiet(0.3)])
try:
    post({"action": "setvoice", "key": "testpass", "user": "R1", "voice": True})
    ids = []
    for i, (ts, label, data, mime) in enumerate([
        ("2026-12-02T01:00:00Z", "りんご", wav_b64(SIG), "audio/wav"),
        ("2026-12-03T01:00:00Z", "天気", wav_b64(SIG), "audio/wav"),
        ("2026-12-04T01:00:00Z", "こわれた録音", base64.b64encode(b"not audio at all").decode(), "audio/webm"),
        ("2026-11-20T01:00:00Z", "11月", wav_b64(SIG), "audio/wav")]):
        r = post({"action": "audio", "user": "R1", "uid": f"z-{i}", "ts": ts, "appName": "名詞の練習（録音）", "label": label, "mime": mime, "dur": 3.1, "data": data})
        assert r.get("ok"), r
    aud = {row[4]: row[7] for row in get("key=testpass")["audio"] if row[2] == "R1"}   # 7列目＝ファイルの ID
    assert post({"action": "settext", "key": "testpass", "id": aud["りんご"], "text": "りんごを たべました"}).get("ok")
    assert post({"action": "settext", "key": "testpass", "id": aud["天気"], "text": "今日は雨が降っています"}).get("ok")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        errs = []
        st = b.new_context(viewport={"width": 1250, "height": 1000}, accept_downloads=True)
        st.route("https://script.google.com/**", gas); st.route("https://cdn.jsdelivr.net/npm/kuromoji@0.1.2/**", kuro)
        sp = st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:" + str(e)))
        sp.goto(BASE + "seiseki.html")
        sp.click("#t-setup")
        sp.fill("#cfgUrl", f"https://script.google.com/macros/s/{DEP}/exec"); sp.fill("#cfgKey", "testpass"); sp.fill("#cfgApp", BASE)
        sp.click("#saveCfg"); sp.wait_for_timeout(500)
        sp.click("#t-data"); sp.select_option("#range", "30"); sp.click("#reload"); sp.wait_for_timeout(800)
        sp.evaluate("() => { selected = 'R1'; renderDetail(); }"); sp.wait_for_timeout(200)
        sp.click('[data-recmon="2026-12"]'); sp.wait_for_timeout(200)
        btn = sp.locator("[data-reczip]")
        check("［この月の 録音を まとめて 保存（WAV・Praat 用）］が ある", btn.count() == 1 and "Praat" in btn.inner_text(), btn.count())
        with sp.expect_download(timeout=60000) as dl: btn.click()
        d = dl.value; zpath = d.path()
        check("ZIP の 名前（録音_番号_月.zip）", d.suggested_filename == "録音_R1_2026-12.zip", d.suggested_filename)
        z = zipfile.ZipFile(zpath); names = z.namelist()
        print("   ", names)
        wavs = [n for n in names if n.endswith(".wav")]
        check("中身：WAV 2つ・元の 形 1つ・list.csv・Praat の スクリプト・README", len(wavs) == 2 and any(n.endswith(".webm") for n in names) and {"list.csv", "kotoba_praat.praat", "README.txt"} <= set(names) and z.testzip() is None, names)
        check("ファイル名は 番号_日付_時刻_連番（英数字だけ）", all(n.startswith("R1_202612") for n in wavs) and all(n.isascii() for n in names), wavs)
        with z.open(wavs[0]) as f, wave.open(f) as w:
            check("WAV：モノラル・16ビット・44.1kHz・長さ そのまま", (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 44100) and abs(w.getnframes() / 44100 - 3.1) < 0.05, (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()))
        rows = list(csv.reader(io.StringIO(z.read("list.csv").decode("utf-8-sig"))))
        for r in rows: print("   ", r[:3], r[5:16], r[18:])
        hd = rows[0]; R = {r[4]: dict(zip(hd, r)) for r in rows[1:]}
        a = R.get("りんご", {})
        check("list.csv：12月の 3こ（11月は 入らない）", len(rows) == 4 and "11月" not in R, len(rows))
        check("言い始め 約0.5秒・ポーズ 1回（約0.5秒）・話している 約1.8秒", abs(float(a["言い始めまで（秒）"]) - 0.5) < 0.08 and a["ポーズの数（0.25秒以上）"] == "1" and abs(float(a["ポーズの合計（秒）"]) - 0.5) < 0.1 and abs(float(a["話している時間（秒）"]) - 1.8) < 0.15, a)
        check("かなの 文字起こし：モーラ数 9・話す 速さ 約3.9・構音 約5.0", a["モーラ数"] == "9" and abs(float(a["話す速さ（モーラ/秒・ポーズをふくむ）"]) - 3.9) < 0.3 and abs(float(a["構音の速さ（モーラ/秒・話している所だけ）"]) - 5.0) < 0.4, a)
        t = R.get("天気", {})
        check("漢字まじり「今日は雨が降っています」→ 辞書で 読んで 12モーラ", t.get("モーラ数") == "12" and not t.get("メモ"), t)
        x = R.get("こわれた録音", {})
        check("読めない 録音は 元の 形で 入れ、メモを 書く", x.get("ファイル名", "").endswith(".webm") and "元の 形" in x.get("メモ", ""), x)
        readme = z.read("README.txt").decode("utf-8-sig")
        check("README：Praat の 使い方・気をつけること", "Open Praat script" in readme and "言い始めまでの 時間は「録音を 始めてから」" in readme)
        # 中の Praat の スクリプトを 本物の Praat で 動かす
        tmp = tempfile.mkdtemp(); z.extractall(tmp)
        try:
            import parselmouth
            cwd = _os.getcwd(); _os.chdir(tmp)
            try: parselmouth.praat.run_file(f"{tmp}/kotoba_praat.praat")
            finally: _os.chdir(cwd)
            pr = list(csv.DictReader(open(f"{tmp}/praat_results.csv", encoding="ascii")))
            print("   ", pr[0])
            check("Praat で 動く：praat_results.csv（WAV 2つ。言い始め 約0.5秒・ポーズ 1・高さ 約150Hz）", len(pr) == 2 and abs(float(pr[0]["onset_s"]) - 0.5) < 0.08 and pr[0]["pauses"] == "1" and abs(float(pr[0]["f0_mean_hz"]) - 150) < 3, pr)
        except ImportError:
            print("   （parselmouth が ないので Praat の 確かめは 飛ばす：pip install praat-parselmouth）")
        shutil.rmtree(tmp, ignore_errors=True)
        sp.wait_for_timeout(4500)
        # 解析に 話す 速さ
        rid = aud["りんご"]
        sp.click(f'[data-anaopen="{rid}"]')
        sp.wait_for_function(f"() => {{ const b = document.querySelector('[data-rate=\"{rid}\"]'); return b && /モーラ数/.test(b.innerText); }}", timeout=20000)
        txt = sp.inner_text(f'[data-rate="{rid}"]').replace("\n", " ")
        check("［解析］に モーラ数・話す 速さ・構音の 速さ", "9" in txt and "モーラ/秒" in txt and "構音の 速さ" in txt, txt)
        sp.fill(f'[data-txt="{rid}"]', "りんご"); sp.dispatch_event(f'[data-txt="{rid}"]', "input"); sp.wait_for_timeout(1500)
        txt2 = sp.inner_text(f'[data-rate="{rid}"]').replace("\n", " ")
        check("文字起こしを 直すと 速さも かわる（3モーラ）", "モーラ数（文字起こしから） 3" in txt2, txt2)
        sp.locator(f'[data-anarow="{rid}"]').screenshot(path=f"{SHOTS}/rec_rate.png")
        check("エラーなし", not errs, errs[:3])
        b.close()
finally:
    srv.kill()
print("BAD", BAD)
raise SystemExit(1 if BAD else 0)
