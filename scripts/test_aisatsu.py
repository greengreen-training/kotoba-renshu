"""挨拶語のトレーニングのテスト（2026-12-06〜：場面を 8 → 17 に ふやした）
   ・どの主人公でも、どの場面の どのコマでも、絵（images/ の絵）が 出る（電球マークや 描いた絵に ならない）
   ・準備中（draft: true）の 場面は ふだんは 出ない（localStorage の gg.aisatsu.draft = "1" のときだけ 出る）
   ・ふやした場面を 最後まで 進めると、練習した ことばが 成績として メニューに 渡る（2つの ことばの 場面も）"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
ARGS = ["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"]
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)
NEW = ["bedtime", "goodbye", "work", "reunion", "shop", "sorry", "offer", "thanks", "celebrate"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=ARGS); errs = []
    ctx = b.new_context(viewport={"width": 900, "height": 900})
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(800)
    pg.click('.app[data-app="aisatsu"]'); pg.wait_for_timeout(1200)
    f = [x for x in pg.frames if x != pg.main_frame][0]
    ids = f.evaluate("STAGES.map(s => s.id)")
    # 準備中（draft）の場面は ふだんは 出ない
    check("ふだんは 準備中の 場面を 出さない（8場面）", len(ids) == 8 and not any(x in ids for x in NEW), ids)
    check("ふだんの カードも 8", f.evaluate("document.querySelectorAll('#stage-grid .stage-card').length") == 8)
    # 確かめる しるしを つけて 開きなおす
    pg.evaluate("localStorage.setItem('gg.aisatsu.draft', '1')")
    pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(800)
    pg.click('.app[data-app="aisatsu"]'); pg.wait_for_timeout(1200)
    f = [x for x in pg.frames if x != pg.main_frame][0]
    ids = f.evaluate("STAGES.map(s => s.id)")
    check("場面は 17", len(ids) == 17 and all(x in ids for x in NEW), ids)
    check("場面えらびの カードも 17", f.evaluate("document.querySelectorAll('#stage-grid .stage-card').length") == 17)
    words = f.evaluate("STAGES.filter(s => %s.includes(s.id)).flatMap(s => s.steps.map(x => x.targetWord))" % NEW)
    check("ふやした ことば 10", words == ["おやすみなさい", "さようなら", "お疲れさまです", "お久しぶりです", "お元気ですか", "すみません", "ごめんなさい", "どうぞ", "ありがとうございます", "おめでとうございます"], words)
    # どの主人公・どのコマでも 絵が 読める
    for proto in ["hana", "male", "young_male", "young_female"]:
        got = f.evaluate("""async (proto) => {
          window.PROTAGONIST = proto; const out = [];
          const scenes = [...new Set(STAGES.flatMap(s => s.steps.flatMap(x => x.frames.map(fr => fr.scene))))];
          for (const sc of scenes) {
            renderScene(sc);
            const img = sceneContainer.querySelector('img');
            if (img) { if (!img.complete) await new Promise(r => { img.onload = r; img.addEventListener('error', r); setTimeout(r, 4000); }); await new Promise(r => setTimeout(r, 30)); }
            const im = sceneContainer.querySelector('img');
            out.push([sc, im ? (im.complete && im.naturalWidth > 0 ? im.getAttribute('src') : 'NG:' + im.getAttribute('src')) : (sceneContainer.querySelector('svg') ? 'svg' : 'none')]);
          }
          return out; }""", proto)
        bad = [x for x in got if not x[1].startswith("images/") and x != ["e1", "svg"]]   # e1（ごはんの場面）だけは もとから 描いた絵
        check(f"{proto}：全部の コマが 絵（{len(got)}場面）", not bad, bad)
        if proto == "hana": check("hana の 寝る前は 本人の 絵", dict(got)["b2"] == "images/hana_b2.webp", dict(got).get("b2"))
        if proto in ("male", "young_male"): check(f"{proto} の 寝る前は 本人の 絵", dict(got)["b2"] == f"images/{proto}_b2.webp", dict(got).get("b2"))
        if proto == "young_female": check("young_female の 寝る前は（絵が できるまで）共用の 絵", dict(got)["b2"] in ("images/hana_b1.webp", "images/young_female_b2.webp"), dict(got).get("b2"))
        check(f"{proto}：店員さんを 呼ぶ 絵は 本人の 絵", dict(got)["c2"] == f"images/{proto}_c2.webp", dict(got).get("c2"))
        check(f"{proto}：帰る 同僚・友だちとの 会話は 共用の 絵", dict(got)["w2"] == "images/hana_w2.webp" and dict(got)["r2"] == "images/hana_r2.webp", [dict(got).get("w2"), dict(got).get("r2")])
        if proto == "male": check("帰りの時間の 見送りは 主人公の 絵", dict(got)["t2"] == "images/male_t2.webp", dict(got).get("t2"))
    # ふやした 場面を 最後まで（2つの ことばの「久しぶりの再会」と「誕生日会」）
    f.evaluate("() => { window.__res = []; const o = window.parent.postMessage.bind(window.parent); window.parent.postMessage = (m, t) => { if (m && m.gg === 'result') window.__res.push(m); try { o(m, t); } catch (e) {} }; }")
    f.evaluate("selectProtagonist('young_female')"); pg.wait_for_timeout(400)
    for sid, nsteps in [("reunion", 2), ("celebrate", 1)]:
        idx = ids.index(sid)
        f.click(f".stage-card >> nth={idx}"); pg.wait_for_timeout(500)
        for st in range(nsteps):
            for i in range(6):
                if f.is_visible('#btn-next-frame'): f.click('#btn-next-frame'); pg.wait_for_timeout(250)
            f.wait_for_selector('#btn-finish', timeout=10000); pg.wait_for_timeout(900)
            if sid == "reunion" and st == 0: pg.screenshot(path=f"{SHOTS}/aisatsu_reunion.png")
            f.click('#btn-finish'); pg.wait_for_timeout(1200)
            f.wait_for_selector('#btn-next-or-end', timeout=8000); f.click('#btn-next-or-end'); pg.wait_for_timeout(700)
        pg.wait_for_timeout(600)
    res = f.evaluate("window.__res")
    got = [(r["typeName"], r["items"]) for r in res]
    check("成績：久しぶりの再会 は 2つの ことば", ("久しぶりの再会", ["お久しぶりです", "お元気ですか"]) in got, got)
    check("成績：誕生日会", ("誕生日会", ["おめでとうございます"]) in got, got)
    f.evaluate("() => { document.getElementById('game-screen').classList.add('hidden'); document.getElementById('stage-select-screen').classList.remove('hidden'); }")
    pg.screenshot(path=f"{SHOTS}/aisatsu_stages.png", full_page=True)
    check("エラーなし", not errs, errs[:3])
    b.close()
print("ぜんぶ OK" if not BAD else f"NG {len(BAD)}: {BAD}")
raise SystemExit(1 if BAD else 0)
