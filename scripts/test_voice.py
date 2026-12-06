import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import asyncio, json, urllib.parse, datetime
from playwright.async_api import async_playwright
DEP = "AKfycbTESTdeploymentid1234567890abcdef"
BASE = "http://localhost:8770/"
SHEET, MENUS, AUDS, FILES = [], {}, [], {}
FAIL = {"on": False}
OLDGAS = {"on": False}
ARGS=["--use-fake-ui-for-media-stream","--use-fake-device-for-media-stream","--autoplay-policy=no-user-gesture-required"]
now = lambda: datetime.datetime.now(datetime.UTC).isoformat()
async def gas(route):
    req = route.request
    if FAIL["on"]: return await route.abort()
    hdr = {"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}
    ok = lambda o: route.fulfill(status=200, headers=hdr, body=json.dumps(o))
    if req.method == "POST":
        body = json.loads(req.post_data or "{}")
        a = body.get("action")
        if a == "audio":
            m = MENUS.get(body["user"], {})
            if not m.get("voice"): return await ok({"ok": False, "error": "novoice", "uid": body["uid"]})
            if any(x["uid"] == body["uid"] for x in AUDS): return await ok({"ok": True, "uid": body["uid"], "dup": True})
            fid = "file%d" % (len(FILES) + 1); FILES[fid] = (body["mime"], body["data"])
            AUDS.append({"uid": body["uid"], "row": [now(), body["ts"], body["user"], body["appName"], body["label"], body["dur"], "rec_" + fid + ".webm", fid, body["uid"], ""], "size": len(body["data"])})
            return await ok({"ok": True, "uid": body["uid"]})
        if a == "settext":
            if body.get("key") != "testpass": return await ok({"ok": False, "error": "password"})
            if OLDGAS["on"]: return await ok({"ok": True, "saved": []})   # 前のスクリプト：知らない action は 成績として あつかう
            for x in AUDS:
                if x["row"][7] == body["id"]: x["row"][9] = body["text"]; return await ok({"ok": True, "text": True, "id": body["id"], "saved": body["text"]})
            return await ok({"ok": False, "error": "notfound"})
        if a == "setextra":
            if body.get("key") != "testpass": return await ok({"ok": False, "error": "password"})
            m = MENUS.setdefault(body["user"], {"items": [], "at": "", "voice": False}); m["extra"] = body.get("extra") or {}
            return await ok({"ok": True, "user": body["user"], "extra": m["extra"]})
        if a in ("setmenu", "setvoice"):
            if body.get("key") != "testpass": return await ok({"ok": False, "error": "password"})
            m = MENUS.setdefault(body["user"], {"items": [], "at": "", "voice": False})
            if a == "setvoice": m["voice"] = bool(body["voice"]); return await ok({"ok": True, "user": body["user"], "voice": m["voice"]})
            m["items"] = body["items"]; m["at"] = now(); return await ok({"ok": True, "user": body["user"], "items": body["items"]})
        saved = []
        for r in body.get("records", []):
            saved.append(r["uid"]); SHEET.append([now(), r["ts"], r["user"], r["appName"], r["typeName"], r["levelName"], r["score"], r["max"], r["marks"], r["items"], r["sec"], r["uid"]])
        return await ok({"ok": True, "saved": saved})
    q = urllib.parse.parse_qs(urllib.parse.urlparse(req.url).query)
    if "menu" in q:
        m = MENUS.get(q["menu"][0], {"items": [], "at": "", "voice": False})
        return await ok({"ok": True, "menu": True, "user": q["menu"][0], **m})
    if q.get("key", [""])[0] != "testpass": return await ok({"ok": False, "error": "password"})
    if "audio" in q:
        f = FILES.get(q["audio"][0])
        return await ok({"ok": True, "mime": f[0], "data": f[1]} if f else {"ok": False, "error": "notfound"})
    await ok({"ok": True, "rows": SHEET, "menus": MENUS, "audio": [x["row"] for x in AUDS], "audioFolder": "https://drive.google.com/drive/folders/test"})

def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=ARGS)
        errs = []
        st = await b.new_context(viewport={"width":1100,"height":900})
        await st.route("https://script.google.com/**", gas)
        sp = await st.new_page(); sp.on("pageerror", lambda e: errs.append("staff:"+str(e)))
        await sp.goto(BASE + "seiseki.html")
        await sp.evaluate(f"""() => {{ localStorage.setItem('gg.staff.url', JSON.stringify('https://script.google.com/macros/s/{DEP}/exec')); localStorage.setItem('gg.staff.key', JSON.stringify('testpass')); localStorage.setItem('gg.staff.names', JSON.stringify({{A01:'やまださん', B02:'すずきさん'}})); }}""")
        await sp.reload(); await sp.wait_for_timeout(800)
        await sp.click('#t-menu'); await sp.select_option('#mUser', 'A01'); await sp.wait_for_timeout(200)
        await sp.check('#mVoice'); await sp.wait_for_timeout(500)
        print("voice set:", await sp.inner_text('#mVoiceMsg'), MENUS)

        ph = await b.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, permissions=["microphone"])
        await ph.route("https://script.google.com/**", gas)
        pg = await ph.new_page(); pg.on("pageerror", lambda e: errs.append("phone:"+str(e)))
        await pg.goto(f"{BASE}?u=A01&s={DEP}"); await pg.wait_for_timeout(1200)
        print("notice gone (menu):", await pg.locator('#meVoice').count() == 0)
        # セリフをいいましょう
        await pg.click('.app[data-app="serifu2"]'); await pg.wait_for_timeout(700); f = pg.frames[1]
        print("notice gone (serifu2):", await f.locator('#voiceNote').count() == 0)
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await pg.wait_for_timeout(1300); await f.click('#recBtn'); await pg.wait_for_timeout(1500)
        print("after serifu2:", [(x["row"][3], x["row"][4], x["row"][5], x["size"]) for x in AUDS])
        await pg.click('#backBtn'); await pg.click('#leaveBtn'); await pg.wait_for_timeout(300)
        # 五十音
        await pg.click('.app[data-app="gojuonrec"]'); await pg.wait_for_timeout(700); f = pg.frames[1]
        print("gojuon note:", await f.inner_text('#storeNote'))
        await f.click('.rowbtn[data-row="sa"]'); await f.click('#recBtn'); await pg.wait_for_timeout(1200); await f.click('#recBtn'); await pg.wait_for_timeout(1800)
        print("after gojuonrec:", [(x["row"][3], x["row"][4]) for x in AUDS][-1])
        await pg.click('#backBtn'); await pg.wait_for_timeout(300)
        # 挨拶語
        await pg.click('.app[data-app="aisatsu"]'); await pg.wait_for_timeout(900); f = pg.frames[1]
        await f.click('.char-card >> nth=1'); await pg.wait_for_timeout(500); await f.click('.stage-card >> nth=1'); await pg.wait_for_timeout(600)
        for i in range(4):
            if await f.is_visible('#btn-next-frame'): await f.click('#btn-next-frame'); await pg.wait_for_timeout(300)
        await f.wait_for_selector('#btn-finish', timeout=8000); await pg.wait_for_timeout(1200)
        await f.click('#btn-finish'); await pg.wait_for_timeout(1800)
        print("after aisatsu:", [(x["row"][3], x["row"][4]) for x in AUDS][-1])
        await pg.click('#backBtn'); await pg.click('#leaveBtn') if await pg.is_visible('#leaveBtn') else None; await pg.wait_for_timeout(300)
        # 文をつくろう（普通：なにを → いつ）
        await pg.click('.app[data-app="bun"]'); await pg.wait_for_timeout(700); f = pg.frames[1]
        await f.click('.level[data-lv="normal"]'); await pg.wait_for_timeout(300)
        await f.click('#recBtn'); await pg.wait_for_timeout(1100); await f.click('#recBtn'); await pg.wait_for_timeout(1200)
        await f.click('#stepBtn'); await f.click('#recBtn'); await pg.wait_for_timeout(1100); await f.click('#recBtn'); await pg.wait_for_timeout(1200)
        print("after bun:", [x["row"][4] for x in AUDS][-2:])
        await pg.click('#backBtn'); await pg.click('#leaveBtn'); await pg.wait_for_timeout(300)
        # 語想起タイムアタック（1つ目のお題を早送り）
        await pg.click('.app[data-app="goso"]'); await pg.wait_for_timeout(700); f = pg.frames[1]
        await f.click('.level[data-lv="easy"]'); await f.click('#goBtn'); await pg.wait_for_timeout(3600)
        await f.evaluate("G.start -= 70000"); await pg.wait_for_timeout(1800)
        print("after goso:", [x["row"][4] for x in AUDS][-1], "| busy confirm:", await pg.evaluate("(() => { document.getElementById('backBtn').click(); return !document.getElementById('leaveScrim').hidden; })()"))
        await pg.click('#leaveBtn'); await pg.wait_for_timeout(300)
        # 電波なし → ためる → もどったら送る
        FAIL["on"] = True
        await pg.click('.app[data-app="serifu2"]'); await pg.wait_for_timeout(700); f = pg.frames[1]
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await pg.wait_for_timeout(1100); await f.click('#recBtn'); await pg.wait_for_timeout(1200)
        n0 = len(AUDS); q = await pg.evaluate("(async()=> (await (window.__ggAUD ? window.__ggAUD.list() : Promise.resolve(null))))()")
        print("offline: posted", n0 - 3, "queued(IndexedDB):", await pg.evaluate("""() => new Promise(r => { const q = indexedDB.open('gg-send'); q.onsuccess = () => { const g = q.result.transaction('audio').objectStore('audio').count(); g.onsuccess = () => r(g.result); }; })"""))
        FAIL["on"] = False; await pg.evaluate("window.dispatchEvent(new Event('online'))"); await pg.wait_for_timeout(2500)
        print("online again: posted", len(AUDS) - 3, "queued:", await pg.evaluate("""() => new Promise(r => { const q = indexedDB.open('gg-send'); q.onsuccess = () => { const g = q.result.transaction('audio').objectStore('audio').count(); g.onsuccess = () => r(g.result); }; })"""))
        await pg.click('#backBtn'); await pg.click('#leaveBtn'); await pg.wait_for_timeout(300)
        # 声を送らない人
        p2 = await ph.new_page(); p2.on("pageerror", lambda e: errs.append("phoneB:"+str(e)))
        await p2.goto(f"{BASE}?u=B02&s={DEP}"); await p2.wait_for_timeout(1000)

        await p2.click('.app[data-app="serifu2"]'); await p2.wait_for_timeout(700); f = p2.frames[1]

        n1 = len(AUDS)
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await p2.wait_for_timeout(1100); await f.click('#recBtn'); await p2.wait_for_timeout(1500)
        print("B02 posted audio:", len(AUDS) - n1)
        # 開いたあとで「声も送る」をオンにしても、開き直さずに届く（設定を読み直す）
        p3 = await ph.new_page(); p3.on("pageerror", lambda e: errs.append("phoneC:"+str(e)))
        await p3.goto(f"{BASE}?u=C03&s={DEP}"); await p3.wait_for_timeout(1000)
        await p3.click('.app[data-app="serifu2"]'); await p3.wait_for_timeout(700); f = p3.frames[1]
        MENUS.setdefault("C03", {"items": [], "at": "", "voice": False})["voice"] = True
        n2 = len(AUDS)
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await p3.wait_for_timeout(1100); await f.click('#recBtn'); await p3.wait_for_timeout(2500)
        print("C03 (turned on after opening) posted:", len(AUDS) - n2)
        # ---------- 届かなかった原因の直し（2026-11-30） ----------
        QN = """() => new Promise(r => { const q = indexedDB.open('gg-send'); q.onsuccess = () => { const g = q.result.transaction('audio').objectStore('audio').getAll(); g.onsuccess = () => r(g.result.map(x => ({ user: x.user, tries: x.tries || 0, blob: !!x.blob, b64: !!x.b64 }))); }; q.onerror = () => r(null); })"""
        # (1) 電波がなく 設定（声も送る）が まだ 読めない うちに 録音 → 捨てずに ためて、もどったら 届く
        MENUS.setdefault("D04", {"items": [], "at": "", "voice": False})["voice"] = True
        ph2 = await b.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, permissions=["microphone"])
        await ph2.route("https://script.google.com/**", gas)
        FAIL["on"] = True
        p4 = await ph2.new_page(); p4.on("pageerror", lambda e: errs.append("phoneD:"+str(e)))
        await p4.goto(f"{BASE}?u=D04&s={DEP}"); await p4.wait_for_timeout(1000)
        await p4.click('.app[data-app="serifu2"]'); await p4.wait_for_timeout(700); f = p4.frames[1]
        n3 = len(AUDS)
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await p4.wait_for_timeout(1100); await f.click('#recBtn'); await p4.wait_for_timeout(1500)
        q4 = await p4.evaluate(QN)
        check("設定が読めないうちの録音を ためる", q4 is not None and len([x for x in q4 if x["user"] == "D04"]) == 1, q4)
        await p4.click('#backBtn'); await p4.click('#leaveBtn') if await p4.is_visible('#leaveBtn') else None; await p4.wait_for_timeout(300)
        check("送れていない録音の数が 画面に出る", "録音が 1 つ まだ" in (await p4.inner_text('#me')).replace("ろくおん", "").replace("おく", ""), await p4.inner_text('#me'))
        FAIL["on"] = False; await p4.evaluate("window.dispatchEvent(new Event('online'))"); await p4.wait_for_timeout(2500)
        check("電波がもどったら 届く", len(AUDS) - n3 == 1 and AUDS[-1]["row"][2] == "D04" and len(await p4.evaluate(QN)) == 0, [len(AUDS) - n3, await p4.evaluate(QN)])
        check("届いたら 数の表示が消える", "まだ" not in (await p4.inner_text('#me')).split("記録")[-1] or "録音が" not in await p4.inner_text('#me'), await p4.inner_text('#me'))
        # (2) こわれた録音が 先に あっても、あとの 録音は 届く（こわれた分は のこす）
        await p4.evaluate("""() => new Promise(r => { const q = indexedDB.open('gg-send'); q.onsuccess = () => { const t = q.result.transaction('audio', 'readwrite');
          t.objectStore('audio').put({ uid: 'broken1', user: 'D04', ts: '2000-01-01T00:00:00Z', app: 'serifu2', appName: 'x', label: '', mime: 'audio/webm', dur: 1, blob: null });
          t.oncomplete = () => r(true); }; })""")
        await p4.click('.app[data-app="serifu2"]'); await p4.wait_for_timeout(700); f = p4.frames[1]
        n4 = len(AUDS)
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await p4.wait_for_timeout(1100); await f.click('#recBtn'); await p4.wait_for_timeout(2500)
        q5 = await p4.evaluate(QN)
        check("こわれた録音が あっても 次は届く", len(AUDS) - n4 == 1 and len(q5) == 1 and q5[0]["tries"] >= 1, [len(AUDS) - n4, q5])
        # (3) 「声も送る」でない人：送らずに 消える（受け取り先に 読み直して 決める）
        n5 = len(AUDS)
        p5 = await ph2.new_page(); p5.on("pageerror", lambda e: errs.append("phoneE:"+str(e)))
        await p5.goto(f"{BASE}?u=E05&s={DEP}"); await p5.wait_for_timeout(1000)
        await p5.click('.app[data-app="serifu2"]'); await p5.wait_for_timeout(700); f = p5.frames[1]
        await f.click('.level[data-lv="easy"]'); await f.click('#recBtn'); await p5.wait_for_timeout(1100); await f.click('#recBtn'); await p5.wait_for_timeout(2000)
        check("声を送らない人の録音は 送らずに消える", len(AUDS) == n5 and not [x for x in await p5.evaluate(QN) if x["user"] == "E05"], [len(AUDS) - n5])
        # 職員：聞く
        await sp.click('#t-data'); await sp.click('#reload'); await sp.wait_for_timeout(700)
        await sp.click('.user[data-u="A01"]'); await sp.wait_for_timeout(400)
        print("staff recs rows (expect 7):", await sp.locator('.recs tbody tr').count(), "| pills:", await sp.inner_text('.user[data-u="A01"] .meta >> nth=1'))
        await sp.locator('[data-aud]').first.click(); await sp.wait_for_timeout(400)
        print("play button:", await sp.locator('[data-aud]').first.inner_text())
        await sp.screenshot(path=f"{SHOTS}/st_recs.png", full_page=True)
        # ---------- 成績一覧：録音の 解析・保存・文字起こし（2026-11-30）----------
        await sp.wait_for_timeout(1500)
        ana = await sp.evaluate("""() => { const b = document.querySelector('[data-ana]'); return b ? { canvas: !!b.querySelector('canvas'), text: b.innerText } : null; }""")
        await sp.locator('[data-anarow]:not([hidden])').first.screenshot(path=f"{SHOTS}/st_recs_ana.png")
        check("再生すると 波形と 話している区間が 出る", ana and ana["canvas"] and "話している 時間" in ana["text"] and "ポーズ" in ana["text"], ana)
        # 解析の 数字：0.5〜1.0秒と 1.5〜2.0秒に 声（ほかは 無音）→ 話し始め 0.5秒・話している 1.0秒・ポーズ 1回 0.5秒
        A = await sp.evaluate("""() => { const sr = 16000, d = new Float32Array(sr * 3); for (let i = 0; i < d.length; i++) { const t = i / sr; d[i] = ((t >= .5 && t < 1) || (t >= 1.5 && t < 2)) ? .4 * Math.sin(2 * Math.PI * 220 * t) : (Math.random() - .5) * .002; }
          const A = analyzeVoice(d, sr); return { onset: A.onset, speech: A.speech, pauses: A.pauses, n: A.segs.length }; }""")
        check("解析の数字（話し始め・話している時間・ポーズ）", abs(A["onset"] - 0.5) < 0.05 and abs(A["speech"] - 1.0) < 0.12 and len(A["pauses"]) == 1 and abs(A["pauses"][0] - 0.5) < 0.08, A)
        # 声の 大きさ・高さ（選んだ 録音だけ）：押すまでは 計算しない → 押すと グラフ2つと 数字
        check("くわしい解析は 押すまで 出ない", await sp.locator('[data-detbox]:not([hidden])').count() == 0)
        await sp.locator('[data-det]').first.click(); await sp.wait_for_timeout(800)
        dt = await sp.locator('[data-detbox]:not([hidden])').first.inner_text()
        check("押した録音だけ 声の大きさ・高さが 出る", await sp.locator('[data-detbox]:not([hidden])').count() == 1 and await sp.locator('[data-detbox]:not([hidden]) canvas').count() == 3 and "Hz" in dt and "dB" in dt and "スペクトログラム" in dt, dt[:200])
        SP = await sp.evaluate("""() => { const sr = 16000, d = new Float32Array(sr); for (let i = 0; i < d.length; i++) d[i] = .5 * Math.sin(2 * Math.PI * 1000 * i / sr);
          const S = spectrogram(d, sr, 5000), f = Math.floor(S.n / 2); let best = 0; for (let k = 1; k < S.bins; k++) if (S.mag[f * S.bins + k] > S.mag[f * S.bins + best]) best = k;
          const cv = document.querySelector('[data-detbox]:not([hidden]) [data-curve="spec"]'), px = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; let dark = 0; for (let i = 0; i < px.length; i += 4) if (px[i] < 128) dark++;
          return { peakHz: best * S.fmax / S.bins, fmax: S.fmax, n: S.n, dark }; }""")
        check("スペクトログラム：1000Hz の 音が 1000Hz に 出る・絵が かける", abs(SP["peakHz"] - 1000) < 40 and 4900 <= SP["fmax"] <= 5100 and 90 <= SP["n"] <= 100 and SP["dark"] > 0, SP)
        await sp.locator('[data-detbox]:not([hidden])').first.screenshot(path=f"{SHOTS}/st_recs_detail.png")
        V = await sp.evaluate("""() => { const sr = 16000, d = new Float32Array(sr * 2), g = new Float32Array(sr * 2);
          for (let i = 0; i < d.length; i++) { const t = i / sr; d[i] = .5 * Math.sin(2 * Math.PI * 200 * t); }
          let ph = 0; for (let i = 0; i < g.length; i++) { const t = i / sr, f = 150 * Math.pow(2, t / 2); ph += 2 * Math.PI * f / sr; g[i] = .5 * Math.sin(ph); }   // 150→300Hz（1オクターブ＝12半音）
          const a = voiceDetail(d, sr, [[0, 2]]), b = voiceDetail(g, sr, [[0, 2]]);
          return { f0: a.pitch.mean, db: a.loud.mean, voiced: a.pitch.voiced, range: b.pitch.range, lo: b.pitch.lo, hi: b.pitch.hi }; }""")
        check("声の高さ・大きさの数字（200Hz・-9dB・150→300Hz の幅）", abs(V["f0"] - 200) < 3 and abs(V["db"] - (-9.03)) < 0.5 and V["voiced"] > 0.9 and 8 < V["range"] < 11 and 150 <= V["lo"] < 170 and 270 < V["hi"] <= 300, V)
        H = await sp.evaluate("""() => { const mk = (sr, f0) => { const d = new Float32Array(sr * 2); let ph = 0; for (let i = 0; i < d.length; i++) { ph += 2 * Math.PI * f0 / sr; let v = 0; for (let k = 1; k <= 25; k++) v += Math.sin(k * ph) / k; d[i] = .15 * v + (Math.random() - .5) * .01; } return d; };
          return [[48000, 120], [44100, 90], [48000, 230]].map(([sr, f]) => Math.round(voiceDetail(mk(sr, f), sr, [[0, 2]]).pitch.mean)); }""")
        check("人の声に近い音（倍音つき）でも 高さが正しい", H == [120, 90, 230], H)
        async with sp.expect_download() as dl:
            await sp.locator('[data-dl]').first.click()
        d = await dl.value
        check("録音を 保存（ダウンロード）できる", d.suggested_filename.startswith("rec_") and d.suggested_filename.endswith(".webm"), d.suggested_filename)
        await sp.evaluate("window.GG_ASR_MOCK = async (data, sr) => (sr === 16000 && data.length > 1000 ? '(音楽) こんにちは ご視聴ありがとうございました' : '')")
        await sp.locator('[data-asr]').first.click(); await sp.wait_for_timeout(2500)
        tv = await sp.locator('[data-txt]').first.input_value()
        check("文字にする（この端末の中で・決まり文句は 消す）", tv == "こんにちは", [tv, await sp.locator('[data-txmsg]').first.inner_text()])
        await sp.locator('[data-txt]').first.fill("こんにちは（ゆっくり）")
        await sp.locator('[data-txsave]').first.click(); await sp.wait_for_timeout(600)
        fid = await sp.locator('[data-txt]').first.get_attribute("data-txt")
        check("文字起こしを 保存（録音シートに）", "保存しました" in await sp.locator('[data-txmsg]').first.inner_text() and any(x["row"][7] == fid and x["row"][9] == "こんにちは（ゆっくり）" for x in AUDS))
        await sp.click('#reload'); await sp.wait_for_timeout(700); await sp.click('.user[data-u="A01"]'); await sp.wait_for_timeout(400)
        check("読みこみ直しても 文字起こしが 出る", await sp.locator(f'[data-txt="{fid}"]').input_value() == "こんにちは（ゆっくり）")
        await sp.evaluate("""() => { audios.push({ at: new Date(), user: 'A01', app: '声を出そう（発声）', label: 'のばす声（1問目）', dur: 3, name: 'h.webm', id: 'hsid', text: '' }); renderDetail(); }""")
        check("声を出そうの録音には 文字起こしの欄なし", await sp.locator('[data-txt="hsid"]').count() == 0 and await sp.locator('[data-aud="hsid"]').count() == 1 and await sp.locator('[data-txt]').count() >= 1)
        # ---------- 録音の 解析の 初期設定（設定タブ・_staff の 行に 保存）----------
        await sp.click('#t-setup'); await sp.wait_for_timeout(300)
        rows_ = await sp.locator('#recCfgBody tr').count()
        dflt = await sp.evaluate("() => ({ hsDetail: ['loud', 'pitch', 'spec'].every(k => document.querySelector(`[data-rc=\"hassei:${k}\"]`).checked), hsTx: document.querySelector('[data-rc=\"hassei:tx\"]').checked, sfTx: document.querySelector('[data-rc=\"serifu2:tx\"]').checked })")
        check("設定タブ：録音の解析の表（最初の設定）", rows_ == 12 and dflt == {"hsDetail": True, "hsTx": False, "sfTx": True}, [rows_, dflt])
        await sp.uncheck('[data-rc="serifu2:tx"]'); await sp.check('[data-rc="serifu2:pitch"]')
        await sp.click('#recCfgSave'); await sp.wait_for_timeout(600)
        check("設定を 保存（_staff の 行）", "保存しました" in await sp.inner_text('#recCfgMsg') and MENUS.get("_staff", {}).get("extra", {}).get("rserifu2") == ["wave", "pitch"], [await sp.inner_text('#recCfgMsg'), MENUS.get("_staff")])
        await sp.click('#t-data'); await sp.click('#reload'); await sp.wait_for_timeout(800)
        check("職員用の行は 利用者の一覧に 出ない", await sp.locator('.user[data-u="_staff"]').count() == 0 and "_staff" not in await sp.inner_text('#users'))
        await sp.click('.user[data-u="A01"]'); await sp.wait_for_timeout(400)
        sf = await sp.evaluate("() => { const r = audios.filter(a => a.user === 'A01' && a.app === 'セリフをいいましょう').map(a => a.id); return { n: r.length, tx: r.filter(id => document.querySelector(`[data-txt=\"${id}\"]`)).length, other: document.querySelectorAll('[data-txt]').length }; }")
        check("設定どおり：セリフの録音は 文字起こしの欄なし（ほかは あり）", sf["n"] >= 1 and sf["tx"] == 0 and sf["other"] >= 1, sf)
        sid = await sp.evaluate("() => audios.find(a => a.user === 'A01' && a.app === 'セリフをいいましょう').id")
        await sp.locator(f'[data-aud="{sid}"]').click(); await sp.wait_for_timeout(1500)
        check("設定どおり：再生すると ピッチだけ 開く（大きさ・スペクトログラムは 出さない）", await sp.locator(f'[data-detbox="{sid}"]:not([hidden])').count() == 1 and await sp.locator(f'[data-detbox="{sid}"] canvas').count() == 1 and await sp.locator(f'[data-detbox="{sid}"] [data-curve="f0"]').count() == 1)
        dtx = await sp.inner_text(f'[data-detbox="{sid}"]')
        check("ピッチの 所に 声の 質（ジッター・シマー・HNR・CPP）", all(k in dtx for k in ["ジッター", "シマー", "HNR", "CPP"]), dtx[:200])
        LG = await sp.evaluate("() => { const keep = menus._staff; menus._staff = { extra: { rhassei: ['wave', 'detail'], rserifu2: ['wave', 'detail', 'tx'] } }; const r = { hs: [...recCfg('声を出そう（発声）')].sort(), sf: [...recCfg('セリフをいいましょう')].sort() }; menus._staff = keep; return r; }")
        check("前の版の 設定（detail）も 読める", LG == {"hs": ["loud", "pitch", "spec", "wave"], "sf": ["loud", "pitch", "tx", "wave"]}, LG)
        await sp.locator(f'[data-aud="{sid}"]').click()
        OLDGAS["on"] = True
        await sp.locator('[data-txsave]').first.click(); await sp.wait_for_timeout(600)
        check("受け取りスクリプトが前のままなら 知らせる", "前のまま" in await sp.locator('[data-txmsg]').first.inner_text())
        OLDGAS["on"] = False
        await sp.set_viewport_size({"width": 390, "height": 900}); await sp.wait_for_timeout(300)
        await sp.locator('.recs').screenshot(path=f"{SHOTS}/st_recs_phone.png")
        await sp.set_viewport_size({"width": 1100, "height": 900}); await sp.locator('.recs').screenshot(path=f"{SHOTS}/st_recs_new.png")
        print("errors:", errs)
        await b.close()
asyncio.run(main())
