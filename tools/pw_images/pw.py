"""絵の ことば（146語）の 絵を 作る 手伝い（2026-12-08〜。毎晩 10枚ずつ）
  python3 tools/pw_images/pw.py next [10]        … まだの 絵の 番号・ことば・絵を 作る 指示文（1280 でなく 1024x1024 で 作る）
  python3 tools/pw_images/pw.py add 番号 画像     … 作った 絵を 入れる（白い 背景を すける ように し、512×512 の webp に して src/pw_images/ へ）
  python3 tools/pw_images/pw.py ng 番号 "メモ"    … ことわられた・うまく いかなかった（回数を 数え、次から 後回し）
  python3 tools/pw_images/pw.py en 番号 "英語"    … 絵の 説明（英語）を 書きかえる
  python3 tools/pw_images/pw.py status           … できた 数
  python3 tools/pw_images/pw.py live             … 全部 そろったら アプリで 使う（manifest の live を true に）"""
import json, sys, os, datetime
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
MAN = f"{HERE}/manifest.json"; OUT = f"{ROOT}/src/pw_images"
def load(): return json.load(open(MAN, encoding="utf-8"))
def save(m): json.dump(m, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def clean(src, dst):
    im = Image.open(src).convert("RGBA")
    W, H = im.size
    # 白い 背景を 角から 塗りつぶして すける ように（絵の 中の 白は 太い 線で 囲まれて いるので 残る）
    mark = (255, 0, 255, 255); rgb = im.copy()
    for xy in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (W // 2, H - 1), (0, H // 2), (W - 1, H // 2)]:
        p = rgb.getpixel(xy)
        if min(p[:3]) > 225: ImageDraw.floodfill(rgb, xy, mark, thresh=40)
    px, sp = im.load(), rgb.load()
    for y in range(H):
        for x in range(W):
            if sp[x, y] == mark: px[x, y] = (255, 255, 255, 0)
    box = im.getbbox() or (0, 0, W, H)
    im = im.crop(box); w, h = im.size; s = max(w, h); pad = int(s * 0.06)
    sq = Image.new("RGBA", (s + pad * 2, s + pad * 2), (255, 255, 255, 0)); sq.paste(im, ((s - w) // 2 + pad, (s - h) // 2 + pad), im)
    sq.resize((512, 512), Image.LANCZOS).save(dst, "WEBP", quality=86, method=6)
if __name__ == "__main__":
    m = load(); cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "next":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        for it in sorted([x for x in m["items"] if not x["done"]], key=lambda x: x.get("ng", 0))[:n]:
            print(json.dumps({"no": it["no"], "word": it["word"], "emo": it["emo"], "prompt": m["style"] + it["en"] + "."}, ensure_ascii=False))
    elif cmd == "add":
        no, src = int(sys.argv[2]), sys.argv[3]; it = m["items"][no]
        os.makedirs(OUT, exist_ok=True); clean(src, f"{OUT}/{it['file']}")
        it["done"] = datetime.date.today().isoformat(); save(m); print("入れました", no, it["word"], it["file"])
    elif cmd == "ng":
        it = m["items"][int(sys.argv[2])]; it["ng"] = it.get("ng", 0) + 1
        if len(sys.argv) > 3: it["ngnote"] = sys.argv[3]
        save(m); print("後回しに しました", it["no"], it["word"], it["ng"], "回目")
    elif cmd == "en":
        it = m["items"][int(sys.argv[2])]; it["en"] = sys.argv[3]; save(m); print("書きかえ", it["no"], it["word"], it["en"])
    elif cmd == "live":
        left = [x["word"] for x in m["items"] if not x["done"] or not os.path.exists(f"{OUT}/{x['file']}")]
        if left: print("まだ", len(left), left[:10]); sys.exit(1)
        m["live"] = True; save(m); print("アプリで 使う ように しました")
    else:
        d = [x for x in m["items"] if x["done"]]; print(f"できた {len(d)} / {len(m['items'])}　live={m['live']}")
        ng = [f"{x['no']} {x['word']}（{x['ng']}回）" for x in m["items"] if not x["done"] and x.get("ng")]
        if ng: print("ことわられた・後回し：", "、".join(ng))
