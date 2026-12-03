"""声を 出そう（発声の 練習）のテスト
   ・測る 計算：長さの きまった 声・大きさ・高さの 幅・パタカの 速さを 作って、値が 合うか
   ・画面：4つの しゅるいが 出る／録音 → しらべる → 結果と〇△× → 自分の 声を 聞ける／録った 声を メニューに 渡す"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
B = "http://localhost:8766/hassei.html"
bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok
    print("OK " if ok else "NG ", name, "" if ok else info)

MEASURE = """() => {
  const sr = 48000, voice = (sec, f0f, amp) => { const d = new Float32Array(Math.round(sr * sec)); let ph = 0; for (let i = 0; i < d.length; i++) { const t = i / sr; ph += 2 * Math.PI * f0f(t) / sr; let v = 0; for (let k = 1; k <= 20; k++) v += Math.sin(k * ph) / k; d[i] = amp * v; } return d; };
  const pad = (d, a, b) => { const o = new Float32Array(Math.round(sr * a) + d.length + Math.round(sr * b)); for (let i = 0; i < o.length; i++) o[i] = (Math.random() - .5) * .002; o.set(d, Math.round(sr * a)); return o; };
  const L = hsMeasure({ t: 'long' }, pad(voice(8, () => 150, .15), .5, .5), sr);
  const Ld = hsMeasure({ t: 'loud' }, pad(voice(1.5, () => 180, .05), .3, .3), sr);
  const Pi = hsMeasure({ t: 'pitch' }, pad(voice(2, t => 120 * Math.pow(2, t / 2), .15), .3, .3), sr);
  const burst = new Float32Array(sr * 4); const one = voice(.06, () => 160, .2);
  for (let k = 0; k < 20; k++) burst.set(one, Math.round(sr * (k * .2)));
  const Pk = hsMeasure({ t: 'pataka' }, pad(burst, .3, .3), sr);
  const N = hsMeasure({ t: 'long' }, pad(new Float32Array(sr), .1, .1), sr);
  return { long: L.value, longGrade: hsGrade({ t: 'long' }, L.value), loud: Ld.value, loudMean: Ld.loudMean, pitch: Pi.value, lo: Pi.lo, hi: Pi.hi,
    pk: Pk.value, pkCount: Pk.count, none: !!N.none, label: (() => { const q = { t: 'long', res: L }; return APP.itemLabel(q); })() };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, permissions=["microphone"])
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(B); pg.wait_for_timeout(600)
    m = pg.evaluate(MEASURE)
    check("のばす声：8秒の声 → 8.0秒・目標10秒の7割以上で△", abs(m["long"] - 8.0) < 0.15 and m["longGrade"] == 0.5, m)
    check("大きな声：声の大きさ（dB）が出る", m["loud"] is not None and -40 < m["loud"] < -15, m)
    check("高い声・低い声：120→240Hz → 幅 約9.6半音（下から1割〜上から1割）", 8.5 < m["pitch"] < 10.5 and 120 <= m["lo"] < 135 and 215 < m["hi"] <= 240, m)
    check("パタカ：1秒に5回 × 4秒 → 約5回／秒", 19 <= m["pkCount"] <= 21 and 4.6 < m["pk"] < 5.6, m)
    check("声がない → 声なし", m["none"])
    check("記録の書き方（のばす声：8.0秒）", m["label"] == "のばす声：8.0秒", m["label"])
    # しゅるいと 難しさの 画面
    types = pg.evaluate("() => APP.types.map(t => t.key)")
    check("しゅるい：声のモニター・のばす・大きな・高低・パタカ・まぜる", types == ["free", "long", "loud", "pitch", "pataka", "mix"], types)
    # 難しさは 出さない。課題の ボタンを 押すと すぐ 始まる
    check("はじめの画面：難しさなし・モニターと課題で6つ", pg.locator(".level[data-lv]").count() == 0 and pg.locator(".level[data-type]").count() == 6 and not pg.locator("#typeBox").is_visible(), pg.locator(".level").count())
    pg.click('.level[data-type="pataka"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("() => ({ quiz: !document.getElementById('quiz').hidden, type: S.type, words: S.qs.map(q => q.s) })")
    check("課題を押すと すぐ始まる（パタカ：パ・タ・カ・パタカ）", st["quiz"] and st["type"] == "pataka" and st["words"][:4] == ["パ", "タ", "カ", "パタカ"], st)
    pg.evaluate("() => { show('title'); }")
    for t in ["long", "loud", "pitch", "pataka", "mix"]:
        pg.evaluate(f"() => {{ curType = '{t}'; start('normal'); }}"); pg.wait_for_timeout(200)
        ok = pg.locator("#stage .hs-word").is_visible() and pg.locator("#hsLive").count() == 1 and pg.locator("#recBtn").is_visible() and len(pg.evaluate("S.qs")) == 6
        check(f"問題の画面（{t}）", ok)
        pg.evaluate("() => { show('title'); }")
    pg.evaluate("() => renderTitle()"); pg.screenshot(path=f"{SHOTS}/hassei_title.png", full_page=True)
    # 個人別メニューで 課題を 決めたとき（難しさは 空）：すぐ その課題で 始まる
    p2 = ctx.new_page(); p2.add_init_script("window.GG_FIX = { lv: '', type: 'pitch', topics: [], n: 2, opts: null };")
    p2.goto(B); p2.wait_for_timeout(600)
    f2 = p2.evaluate("() => ({ quiz: !document.getElementById('quiz').hidden, type: S && S.type, n: S && S.qs.length, home: document.getElementById('home').innerText })")
    check("個人別メニュー：決めた課題で すぐ始まる（問題数も）", f2["quiz"] and f2["type"] == "pitch" and f2["n"] == 2 and "メニュー" in f2["home"], f2)
    p2.close()
    # 録音 → しらべる → 結果（テスト用の マイクは「ピッ」という 音が くりかえし 出る）
    pg.evaluate("() => { window.__msgs = []; window.addEventListener('message', e => { if (e.data && e.data.gg) window.__msgs.push(e.data.gg + ':' + (e.data.label || '')); }); curType = 'loud'; start('easy'); }")
    pg.wait_for_timeout(200)
    pg.click("#recBtn"); pg.wait_for_timeout(2500)
    if pg.evaluate("REC.busy()"): pg.click("#recBtn")
    pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{SHOTS}/hassei_result.png", full_page=True)
    res = pg.evaluate("() => ({ res: !document.getElementById('hsRes').hidden, txt: document.getElementById('hsRes').innerText, mark: S.res.length, play: !document.getElementById('playBtn').disabled && !document.getElementById('playBtn').hidden, next: !document.getElementById('next').hidden, msgs: window.__msgs, label: APP.itemLabel(S.qs[0]) })")
    check("録音 → 結果と〇△× → 次へ", res["res"] and res["mark"] == 1 and res["next"], res)
    check("採点のあとも 自分の声を 聞ける", res["play"], res)
    check("録った声を メニューに 渡す", any(x.startswith("audio:大きな声（1問目）") for x in res["msgs"]), res["msgs"])
    check("記録の書き方（大きな声「…」：-○dB）", res["label"].startswith("大きな声「") and ("dB" in res["label"] or "声なし" in res["label"]), res["label"])
    check("ページのエラーなし", not errs, errs[:3])
    b.close()
print("BAD", bad)
