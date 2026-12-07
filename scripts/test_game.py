"""ことのはクエスト（ことばの RPG・game.html）の 通しテスト：はじめから → 6つの 場所を ぜんぶ クリア → エンディング。まちがい・負けても 宿屋に もどる・図鑑・記録・お店"""
import json, time
from playwright.sync_api import sync_playwright
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
SH = f"{ROOT}/test_shots"; _os.makedirs(SH, exist_ok=True)
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append("c:" + m.text) if m.type == "error" else None)
    pg.goto("http://localhost:8765/game.html"); pg.wait_for_timeout(800)
    pg.screenshot(path=f"{SH}/q_title.png")
    pg.click('[data-slot="1"]'); pg.wait_for_timeout(300)
    pg.click('[data-look="2"]'); pg.fill("#mName", "たろう"); pg.click('[data-diff="normal"]')
    pg.screenshot(path=f"{SH}/q_make.png")
    pg.click("#mGo"); pg.wait_for_timeout(400); pg.screenshot(path=f"{SH}/q_story.png"); pg.click("#storyGo"); pg.wait_for_timeout(400)
    pg.screenshot(path=f"{SH}/q_map.png")
    shots = set()
    def drive(ai, ni, mode="atk", wrong=False, maxsteps=400):
        cs, ca = pg.evaluate("[curScr, curArea]")
        if cs == "area" and ca != ai: pg.click("#areaBack"); pg.wait_for_timeout(150); cs = "map"
        if cs != "area": pg.click(f'[data-area="{ai}"]'); pg.wait_for_timeout(150)
        pg.click(f'[data-node="{ni}"]'); pg.wait_for_timeout(1000)
        for step in range(maxsteps):
            st = pg.evaluate("""() => ({ scr: curScr, msg: !document.getElementById('msg').hidden && !!msgWait, cmds: !document.getElementById('cmds').hidden, q: !document.getElementById('qbox').hidden && document.getElementById('qbox').innerHTML.length > 0,
               say: !!document.getElementById('sOk'), done: document.querySelectorAll('#qch .ch.ok, #qch .ch.reveal').length > 0 })""")
            if st["scr"] != "battle": return st["scr"]
            if st["msg"]: pg.evaluate("document.getElementById('msg').click()"); pg.wait_for_timeout(40); continue
            if st["cmds"]:
                if "cmd" not in shots: shots.add("cmd"); pg.screenshot(path=f"{SH}/q_battle_cmd.png")
                c = mode if mode != "mix" else ["atk", "spell", "atk"][step % 3]
                pg.click(f'[data-cmd="{c}"]'); pg.wait_for_timeout(80); continue
            if st["q"] and not st["done"]:
                if st["say"]:
                    if "say" not in shots: shots.add("say"); pg.click("#sHint"); pg.click("#sHint"); pg.wait_for_timeout(50); pg.screenshot(path=f"{SH}/q_say.png")
                    pg.click("#sOk"); pg.wait_for_timeout(500); continue
                kind = pg.evaluate("document.querySelector('#qbox .tag').innerText")
                if kind not in shots: shots.add(kind); pg.screenshot(path=f"{SH}/q_q_{len(shots)}.png")
                if wrong: pg.evaluate("() => { const bs = [...document.querySelectorAll('#qch .ch')].filter(x => !x._ok && !x.disabled); bs[0] && bs[0].click(); }"); pg.wait_for_timeout(60)
                pg.evaluate("() => { const b = [...document.querySelectorAll('#qch .ch')].find(x => x._ok); b && b.click(); }"); pg.wait_for_timeout(500); continue
            pg.wait_for_timeout(60)
        return "stuck"
    r = drive(0, 0); print("battle1 ->", r, pg.evaluate("[G.lv, G.exp, G.gold, G.hp, G.mp, JSON.stringify(G.clear)]"))
    r = drive(0, 1, "mix"); print("battle2 ->", r, pg.evaluate("[G.lv, G.exp, G.gold, G.hp, G.mp]"))
    r = drive(0, 2, "atk", wrong=True); print("battle3 wrong ->", r, pg.evaluate("[G.lv, G.hp, G.log.length]"))
    pg.screenshot(path=f"{SH}/q_area.png")
    # 負ける：HPを 1に
    pg.evaluate("G.hp = 1"); r = drive(0, 3, "atk", wrong=True); lose = pg.evaluate("[G.hp, maxHP()]"); print("lose ->", r, lose)
    # 自動セーブ：戦いの とちゅうで ページを 閉じて 開き直すと、同じ 相手・同じ のこり HP から
    # まちがえながら 戦う 3戦目は、ダメージの 運しだいで 負ける ことが ある。そのときは ボスへ 進めるように して つづける
    pg.evaluate("() => { const c = G.clear.shop = G.clear.shop || []; if (!c[2]) { c[0] = c[1] = c[2] = true; store.save(true); goArea(0); } }"); pg.wait_for_timeout(300)
    pg.click('[data-node="3"]'); pg.wait_for_timeout(1500)
    for k in range(40):
        if pg.evaluate("!document.getElementById('cmds').hidden"): break
        pg.evaluate("msgWait && document.getElementById('msg').click()"); pg.wait_for_timeout(80)
    pg.click('[data-cmd="atk"]'); pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = [...document.querySelectorAll('#qch .ch')].find(x => x._ok); b.click(); }"); pg.wait_for_timeout(800)
    for k in range(60):
        if pg.evaluate("!document.getElementById('cmds').hidden"): break
        pg.evaluate("msgWait && document.getElementById('msg').click()"); pg.wait_for_timeout(80)
    before = pg.evaluate("[B.E.name, B.E.hp, G.battle && G.battle.hp]")
    pg.reload(); pg.wait_for_timeout(800)
    slot = pg.inner_text('[data-slot="1"]')
    pg.click('[data-slot="1"]'); pg.wait_for_timeout(1500)
    after = pg.evaluate("[curScr, B.E.name, B.E.hp, document.getElementById('msgText').innerText]")
    resumed = (before, slot, after)
    print("resume", resumed)
    for k in range(60):
        if pg.evaluate("!document.getElementById('cmds').hidden"): break
        pg.evaluate("msgWait && document.getElementById('msg').click()"); pg.wait_for_timeout(80)
    pg.click('[data-cmd="run"]'); pg.wait_for_timeout(300)
    for k in range(30):
        if pg.evaluate("curScr") != "battle": break
        pg.evaluate("msgWait && document.getElementById('msg').click()"); pg.wait_for_timeout(80)
    pg.click("#inn"); pg.wait_for_timeout(200)
    r = drive(0, 3); print("boss ->", r, pg.evaluate("[G.lv, JSON.stringify(G.clear)]"))
    for ai in range(1, 6):
        for ni in range(4):
            if pg.evaluate("curScr") == "ending": break
            pg.evaluate("G.hp = maxHP(); G.mp = maxMP()")
            r = drive(ai, ni, "mix")
        print("area", ai, r, pg.evaluate("[G.lv, G.gold, G.exp, G.log.length]"))
    pg.wait_for_timeout(300); pg.screenshot(path=f"{SH}/q_end.png")
    print("ending:", pg.evaluate("curScr"), pg.evaluate("Object.keys(G.dex).length"))
    pg.click("#endGo"); pg.wait_for_timeout(200)
    for k in ["dex", "log", "status", "settings"]:
        pg.click(f'[data-go="{k}"]'); pg.wait_for_timeout(200); pg.screenshot(path=f"{SH}/q_{k}.png"); pg.click(f"#{k}Scr [data-back]" if k != "settings" else "#settingsScr [data-back]"); pg.wait_for_timeout(150)
    pg.click('[data-area="0"]'); pg.click("#shop"); pg.wait_for_timeout(200); pg.screenshot(path=f"{SH}/q_shop.png")
    BAD = []
    def check(name, ok, info=""):
        print(("OK  " if ok else "NG  ") + name, "" if ok else info)
        if not ok: BAD.append(name)
    end = pg.evaluate("[G.done, Object.keys(G.dex).length, G.log.length, G.lv]")
    check("さいごまで あそべる（エンディング・図鑑 40こ以上・レベル 5以上）", end[0] and end[1] >= 40 and end[3] >= 5, end)
    check("自動セーブ：戦いの とちゅうで 閉じても、同じ 相手・同じ のこり HP から つづく", resumed[0][1] == resumed[0][2] and resumed[2][0] == "battle" and resumed[2][1] == resumed[0][0] and resumed[2][2] == resumed[0][1] and "戦いの とちゅう" in resumed[1] and "つづきから" in resumed[2][3], resumed)
    slots = pg.evaluate("[1,2,3].map(i => !!localStorage.getItem('gg.kotonoha.quest.s' + i))")
    check("データ1に 保存（2・3は 空き）", slots == [True, False, False], slots)
    check("ページの エラーなし", not errs, errs[:8])
    print("BAD", BAD)
    b.close()
