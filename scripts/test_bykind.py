"""成績画面：練習の グラフ・問題別の 推移・音の 分析を 種類ごと・難しさごとに 分けて 見られる ことの テスト"""
import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
SHOTS = f"{ROOT}/test_shots"; _os.makedirs(SHOTS, exist_ok=True)
from playwright.sync_api import sync_playwright
BASE = "http://localhost:8770/"
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)
SETUP = """() => {
  const now = Date.now(), H = 3600000, mk = (h, app, type, level, sc, items) => ({ user: 'K1', at: new Date(now - h * H), app, type, level, score: sc, max: 4, sec: 60, items, marks: items.split('／').map(t => (t.match(/[〇△×]/) || [''])[0]).join('') });
  rows = [
    mk(90, '音を選ぶ練習', '1文字目', '簡単', 2, 'いぬ〇／ねこ×（えらんだ：た（1文字目は ね））／さる〇／かめ×（えらんだ：は（1文字目は か））'),
    mk(80, '音を選ぶ練習', '1文字目', '簡単', 3, 'いぬ〇／ねこ〇／さる〇／かめ×（えらんだ：は（1文字目は か））'),
    mk(70, '音を選ぶ練習', '1文字目', '難しい', 1, 'りんご×（えらんだ：い（1文字目は り））／くるま〇／とけい×（えらんだ：こ（1文字目は と））／めがね×（えらんだ：ね（1文字目は め））'),
    mk(60, '音を選ぶ練習', '全部', '簡単', 4, 'いぬ〇／ねこ〇／さる〇／かめ〇'),
    mk(50, '音を選ぶ練習', '1文字目', '簡単', 4, 'いぬ〇／ねこ〇／さる〇／かめ〇'),
    mk(40, '音を選ぶ練習', '1文字目', '簡単', 4, 'いぬ〇／ねこ〇／さる〇／かめ〇'),
    mk(30, '音を選ぶ練習', '1文字目', '難しい', 2, 'りんご〇／くるま〇／とけい×（えらんだ：こ（1文字目は と））／めがね×（えらんだ：ね（1文字目は め））'),
    mk(20, '音を選ぶ練習', '1文字目', '簡単', 4, 'いぬ〇／ねこ〇／さる〇／かめ〇'),
  ];
  $('range').value = '0'; selected = 'K1'; renderDetail();
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    errs = []
    pg = b.new_page(viewport={"width": 1200, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + "seiseki.html"); pg.wait_for_timeout(300); pg.click("#t-data")
    pg.evaluate(SETUP); pg.wait_for_timeout(200)
    hs = pg.evaluate("() => [...document.querySelectorAll('.prac h3')].map(h => h.firstChild.textContent + \' \' + (h.querySelector(\'.prac-ty\') || {}).innerText)")
    check("練習の かたまりは 種類ごと（1文字目 と 全部）", sorted(hs) == ["音を選ぶ練習 1文字目", "音を選ぶ練習 全部"], hs)
    lv = pg.evaluate("() => [...document.querySelectorAll('.prac')].find(p => p.innerText.includes('1文字目')).querySelector('.lv-t').innerText")
    check("難しさごとの まとめ（簡単 5回 平均85%・はじめ3回75%→さいご3回100%、難しい 2回）", "簡単\t5\t85%\t75% → 100%" in lv and "難しい\t2\t38%" in lv, lv)
    # 問題別：はじめは いちばん 新しい 組み合わせ（1文字目・簡単）だけ
    q = lambda: pg.evaluate("() => [...document.querySelectorAll('#qaBox .qa-t tbody th')].map(t => t.innerText)")
    cols = lambda: pg.locator("#qaBox th.qa-d").count()
    check("問題別：はじめは 1文字目・簡単 だけ（5回・難しいの 問題は 出ない）", cols() == 5 and "りんご" not in q() and "いぬ" in q() and pg.input_value("#qaTy") == "1文字目" and pg.input_value("#qaLv") == "簡単", [cols(), q()])
    pg.select_option("#qaLv", "難しい"); pg.wait_for_timeout(150)
    check("問題別：難しい に すると 難しいの 2回だけ", cols() == 2 and "りんご" in q() and "いぬ" not in q(), [cols(), q()])
    pg.select_option("#qaTy", "全部"); pg.wait_for_timeout(150)
    check("問題別：種類を 全部 に すると 全部の 1回（難しさは 選び直し）", cols() == 1 and pg.input_value("#qaLv") == "簡単", cols())
    pg.select_option("#qaTy", "*"); pg.wait_for_timeout(100); pg.select_option("#qaLv", "*"); pg.wait_for_timeout(150)
    check("問題別：混ぜて 見る も えらべて、注意が 出る", cols() == 8 and pg.locator("#qaBox .mix-warn").count() == 1, cols())
    # 音の分析
    check("音の分析：はじめは 練習・種類・難しさを しぼって いる", pg.input_value("#phSel") == "音を選ぶ練習" and pg.input_value("#phTy") == "1文字目" and pg.input_value("#phLv") == "簡単", [pg.input_value("#phSel")])
    n1 = pg.inner_text("#phBox .qa-ctl .note")
    pg.select_option("#phLv", "難しい"); pg.wait_for_timeout(150)
    n2 = pg.inner_text("#phBox .qa-ctl .note")
    check("音の分析：難しさを かえると 数が かわる（簡単 20問 → 難しい 8問）", "ことば 20問" in n1 and "ことば 8問" in n2, [n1, n2])
    pg.locator("#qaBox").scroll_into_view_if_needed(); pg.screenshot(path=f"{SHOTS}/bykind.png", full_page=True)
    check("エラーなし", not errs, errs)
    b.close()
print("全部 通りました" if not BAD else "NG: " + ", ".join(BAD))
raise SystemExit(1 if BAD else 0)
