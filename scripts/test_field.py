"""ことのはクエスト：歩く マップの テスト（2026-12-07〜。松本さん「マップを 移動する ゾーンも」）
   ・6つの マップ：形が そろって いる・はじめの 場所から 町の 人・宝箱・看板・入り口・モンスターへ 行ける・ボスは 霧が 晴れるまで 行けない
   ・十字の ボタン・タッチで 歩く／ぶつかると 話す（おつかい・あいさつ）・宝箱・看板・宿屋・お店
   ・モンスターに ぶつかると 戦い → 勝つと マップに もどり、モンスターが いなくなる。3体 たおすと 霧が 晴れて ボスへ
   ・草むらの 出会い（たおしても クリアに 数えない）・負けると 宿屋の 前・とちゅうで 閉じても マップの 同じ 場所から"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
SH = f"{ROOT}/test_shots"; _os.makedirs(SH, exist_ok=True)
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
from playwright.sync_api import sync_playwright
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); errs = []
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append("c:" + m.text) if m.type == "error" else None)
    pg.goto("http://localhost:8765/game.html"); pg.wait_for_timeout(800)
    pg.click('[data-slot="1"]'); pg.wait_for_timeout(300); pg.fill("#mName", "はなこ"); pg.click("#mGo"); pg.wait_for_timeout(300); pg.click("#storyGo"); pg.wait_for_timeout(300)

    # ---------- 1. マップの 形（6つ）----------
    rep = pg.evaluate("""() => AREAS.map((A, ai) => {
      const F0 = FIELDS[A.id]; if (!F0) return [A.id, 'なし'];
      const m = F0.map, W = m[0].length, bad = [];
      if (m.some(r => r.length !== W)) bad.push('行の 長さ');
      for (const ch of 'hisagcdk012x') if (m.join('').split(ch).length !== 2) bad.push('1つ でない ' + ch);
      if (!F0.npc || !F0.npc.a || !F0.npc.g || !F0.greet || !F0.sign) bad.push('せりふ');
      /* 霧が あるとき・晴れたとき に 行ける ところ */
      G.clear = {}; goField(ai);
      const near = ch => { const [x, y] = fFind(ch); return fPath(x, y); };
      for (const ch of 'isagcdk012') if (near(ch) == null) bad.push('行けない ' + ch);
      if (near('x') != null) bad.push('霧が あるのに ボスへ 行ける');
      G.clear[A.id] = [true, true, true]; FS.layers = null;
      if (near('x') == null) bad.push('霧が 晴れても ボスへ 行けない');
      G.clear = {};
      return [A.id, bad.join('・') || 'OK'];
    })""")
    check("6つの マップ：形・せりふ・行ける ところ", all(r[1] == "OK" for r in rep), rep)
    pg.evaluate("G.clear = {}; G.fpos = {}; G.fdone = {}; goMap()"); pg.wait_for_timeout(200)

    # ---------- 2. 場所 → 歩いて 探検 ----------
    pg.click('[data-area="0"]'); pg.wait_for_timeout(300)
    pg.click("#walk"); pg.wait_for_timeout(700)
    pg.evaluate("window.__encRate = 0")   # 草むらの 出会いは 9. で だけ たしかめる（ほかの ところで たまたま 戦いに ならないように）
    st = pg.evaluate("[curScr, FS.x, FS.y, fFind('h')]")
    check("「歩いて 探検する」で マップへ（はじめの 場所）", st[0] == "fieldScr" and [st[1], st[2]] == st[3], st)
    pg.screenshot(path=f"{SH}/f_start.png")
    # 十字の ボタン（上）
    y0 = pg.evaluate("FS.y")
    btn = pg.locator('[data-d="0,-1"]'); bb = btn.bounding_box()
    pg.mouse.move(bb["x"] + 20, bb["y"] + 20); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up(); pg.wait_for_timeout(400)
    check("十字の ボタンで 1マス 上へ", pg.evaluate("FS.y") == y0 - 1, [y0, pg.evaluate("FS.y")])

    def tap(tx, ty):
        pg.evaluate("""([tx, ty]) => { const cv = document.getElementById('fcv'), r = cv.getBoundingClientRect();
          const cx = Math.max(0, Math.min(FS.W - VW, FS.rx - (VW - 1) / 2)), cy = Math.max(0, Math.min(FS.H - VH, FS.ry - (VH - 1) / 2));
          const x = r.left + (tx - cx + 0.5) / VW * r.width, y = r.top + (ty - cy + 0.5) / VH * r.height;
          cv.dispatchEvent(new PointerEvent('pointerdown', { clientX: x, clientY: y, bubbles: true })); }""", [tx, ty])
    def go_to(ch, maxwait=40):
        """ものの ところまで 歩く（画面に 入って いなければ、近くまで 先に 歩く）"""
        xy = pg.evaluate(f"fFind('{ch}')")
        for k in range(6):
            vis = pg.evaluate("""([tx, ty]) => { const cx = Math.max(0, Math.min(FS.W - VW, FS.rx - (VW - 1) / 2)), cy = Math.max(0, Math.min(FS.H - VH, FS.ry - (VH - 1) / 2)); return tx >= cx && tx < cx + VW && ty >= cy && ty < cy + VH; }""", xy)
            if vis: break
            pg.evaluate("""([tx, ty]) => { const p = fPath(tx, ty); FS.path = p.slice(0, Math.max(1, p.length - 3)); }""", xy)
            for i in range(60):
                if pg.evaluate("!FS.path.length && !FS.moving"): break
                pg.wait_for_timeout(60)
        tap(*xy)
        for i in range(maxwait):
            if pg.evaluate("FS.busy || curScr !== 'fieldScr'"): return True
            pg.wait_for_timeout(100)
        return False
    def talk(choose_ok=True, greet="ok", inn=0):
        """話の とちゅうの メッセージ・問題に こたえて、マップの 操作に もどるまで"""
        seen = set()
        for i in range(200):
            s = pg.evaluate("""() => ({ scr: curScr, msg: !document.getElementById('fMsg').hidden && !!fWait, ch: document.querySelectorAll('#fch .ch:not(:disabled)').length,
              g: !!document.getElementById('gOk') && !document.getElementById('fQ').hidden, a: !document.getElementById('fQ').hidden && !!document.querySelector('#fQ [data-a]'),
              ctl: !document.getElementById('fCtl').hidden, busy: FS.busy, tag: (document.querySelector('#fQ .tag') || {}).innerText || '' })""")
            if s["scr"] != "fieldScr": return s["scr"], seen
            if s["msg"]: pg.click("#fMsg"); pg.wait_for_timeout(60); continue
            if s["ch"]:
                seen.add(s["tag"])
                if not choose_ok: pg.evaluate("() => { const bs = [...document.querySelectorAll('#fch .ch')].filter(x => !x._ok && !x.disabled); bs[0].click(); }"); pg.wait_for_timeout(80)
                if choose_ok: pg.evaluate("() => { const b = [...document.querySelectorAll('#fch .ch')].find(x => x._ok); b.click(); }")
                pg.wait_for_timeout(700 if choose_ok else 300); continue
            if s["g"]: seen.add("あいさつ"); pg.click("#gOk" if greet == "ok" else "#gNg"); pg.wait_for_timeout(300); continue
            if s["a"]: pg.click(f'#fQ [data-a="{inn}"]'); pg.wait_for_timeout(200); continue
            if s["ctl"] and not s["busy"]: return "fieldScr", seen
            pg.wait_for_timeout(80)
        return "stuck", seen

    # ---------- 3. たからばこ（見て ことばを えらぶ）----------
    g0, h0 = pg.evaluate("[G.gold, G.herb]")
    ok = go_to("d"); r = talk()
    g1, h1 = pg.evaluate("[G.gold, G.herb]")
    check("たからばこ d：ことばの カギ → やくそう 2つ", ok and r[0] == "fieldScr" and "たからばこ" in r[1] and h1 == h0 + 2 and pg.evaluate("!!G.fdone['shop:d']"), [ok, r, h0, h1])
    ok = go_to("d"); r = talk()
    check("あけた たからばこは からっぽ", pg.evaluate("G.herb") == h1, pg.evaluate("G.herb"))

    # ---------- 4. あいさつの 人（声に 出す）----------
    ok = go_to("g"); pg.wait_for_timeout(300); pg.screenshot(path=f"{SH}/f_greet_line.png")
    for i in range(30):
        if pg.evaluate("!!document.getElementById('gOk') && !document.getElementById('fQ').hidden"): break
        pg.evaluate("fWait && document.getElementById('fMsg').click()"); pg.wait_for_timeout(80)
    pg.screenshot(path=f"{SH}/f_greet.png")
    r = talk()
    check("あいさつ：「おはようございます」を 言えた → やくそう・MP", r[0] == "fieldScr" and "あいさつ" in r[1] and pg.evaluate("G.herb") == h1 + 1 and pg.evaluate("G.log.some(x => x.k === 'greet' && x.w === 'おはようございます')"), [r, pg.evaluate("G.herb")])

    # ---------- 5. おつかいの 人（聞いて・見て 絵を えらぶ）----------
    g0 = pg.evaluate("G.gold")
    ok = go_to("a")
    for i in range(30):
        if pg.evaluate("document.querySelectorAll('#fch .ch').length"): break
        pg.evaluate("fWait && document.getElementById('fMsg').click()"); pg.wait_for_timeout(80)
    pg.screenshot(path=f"{SH}/f_npc.png")
    r = talk()
    check("おつかい：さがして いる ものの 絵 → 20ゴールド", r[0] == "fieldScr" and "おつかい" in r[1] and pg.evaluate("G.gold") == g0 + 20 and pg.evaluate("G.log.some(x => x.k === 'npc')"), [r, g0, pg.evaluate("G.gold")])

    # ---------- 6. 看板・宿屋・お店 ----------
    ok = go_to("k"); r = talk()
    check("看板を 読む", ok and r[0] == "fieldScr", r)
    pg.evaluate("G.hp = 5")
    ok = go_to("i"); r = talk(inn=0)
    check("宿屋：休むと HP 回復", r[0] == "fieldScr" and pg.evaluate("G.hp === maxHP()"), pg.evaluate("[G.hp, maxHP()]"))
    pos = pg.evaluate("[FS.x, FS.y]")
    ok = go_to("s"); pg.wait_for_timeout(300)
    check("お店の 入り口 → お店", pg.evaluate("curScr") == "shopScr", pg.evaluate("curScr"))
    pg.click("#shopScr [data-back]"); pg.wait_for_timeout(500)
    check("お店から もどると マップの 同じ 場所", pg.evaluate("[curScr, FS.x, FS.y]") == ["fieldScr"] + pg.evaluate("G.fpos.shop"), pg.evaluate("[curScr, FS.x, FS.y]"))

    # ---------- 7. 霧の かべ ----------
    pg.evaluate("() => { const [x, y] = fFind('k'); FS.x = x - 1; FS.y = y; FS.rx = FS.x; FS.ry = FS.y; }")
    pg.evaluate("() => { FS.path = fPath(5, 4) || []; }"); pg.wait_for_timeout(800)
    pg.evaluate("fTry(0, -1)"); pg.wait_for_timeout(300); pg.click("#fMsg"); pg.wait_for_timeout(200)   # 1回 おすと 文が ぜんぶ 出る
    txt = pg.evaluate("document.getElementById('fText').innerText")
    check("霧の かべ：のこりの モンスターの 数が 出る", "あと 3体" in txt.replace("\n", ""), txt)
    talk()

    # ---------- 8. モンスターと 戦う（マップから）→ マップに もどる ----------
    def drive_battle(wrong=False, run=False):
        for step in range(500):
            s = pg.evaluate("""() => ({ scr: curScr, msg: !document.getElementById('msg').hidden && !!msgWait, cmds: !document.getElementById('cmds').hidden,
              q: !document.getElementById('qbox').hidden && document.querySelectorAll('#qch .ch:not(:disabled)').length > 0, say: !!document.getElementById('sOk') && !document.getElementById('qbox').hidden })""")
            if s["scr"] != "battle": return s["scr"]
            if s["msg"]: pg.evaluate("document.getElementById('msg').click()"); pg.wait_for_timeout(40); continue
            if s["cmds"]: pg.click('[data-cmd="run"]' if run else '[data-cmd="atk"]'); pg.wait_for_timeout(80); continue
            if s["say"]: pg.click("#sOk"); pg.wait_for_timeout(400); continue
            if s["q"]:
                if wrong: pg.evaluate("() => { const bs = [...document.querySelectorAll('#qch .ch')].filter(x => !x._ok && !x.disabled); bs[0] && bs[0].click(); }"); pg.wait_for_timeout(80)
                else: pg.evaluate("() => { const b = [...document.querySelectorAll('#qch .ch')].find(x => x._ok); b && b.click(); }"); pg.wait_for_timeout(500)
                continue
            pg.wait_for_timeout(60)
        return "stuck"
    ok = go_to("0"); pg.wait_for_timeout(1200)
    check("モンスターに ぶつかると 戦い", pg.evaluate("curScr") == "battle" and pg.evaluate("B.from") == "field" and not pg.evaluate("B.wild"), pg.evaluate("[curScr, B && B.from]"))
    r = drive_battle(); pg.wait_for_timeout(600)
    st = pg.evaluate("[curScr, !!(G.clear.shop || [])[0], fEnt(...fFind('0')), FS.busy]")
    check("勝つと マップに もどり、モンスターが いなくなる", st[0] == "fieldScr" and st[1] and st[2] == "" and not st[3], st)
    pg.screenshot(path=f"{SH}/f_after.png")

    # ---------- 9. 草むらの 出会い（クリアに 数えない）→ にげる ----------
    pg.evaluate("window.__encRate = 1; FS.calm = 0")
    gx = pg.evaluate("() => { for (let y = FS.H - 1; y >= 0; y--) for (let x = 0; x < FS.W; x++) if (FS.m[y][x] === ',' && fPath(x, y)) return [x, y]; }")
    pg.evaluate("([x, y]) => { FS.path = fPath(x, y); }", gx)
    for i in range(80):
        if pg.evaluate("curScr") == "battle": break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(1000)
    wild = pg.evaluate("[curScr, B && B.wild, B && B.from]")
    pg.evaluate("window.__encRate = 0")
    r = drive_battle(run=True); pg.wait_for_timeout(600)
    check("草むらで 出会う（にげると マップへ。クリアは かわらない）", wild == ["battle", True, "field"] and pg.evaluate("curScr") == "fieldScr" and pg.evaluate("JSON.stringify(G.clear.shop)") == "[true]", [wild, pg.evaluate("[curScr, JSON.stringify(G.clear.shop)]")])

    # ---------- 10. 負けると 宿屋の 前 ----------
    pg.evaluate("G.hp = 1")
    ok = go_to("1"); pg.wait_for_timeout(1200)
    r = drive_battle(wrong=True); pg.wait_for_timeout(600)
    ix, iy = pg.evaluate("fFind('i')")
    st = pg.evaluate("[curScr, FS.x, FS.y, G.hp === maxHP()]")
    check("負けると 宿屋の 前に もどる（HP 回復）", st == ["fieldScr", ix, iy + 1, True], [st, ix, iy])

    # ---------- 11. 3体 たおすと 霧が 晴れて ボスへ ----------
    for ch in ["1", "2"]:
        pg.evaluate("G.hp = maxHP(); G.mp = maxMP()")
        ok = go_to(ch); pg.wait_for_timeout(1200); r = drive_battle(); pg.wait_for_timeout(900)
    st = pg.evaluate("[curScr, fogOpen(), !!G.fdone['shop:fog'], fPath(...fFind('x')) != null]")
    check("3体 たおすと 霧が 晴れる（ボスへの 道）", st == ["fieldScr", True, True, True], st)
    pg.wait_for_timeout(800); pg.screenshot(path=f"{SH}/f_fog_open.png")

    # ---------- 12. とちゅうで 閉じても マップの 同じ 場所から ----------
    pg.evaluate("() => { FS.path = fPath(6, 6) || []; }"); pg.wait_for_timeout(2500)
    before = pg.evaluate("[FS.x, FS.y]")
    pg.reload(); pg.wait_for_timeout(800)
    slot = pg.inner_text('[data-slot="1"]')
    pg.click('[data-slot="1"]'); pg.wait_for_timeout(800)
    after = pg.evaluate("[curScr, FS.id, FS.x, FS.y]")
    check("とちゅうで 閉じても、マップの 同じ 場所から（タイトルに「探検中」）", "探検中" in slot and after == ["fieldScr", "shop"] + before, [slot, before, after])

    # ---------- 13. ボスを たおすと つぎの 場所へ ----------
    pg.evaluate("G.hp = maxHP(); G.mp = maxMP(); G.lv = 6")
    ok = go_to("x"); pg.wait_for_timeout(1200)
    r = drive_battle(); pg.wait_for_timeout(600)
    check("ボスを たおすと 地図へ（駅前が ひらく）", pg.evaluate("[curScr, !!(G.clear.shop || [])[3], areaOpen(1)]") == ["map", True, True], pg.evaluate("[curScr, JSON.stringify(G.clear)]"))

    # ---------- 14. ほかの マップも 開ける・きろく・せってい ----------
    for ai in range(1, 6):
        pg.evaluate(f"goField({ai})"); pg.wait_for_timeout(350)
    pg.screenshot(path=f"{SH}/f_castle.png")
    pg.evaluate("leaveField(); goMap()"); pg.wait_for_timeout(200)
    pg.click('[data-go="log"]'); pg.wait_for_timeout(200)
    lg = pg.inner_text("#logBody")
    check("きろくに おつかい・たからばこ・あいさつ", all(k in lg for k in ["おつかい", "たからばこ", "あいさつ"]), lg[:200])
    pg.click("#logScr [data-back]"); pg.wait_for_timeout(150)
    pg.click('[data-go="settings"]'); pg.wait_for_timeout(200)
    pg.click('[data-opt="enc"][data-v="off"]'); pg.wait_for_timeout(100)
    check("せってい：草むらの 出会いを 出さない", pg.evaluate("G.opt.enc === 'off' && encRate() === 0"))
    check("ページの エラーなし", not errs, errs[:6])
    b.close()
print("BAD", BAD)
raise SystemExit(1 if BAD else 0)
