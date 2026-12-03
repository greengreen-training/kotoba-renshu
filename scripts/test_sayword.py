"""一文字を言おう・2音のことばを言おう（録音）のテスト
   大きな 字 → 録音 → 自分の 声 → お手本 → 〇×。お手本を 先に 聞くと △。ことばの きまり（2音・特殊音節なし・母音が ちがう）"""
import os as _os, re
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok
    print("OK " if ok else "NG ", name, "" if ok else info)
VOW = {}
for v, row in zip("aiueo", ["あかさたなはまやらわがざだばぱ", "いきしちにひみりぎじぢびぴ", "うくすつぬふむゆるぐずづぶぷ", "えけせてねへめれげぜでべぺ", "おこそとのほもよろをごぞどぼぽ"]):
    for c in row: VOW[c] = v

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, permissions=["microphone"])
    errs = []
    for app, nm in [("onseki", "一文字"), ("tango2", "2音")]:
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://localhost:8766/{app}.html"); pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__msgs = []; window.addEventListener('message', e => { if (e.data && e.data.gg) window.__msgs.push(e.data.gg + ':' + (e.data.label || '')); }); }")
        pg.click('.level[data-lv="normal"]'); pg.wait_for_timeout(300)
        st = pg.evaluate("() => ({ n: S.qs.length, big: (document.querySelector('.sw-big')||{}).innerText || '', fs: parseFloat(getComputedStyle(document.querySelector('.sw-big')).fontSize), rec: !!document.getElementById('recBtn'), judge: document.getElementById('judge').hidden })")
        check(f"{nm}：大きな 字・録音の ボタン（10問）・〇×は まだ 出ない", st["n"] == 10 and st["big"] and st["fs"] >= 80 and st["rec"] and st["judge"], st)
        pg.click("#recBtn"); pg.wait_for_timeout(1500); pg.click("#recBtn"); pg.wait_for_timeout(800)
        key = pg.evaluate("OSAY_KEY = (typeof OSAY !== 'undefined' ? OSAY : TSAY).key(S.qs[0])")
        r = pg.evaluate("() => ({ play: !document.getElementById('playBtn').hidden, judge: !document.getElementById('judge').hidden, msgs: window.__msgs })")
        check(f"{nm}：録音 → 自分の 声を 聞ける・〇×が 出る・声を メニューに 渡す", r["play"] and r["judge"] and ("audio:" + key) in r["msgs"], [key, r])
        pg.click("#modelBtn"); pg.wait_for_timeout(100)
        pg.click("#jOk"); pg.wait_for_timeout(200)
        check(f"{nm}：録音の あとに お手本を 聞いても 〇（1点）", pg.evaluate("S.res[0]") == 1, pg.inner_text("#fb"))
        pg.click("#next"); pg.wait_for_timeout(200)
        pg.click("#modelBtn"); pg.click("#doneBtn"); pg.click("#jOk"); pg.wait_for_timeout(200)
        check(f"{nm}：お手本を 先に 聞いて まねした 〇 は △（0.5点）", pg.evaluate("S.res[1]") == 0.5 and "お手本" in pg.inner_text("#fb"), pg.inner_text("#fb"))
        pg.click("#next"); pg.wait_for_timeout(200)
        pg.click("#doneBtn"); pg.click("#jNg"); pg.wait_for_timeout(200)
        check(f"{nm}：× は 0点", pg.evaluate("S.res[2]") == 0, "")
        # STの お手本が あれば それを 使う
        pg.evaluate("() => { window.GG_MODELS = {}; window.GG_MODELS[(typeof OSAY !== 'undefined' ? OSAY : TSAY).key(S.qs[2])] = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA='; }")
        m = pg.evaluate("() => playModel((typeof OSAY !== 'undefined' ? OSAY : TSAY).key(S.qs[2]), 'x')")
        check(f"{nm}：STの 録音が あれば お手本は その 声", m == "st", m)
        pg.screenshot(path=f"{SHOTS}/sayword_{app}.png", full_page=True)
        labs = pg.evaluate("""() => { const out = {}; ['easy','normal','hard'].forEach(lv => { const s = new Set(); for (let k = 0; k < 40; k++) APP.make(lv).forEach(q => s.add(APP.itemLabel(q))); out[lv] = [...s]; }); return out; }""")
        if app == "onseki":
            check("一文字：簡単は あ・か・さ・た・な行だけ", set("".join(labs["easy"])) <= set("あいうえおかきくけこさしすせそたちつてとなにぬねの") and len(labs["easy"]) == 25, labs["easy"])
            check("一文字：普通は 清音（濁音なし）・難しいは 濁音も", not any(c in "がざだばぱ" for c in labs["normal"]) and any(c in "がぎぐげご" for c in labs["hard"]), [labs["normal"][:5], labs["hard"][:5]])
        else:
            words = pg.evaluate("T2_ALL.map(w => w.kana)")
            badw = [w for w in words if len(w) != 2 or any(c in "ゃゅょぁぃぅぇぉっんー" for c in w) or w[0] not in VOW or w[1] not in VOW or VOW[w[0]] == VOW[w[1]]]
            check(f"2音：ことばの きまり（2音・特殊音節なし・母音が ちがう）{len(words)}語", not badw and len(words) >= 60, badw)
            check("2音：同じ ことばが 2回 ない", len(words) == len(set(words)), [w for w in words if words.count(w) > 1])
            shows = pg.evaluate("() => ({ e: t2Show(T2_ALL[0], 'easy'), n: t2Show(T2_ALL[0], 'normal'), h: t2Show(T2_ALL[0], 'hard') })")
            check("2音：簡単＝ひらがな・普通＝漢字と ふりがな・難しい＝漢字だけ", re.fullmatch(r"[ぁ-ゖ]{2}", shows["e"]) and "<rt>" in shows["n"] and "<" not in shows["h"] and shows["h"] != shows["e"], shows)
        pg.close()
    # お題（行・仲間）を 決めると その中から 出る
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("window.GG_FIX = { lv: 'normal', topics: ['ha'] };")
    pg.goto("http://localhost:8766/onseki.html"); pg.wait_for_timeout(500)
    q = pg.evaluate("S && S.qs.map(q => q.c).join('')")
    check("一文字：お題（は行）を 決めると は行だけ", q and set(q) <= set("はひふへほ"), q)
    pg.close()
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script("window.GG_FIX = { lv: 'hard', topics: ['food'] };")
    pg.goto("http://localhost:8766/tango2.html"); pg.wait_for_timeout(500)
    q = pg.evaluate("S && S.qs.map(q => q.cat)")
    check("2音：お題（たべもの）を 決めると たべものだけ", q and set(q) == {"food"}, q)
    pg.close()
    check("ページの エラーなし", not errs, errs[:3])
    b.close()
print("BAD", bad)
