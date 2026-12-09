"""プリントを 組み立てて PDF に する。
   python3 gen/build.py 見本 出力フォルダ [種類...]"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puzzles2 import KINDS2, KIND_NAME2, CSS2 as CSS
from puzzles3 import KINDS3, KIND_NAME3
KINDS = {**KINDS2, **KINDS3}; KIND_NAME = {**KIND_NAME2, **KIND_NAME3}
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = "".join(f'<link rel="stylesheet" href="file://{ROOT}/node_modules/@fontsource/{f}">' for f in ["biz-udpgothic/400.css", "biz-udpgothic/700.css", "zen-maru-gothic/700.css"])

def html(pages):
    return f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>{"".join(pages)}</body></html>'

def render(pages, pdf, png_prefix=None, browser=None):
    hp = pdf[:-4] + ".html"
    open(hp, "w", encoding="utf-8").write(html(pages))
    own = browser is None
    if own:
        pw = sync_playwright().start(); browser = pw.chromium.launch()
    pg = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=1.3)
    pg.goto("file://" + hp); pg.wait_for_load_state("load"); pg.evaluate("document.fonts.ready.then(() => 1)"); pg.wait_for_timeout(300)
    over = pg.evaluate("""() => [...document.querySelectorAll('.page')].map((p, i) => { const b = p.querySelector('.body'); const r = b.getBoundingClientRect();
        const kids = [...b.children].map(c => c.getBoundingClientRect()); const ft = p.querySelector('.ft').getBoundingClientRect(); const pr = p.getBoundingClientRect();
        return { i, over: kids.some(k => k.bottom > r.bottom + 1 || k.top < r.top - 1 || k.right > pr.right - 20), ftOut: ft.bottom > pr.bottom }; }).filter(x => x.over || x.ftOut)""")
    pg.pdf(path=pdf, format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    if png_prefix:
        for i, el in enumerate(pg.query_selector_all(".page")):
            el.screenshot(path=f"{png_prefix}_{i + 1:02d}.png")
    pg.close()
    if own: browser.close(); pw.stop()
    os.remove(hp)
    return over

if __name__ == "__main__":
    tag, out = sys.argv[1], sys.argv[2]; kinds = sys.argv[3:] or list(KINDS)
    os.makedirs(out, exist_ok=True); os.makedirs(out + "/png", exist_ok=True)
    seed = int(os.environ.get("SEED", "20261208"))
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for k in kinds:
            ki = list(KINDS).index(k)
            probs, anss, info = [], [], []
            for lv in (1, 2, 3):
                rng = random.Random(f"{seed}-{k}-{lv}")
                no = f"{tag}-{ki + 1}-{lv}"
                p, a, inf = KINDS[k](lv, rng, no)
                probs += p; anss += a; info.append(inf)
            name = f"{ki + 1:02d}_{KIND_NAME[k]}"
            over = render(probs + anss, f"{out}/{name}.pdf", f"{out}/png/{name}", br)
            print(name, len(probs + anss), "ページ", "はみ出し:" + str(over) if over else "", json.dumps(info, ensure_ascii=False)[:300])
        br.close()
