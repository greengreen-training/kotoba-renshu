# ことのはクエスト（ことばの RPG）：newapps/game/quest.html に データ（quest_data.js）を 入れて、公開用フォルダに game.html として 置く
import os
ROOT = os.environ.get("KR_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = f"{ROOT}/newapps/game"
h = open(f"{G}/quest.html", encoding="utf-8").read()
d = open(f"{G}/quest_data.js", encoding="utf-8").read()
assert h.count("/*@@QUEST_DATA@@*/") == 1 and "</script" not in d.lower()
out = h.replace("/*@@QUEST_DATA@@*/", d)
# ホーム画面に 置いた ときの アイコン（主人公の ドット絵。quest_data.js の SPRITES.hero・HEROES[0] から 作る）
import re, base64, io
from PIL import Image
rows = re.search(r"hero: \[([\s\S]*?)\]", d).group(1)
grid = re.findall(r"'([.#a-z]{16})'", rows)
pal = {"#": "#111111", "h": "#3a2418", "s": "#f2c79a", "c": "#d23a3a", "b": "#3a3a5a", "y": "#ffd23f", "k": "#111111"}
im = Image.new("RGB", (180, 180), "#14183a"); px = im.load()
for y, row in enumerate(grid):
    for x, c in enumerate(row):
        if c == ".": continue
        col = tuple(int(pal[c][i:i + 2], 16) for i in (1, 3, 5))
        for dy in range(10):
            for dx in range(10): px[10 + x * 10 + dx, 12 + y * 10 + dy] = col
buf = io.BytesIO(); im.save(buf, "PNG"); icon = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
assert out.count("@@ICON@@") == 2
out = out.replace("@@ICON@@", icon)
os.makedirs(f"{ROOT}/work/deliver/netlify", exist_ok=True)
open(f"{ROOT}/work/deliver/netlify/game.html", "w", encoding="utf-8").write(out)
print("game", len(out.encode()))
