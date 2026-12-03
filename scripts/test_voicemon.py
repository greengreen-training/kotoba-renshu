"""声を 出そう：声の モニター（課題なし）の テスト
   150Hz の「あー」に 近い 音を にせの マイクに 流し、その場の 表示（高さ・音名・続いた声）→ とめて しらべた 結果（高さ・ジッター・HNR など）→
   記録 → おわると 成績（声のモニター・点数なし）を 確かめる。計算そのものは 合成した 声で 確かめる。"""
import os as _os, tempfile, wave, struct, math, random, json
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok
    print("OK " if ok else "NG ", name, "" if ok else info)
sr = 48000; random.seed(1)
WAV = _os.path.join(tempfile.gettempdir(), "gg_vowel150.wav")
out = [0.0] * int(sr * 0.5); n = int(sr * 3.5); ph = 0.0
for i in range(n):
    ph += 150.0 / sr
    out.append(0.25 * min(1, i / 2400, (n - i) / 2400) * sum(math.sin(2 * math.pi * h * ph) / h for h in range(1, 10)) + random.gauss(0, 0.002))
out += [0.0] * sr
w = wave.open(WAV, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(x * 32767)))) for x in out)); w.close()

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", f"--use-file-for-fake-audio-capture={WAV}", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, permissions=["microphone"])
    errs = []
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:8766/hassei.html"); pg.wait_for_timeout(500)
    t = pg.evaluate("() => [...document.querySelectorAll('#levels .level')].map(b => b.dataset.type)")
    check("題名の 画面：いちばん 上に「声の モニター」・課題も 残る", t[0] == "free" and "long" in t and "pataka" in t, t)
    # 計算（合成した 声）：ジッター・シマー・HNR が 作った 値に 近い
    q = pg.evaluate("""() => { const sr = 48000; const mk = (jit, shim, snr) => { const d = new Float32Array(sr * 3.5); let i = sr / 2; let s = 1;
        const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
        while (i < sr * 3.2) { const T = sr / 180 * (1 + (rnd() * 2 - 1) * jit), a = 1 + (rnd() * 2 - 1) * shim; for (let k = 0; k < T && i < d.length; k++, i++) { let v = 0; for (let h = 1; h <= 8; h++) v += Math.sin(2 * Math.PI * h * k / T) / h; d[i] = 0.2 * a * v; } }
        if (snr) { let ps = 0, c = 0; for (let k = sr / 2; k < sr * 3.2; k++) { ps += d[k] * d[k]; c++; } const sd = Math.sqrt(ps / c / snr); for (let k = 0; k < d.length; k++) d[k] += sd * Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd()); }
        const a = analyzeVoice(d, sr), det = voiceDetail(d, sr, a.segs), q = voiceQuality(d, sr, det); return { f0: det.pitch.mean, long: q.longest, jit: q.jitter, shim: q.shimmer, hnr: q.hnr, cpp: q.cpp }; };
      return { clean: mk(0, 0, 0), jit: mk(0.02, 0, 0), shim: mk(0, 0.1, 0), snr10: mk(0, 0, 10), snr20: mk(0, 0, 100) }; }""")
    check("計算：きれいな 声は ジッター・シマー ほぼ 0、HNR 高い", q["clean"]["jit"] < 0.2 and q["clean"]["shim"] < 0.5 and q["clean"]["hnr"] > 30 and abs(q["clean"]["f0"] - 180) < 2 and abs(q["clean"]["long"] - 2.7) < 0.2, q["clean"])
    check("計算：周期を ±2% ゆらすと ジッター 約1%", 0.7 < q["jit"]["jit"] < 1.6, q["jit"])
    check("計算：振幅を ±10% ゆらすと シマー 約6%", 4.5 < q["shim"]["shim"] < 8, q["shim"])
    check("計算：雑音 10dB・20dB で HNR が その くらい", abs(q["snr10"]["hnr"] - 10) < 2 and abs(q["snr20"]["hnr"] - 20) < 2.5, [q["snr10"]["hnr"], q["snr20"]["hnr"]])
    check("計算：雑音が 多いほど CPP が 小さい", q["clean"]["cpp"] > q["snr20"]["cpp"] > q["snr10"]["cpp"], [q["clean"]["cpp"], q["snr20"]["cpp"], q["snr10"]["cpp"]])
    pg.evaluate("() => { window.__msgs = []; window.addEventListener('message', e => { if (e.data && e.data.gg) window.__msgs.push(e.data); }); }")
    pg.click('.level[data-type="free"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("() => ({ mon: !document.getElementById('vmScreen').hidden, title: document.getElementById('title').hidden, quiz: document.getElementById('quiz').hidden })")
    check("押すと モニターが 開く（問題には ならない）", st["mon"] and st["title"] and st["quiz"], st)
    pg.click("#vmRec"); pg.wait_for_timeout(2300)
    lv = pg.evaluate("() => ({ hz: document.getElementById('vmHz').textContent, note: document.getElementById('vmNote').innerText, db: document.getElementById('vmDb').textContent, run: parseFloat(document.getElementById('vmRun').textContent), on: document.getElementById('vmRec').classList.contains('on') })")
    check("その場で 高さ（Hz・音名）・大きさ・続いて いる 声", lv["on"] and lv["hz"].isdigit() and abs(int(lv["hz"]) - 150) <= 4 and "レ3" in lv["note"] and lv["db"].lstrip("-").isdigit() and lv["run"] > 0.3, lv)
    pg.screenshot(path=f"{SHOTS}/voicemon_live.png", full_page=True)
    pg.wait_for_timeout(2500)
    pg.click("#vmRec"); pg.wait_for_selector("#vmRes:not([hidden])", timeout=20000)
    h = pg.evaluate("() => vmHist()[0]")
    check("とめると しらべる：高さ 150Hz・続いた 声・ジッター 小さい・HNR 高い", h and abs(h["f0"] - 150) < 3 and h["longest"] > 2 and h["jitter"] is not None and h["jitter"] < 1 and h["hnr"] > 15 and h["cpp"] is not None, h)
    tx = pg.inner_text("#vmRes")
    check("結果の 表（MPT・ジッター・シマー・HNR・CPP・目安）", all(k in tx for k in ["MPT", "ジッター", "シマー", "HNR", "CPP", "目安"]), tx[:200])
    check("記録の 表に 1行", pg.locator("#vmHist tbody tr").count() == 1, "")
    pg.screenshot(path=f"{SHOTS}/voicemon_result.png", full_page=True)
    au = [m for m in pg.evaluate("window.__msgs") if m.get("gg") == "audio"]
    check("録った 声を メニューに 渡す", len(au) == 1 and "声のモニター" in au[0]["label"], [m.get("label") for m in au])
    pg.click("#vmEnd"); pg.wait_for_timeout(300)
    res = [m for m in pg.evaluate("window.__msgs") if m.get("gg") == "result"]
    check("おわると 成績（声のモニター・点数なし・1回ずつの 数字）", len(res) == 1 and res[0]["typeName"] == "声のモニター" and res[0]["max"] == 0 and "ジッター" in res[0]["items"][0] and not pg.locator("#title").is_hidden(), res)
    pg.close()
    # 宿題で「声の モニター」に したときは すぐ 開く
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("window.GG_FIX = { lv: '', type: 'free' };")
    pg.goto("http://localhost:8766/hassei.html"); pg.wait_for_timeout(600)
    check("宿題（声の モニター）は 開くと すぐ モニター", pg.evaluate("!document.getElementById('vmScreen').hidden && document.getElementById('title').hidden"), "")
    pg.close()
    check("ページの エラーなし", not errs, errs[:3])
    b.close()
print("BAD", bad)
