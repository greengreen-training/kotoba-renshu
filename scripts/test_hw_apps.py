import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
import json
from playwright.sync_api import sync_playwright
B = "http://localhost:8766/"
CASES = [
 ("eawase", {"lv":"easy","type":"word","opts":5,"n":4}, "(() => { const qs = APP.make('easy','word'); return [qs.length, [...new Set(qs.map(q=>q.opts.length))]]; })()", [4,[5]]),
 ("eawase", {"lv":"normal","type":"shape","opts":2}, "(() => { const qs = APP.make('normal','shape'); return [qs.length, [...new Set(qs.map(q=>q.opts.length))]]; })()", [10,[2]]),
 ("eawase", {"lv":"hard","type":"color","opts":3}, "(() => { const qs = APP.make('hard','color'); return [qs.length, [...new Set(qs.map(q=>q.opts.length))]]; })()", [10,[3]]),
 ("oto2", {"lv":"easy","opts":4}, "(() => { const qs = APP.make('easy'); return [...new Set(qs.map(q=>q.opts.length))]; })()", [4]),
 ("gojuon", {"lv":"easy","opts":4}, "(() => { const qs = APP.make('easy'); return [...new Set(qs.map(q=>q.opts.length))]; })()", [4]),
 ("gojuon", {"lv":"hard","opts":2}, "(() => { const qs = APP.make('hard'); return [...new Set(qs.map(q=>q.opts.length))]; })()", [6]),
 ("narabe", {"lv":"hard","opts":0}, "(() => { const qs = APP.make('hard'); return qs.every(q => q.tiles.length === q.word.length); })()", True),
 ("narabe2", {"lv":"easy","opts":3}, "(() => { const qs = APP.make('easy'); return qs.every(q => q.tiles.length === [...q.word].length + 3); })()", True),
 ("nakama", {"lv":"normal","opts":5,"n":6,"topics":["fruit","veg"]}, "(() => { const qs = APP.make('normal'); return [qs.length, [...new Set(qs.map(q=>q.c))].sort(), [...new Set(qs.map(q=>q.cards.length))], [...new Set(qs.map(q=>q.cards.filter(c=>c.hit).length))]]; })()", [6,["fruit","veg"],[5],[3]]),
 ("nakama", {"lv":"hard","opts":4,"topics":["fruit"]}, "(() => { const qs = APP.make('hard'); return [...new Set(qs.map(q=>q.cards.length))]; })()", [4]),
 ("nakama", {"lv":"hard","opts":10}, "(() => { const qs = APP.make('hard'); return [...new Set(qs.map(q=>q.cards.length))]; })()", [10]),
 ("meishi", {"lv":"hard","opts":2}, "(() => [...new Set(APP.make('hard').map(q=>q.opts.length))])()", [2]),
 ("joshi", {"lv":"hard","opts":2}, "(() => [...new Set(APP.make('hard').map(q=>q.opts.length))])()", [2]),
 ("doushi", {"lv":"hard","opts":2,"n":6}, "(() => { const qs = APP.make('hard'); return [qs.length, [...new Set(qs.map(q=>q.opts.length))]]; })()", [6,[2]]),
 ("serifu", {"lv":"easy","opts":2,"topics":["タクシーで","スーパーで"]}, "(() => { const qs = APP.make('easy'); return [qs.map(q=>P(q.t)).sort(), [...new Set(qs.map(q=>q.opts.length))]]; })()", [["スーパーで","タクシーで"],[2]]),
 ("serifu2", {"lv":"hard","topics":["タクシーで"]}, "(() => APP.make('hard').map(q=>P(q.t)))()", ["タクシーで"]),
 ("bun", {"lv":"hard","topics":["家で","けさ"],"n":2}, "(() => APP.make('hard','place').map(q=>P(q.k)).sort())()", ["けさ","家で"]),   # 問題数2なら 両方
 ("bun", {"lv":"hard","topics":["家で","けさ"]}, "(() => { const a = APP.make('hard','place').map(q=>P(q.k)); return a.length === 1 && ['家で','けさ'].includes(a[0]); })()", True),   # ふだんは 1問（選んだ お題の 中から 1つ）
 ("bun", {"lv":"easy","n":2}, "(() => APP.make('easy','time').length)()", 2),
 ("bun", {"lv":"normal"}, "(() => APP.make('normal','place').length)()", 1),
]
def main():
    bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for app, fix, js, want in CASES:
            ctx = b.new_context(); errs = []
            ctx.add_init_script("window.GG_FIX = " + json.dumps(fix) + ";")
            pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(B + app + ".html"); pg.wait_for_timeout(400)
            got = None
            for _ in range(3):
                got = pg.evaluate(js)
                if got == want: break
            ok = got == want and not errs
            bad += not ok
            print("OK " if ok else "NG ", app, json.dumps(fix, ensure_ascii=False), "->", got, "" if ok else "want " + str(want), errs[:2])
            ctx.close()
        # 画面で確かめる練習
        def page(app, fix):
            ctx = b.new_context(); ctx.add_init_script("window.GG_FIX = " + json.dumps(fix) + ";")
            pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(B + app + ".html"); pg.wait_for_timeout(1200); return ctx, pg, errs
        ctx, pg, errs = page("goso", {"lv":"easy","type":"cat","topics":["cat:魚","cat:台所に ある もの","onset:か"],"n":2})
        r = pg.evaluate("[G && G.items.map(o=>P(o.w)), $('qno').textContent]")
        ok = r[0] is not None and len(r[0]) == 2 and set(r[0]) <= {"魚","台所に ある もの"} and r[1].endswith("/ 2") and not errs
        bad += not ok; print("OK " if ok else "NG ", "goso topics", r, errs[:2]); ctx.close()
        ctx, pg, errs = page("goso", {"lv":"normal","type":"onset","topics":["onset:ぬ"]})
        r = pg.evaluate("[G.items.map(o=>o.w), $('qno').textContent]")
        ok = r == [["ぬ"], "1 / 1"] and not errs; bad += not ok; print("OK " if ok else "NG ", "goso onset", r, errs[:2]); ctx.close()
        ctx, pg, errs = page("gojuonrec", {"lv":"","topics":["ka","pa"]})
        r = pg.evaluate("[[...document.querySelectorAll('#rows .rowbtn, #rowsD .rowbtn')].map(b=>b.dataset.row), document.getElementById('dakuBox').hidden, document.getElementById('dakuBtn').hidden]")
        ok = r == [["ka","pa"], False, True] and not errs; bad += not ok; print("OK " if ok else "NG ", "gojuonrec rows", r, errs[:2]); ctx.close()
        # 五十音：ランダム（1行・2行）と あかさたな・はまやらわ
        ctx, pg, errs = page("gojuonrec", None)
        h = pg.evaluate("({ rnd: [...document.querySelectorAll('#rndRows [data-rnd]')].map(b => b.dataset.rnd), dan: [...document.querySelectorAll('#rowsDan .rowbtn')].map(b => b.dataset.row), sei: document.querySelectorAll('#rows .rowbtn').length })")
        ok = h == {"rnd": ["1", "2"], "dan": ["dan1", "dan2"], "sei": 10} and not errs; bad += not ok; print("OK " if ok else "NG ", "gojuonrec home（ランダム・段）", h, errs[:2])
        pg.click('#rndRows [data-rnd="2"]'); pg.wait_for_timeout(200)
        t = pg.evaluate("({ lines: document.querySelectorAll('#kana .kana-line').length, ks: document.querySelectorAll('#kana span').length, name: document.getElementById('rName').textContent, rows: row(S.rowId).rows.map(r => r.id), next: document.getElementById('nextBtn').textContent, prevHidden: document.getElementById('prevBtn').hidden })")
        ok = t["lines"] == 2 and len(set(t["rows"])) == 2 and t["ks"] >= 6 and t["name"].startswith("ランダム 2行") and "べつの" in t["next"] and t["prevHidden"]; bad += not ok; print("OK " if ok else "NG ", "gojuonrec ランダム2行（ちがう 2行）", t)
        many = pg.evaluate("(() => { const s = new Set(); for (let i = 0; i < 60; i++) { const v = makeRandom(2); if (v.rows[0].id === v.rows[1].id) return -1; s.add(v.rows.map(r => r.id).join('+')); } return s.size; })()")
        ok = many > 10; bad += not ok; print("OK " if ok else "NG ", "gojuonrec ランダムは 毎回 ちがう 組み合わせ（となりで なくても）", many)
        pg.click('#nextBtn'); pg.wait_for_timeout(200)
        t2 = pg.evaluate("row(S.rowId).rows.map(r => r.id)")
        ok = len(t2) == 2 and t2 != t["rows"]; bad += not ok; print("OK " if ok else "NG ", "gojuonrec べつの 行で もう一度", [t["rows"], t2])
        pg.screenshot(path=f"{ROOT}/test_shots/gojuonrec_rnd2.png", full_page=True)
        pg.click('#toHome'); pg.wait_for_timeout(100); pg.click('#rndRows [data-rnd="1"]'); pg.wait_for_timeout(200)
        t3 = pg.evaluate("({ lines: document.querySelectorAll('#kana .kana-line').length, n: row(S.rowId).rows.length })")
        ok = t3 == {"lines": 1, "n": 1}; bad += not ok; print("OK " if ok else "NG ", "gojuonrec ランダム1行", t3)
        pg.click('#toHome'); pg.wait_for_timeout(100); pg.click('#rowsDan [data-row="dan1"]'); pg.wait_for_timeout(200)
        t4 = pg.evaluate("({ k: document.getElementById('kana').innerText.replace(/\\s/g, ''), next: document.getElementById('nextBtn').dataset.row })")
        ok = t4 == {"k": "あかさたな", "next": "dan2"}; bad += not ok; print("OK " if ok else "NG ", "gojuonrec あかさたな（次は はまやらわ）", t4)
        ctx.close()
        ctx, pg, errs = page("gojuonrec", {"lv":"","topics":["rnd2"]})
        r = pg.evaluate("({ rnd: [...document.querySelectorAll('#rndRows [data-rnd]')].map(b => b.dataset.rnd), rows: document.querySelectorAll('#rows .rowbtn').length })")
        ok = r == {"rnd": ["2"], "rows": 0} and not errs; bad += not ok; print("OK " if ok else "NG ", "gojuonrec 宿題で ランダム2行だけ", r, errs[:2]); ctx.close()
        ctx, pg, errs = page("aisatsu", {"lv":"","topics":["morning","meal"]})
        r = pg.evaluate("document.querySelectorAll('#stage-grid .stage-card').length")
        ok = r == 2 and not errs; bad += not ok; print("OK " if ok else "NG ", "aisatsu stages", r, errs[:2]); ctx.close()
        ctx, pg, errs = page("aisatsu", {})
        r = pg.evaluate("document.querySelectorAll('#stage-grid .stage-card').length")
        ok = r == 17 and not errs; bad += not ok; print("OK " if ok else "NG ", "aisatsu all", r, errs[:2]); ctx.close()
        for app in ["fusen", "setsumei"]:
            ctx, pg, errs = page(app, {"lv":"easy","opts":2,"n":4})
            pg.wait_for_timeout(1500)
            r = pg.evaluate("[document.querySelectorAll('#choices .choice, #choices button').length, document.getElementById('qno').textContent]")
            ok = r[0] == 2 and r[1].endswith('/4') and not errs; bad += not ok; print("OK " if ok else "NG ", app, r, errs[:2]); ctx.close()
        # 何も決めていないときは いつもどおり
        ctx, pg, errs = page("nakama", {})
        r = pg.evaluate("(() => { const qs = APP.make('easy'); return [qs.length, [...new Set(qs.map(q=>q.cards.length))]]; })()")
        ok = r == [10, [6]] and not errs; bad += not ok; print("OK " if ok else "NG ", "nakama default", r); ctx.close()
        b.close()
    print("BAD", bad)
main()
