"""毎日の「あたまの たいそう」セットを 作る。
   python3 gen/daily.py [日付 YYYY-MM-DD] [出力フォルダ]
   12種類を 4日で ひとまわり（1日 3種類 × やさしい・ふつう・むずかしい）。問題の あとに こたえ。
   はみ出しが あれば 種を かえて 作りなおす。"""
import sys, os, json, random, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import KINDS, KIND_NAME, render
from playwright.sync_api import sync_playwright
GROUPS = [["machigai", "meiro", "hanjie"], ["kakushie", "tentsunagi", "crossword"], ["sagashi", "oekaki", "angou"], ["kotobasagashi", "hanbun", "suiri"]]
def main():
    day = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
    out = sys.argv[2] if len(sys.argv) > 2 else "out_daily"
    os.makedirs(out + "/png", exist_ok=True)
    kinds = GROUPS[day.toordinal() % len(GROUPS)]
    tag = day.strftime("%Y%m%d")
    probs, anss, info = [], [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for ki, k in enumerate(kinds):
            for lv in (1, 2, 3):
                for t in range(4):
                    rng = random.Random(f"{tag}-{k}-{lv}-{t}")
                    no = f"{tag}-{ki + 1}-{lv}"
                    p, a, inf = KINDS[k](lv, rng, no)
                    over = render(p + a, f"{out}/_check.pdf", None, br)
                    if not over: break
                    print("はみ出し → 作りなおし", k, lv, over)
                probs += p; anss += a; info.append({"level": lv, **inf})
        name = f"あたまのたいそう_{day.isoformat()}"
        over = render(probs + anss, f"{out}/{name}.pdf", f"{out}/png/{name}", br)
        br.close()
    if os.path.exists(f"{out}/_check.pdf"): os.remove(f"{out}/_check.pdf")
    print(json.dumps({"pdf": f"{out}/{name}.pdf", "kinds": [KIND_NAME[k] for k in kinds], "pages": len(probs + anss), "problems": len(probs), "overflow": over, "info": info}, ensure_ascii=False))
if __name__ == "__main__":
    main()
