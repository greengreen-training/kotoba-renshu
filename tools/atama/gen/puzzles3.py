"""あたまの たいそう：海外の 訓練プリントを 日本語に した 6種類（2026-12-09 追加）
   かくし絵・お絵かきロジック・ひらがなクロスワード・判じ絵・推理パズル・はんぶん写し
   どれも ひとりで 最後まで でき、答えを わくに 書く。答えは プログラムで 確かめる（ロジック・推理は 答えが 一つに 決まるか 調べる）。"""
import math, random, re, itertools
from icons import S, OR, RD, YE, GR, PK, BL, icon, svg_icon, ICONS, NAMES, KANA_ALL
from sheets import page, rb, plain, svg, RED
from scenes import SCENES
from puzzles2 import voice, kboxes, SHAPES, HIRA

# =============== かくし絵（注意・見る力・ことば） ===============
def _lineart(svgtxt, sw=2.4):
    t = re.sub(r'fill="#(?!2B3A55)[0-9A-Fa-f]{6}"', 'fill="#FFFFFF"', svgtxt)
    t = re.sub(r'stroke="#(?!2B3A55)[0-9A-Fa-f]{6}"', 'stroke="#8A93A3"', t)
    return t.replace('stroke-width="4"', f'stroke-width="{sw}"').replace('stroke-width="5"', f'stroke-width="{sw * 1.2:.1f}"')
def _hidden_icon(name, x, y, size, rot, color=S, sw=2.2):
    k = size / 100
    body = ICONS[name]()
    body = re.sub(r'fill="#(?!2B3A55)[0-9A-Fa-f]{6}"', 'fill="none"', body)
    body = re.sub(r'stroke="#[0-9A-Fa-f]{6}"', f'stroke="{color}"', body).replace('fill="#2B3A55"', f'fill="{color}"')
    body = re.sub(r'stroke-width="[0-9.]+"', f'stroke-width="{sw / k:.2f}"', body)
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f} {size / 2:.1f} {size / 2:.1f}) scale({k:.3f})">{body}</g>'
HIDE = ["mikan", "ringo", "banana", "sakana", "tamago", "suzu", "koma", "tako", "tebukuro", "budou", "nasu", "onigiri", "negi", "te", "me", "ha", "ki", "ume", "tomato", "daruma"]
def kakushie(lv, rng, no):
    scene = rng.choice(list(SCENES)); sname, fn, _ = SCENES[scene]
    n, size, rmax = {1: (5, 72, 12), 2: (8, 54, 70), 3: (10, 44, 180)}[lv]
    objs = rng.sample(HIDE, n)
    pos = []
    for o in objs:
        for _ in range(500):
            x, y = rng.uniform(14, 600 - size - 14), rng.uniform(14, 380 - size - 14)
            if all(math.hypot(x - px, y - py) > size * 1.05 for px, py, _o, _r in pos): break
        pos.append((x, y, o, rng.uniform(-rmax, rmax)))
    base = _lineart(fn({}, f"{no}k"))
    hid = "".join(_hidden_icon(o, x, y, size, r) for x, y, o, r in pos)
    ans = "".join(_hidden_icon(o, x, y, size, r, RED, 3.2) + f'<circle cx="{x + size / 2:.1f}" cy="{y + size / 2:.1f}" r="{size * .62:.1f}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="6 4"/>' for x, y, o, r in pos)
    def pic(show):
        return svg(600, 380, base + hid + (ans if show else ""), 186, fit=True)
    if lv == 1:
        inst = f"えの 中[なか]に、下[した]の {n}こが かくれて います。見[み]つけたら 〇で かこみ、なまえを わくに 書[か]きましょう。"
        def lst(show):
            return '<div style="display:flex;gap:5mm;justify-content:center;flex-wrap:wrap">' + "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:1mm">{svg_icon(o, 14)}{kboxes(KANA_ALL[o], show, 9)}</div>' for o in objs) + '</div>'
    elif lv == 2:
        inst = f"えの 中[なか]に、下[した]の ことばの ものが {n}こ かくれて います。見[み]つけたら 〇で かこみ、□に ✓を つけましょう。"
        def lst(show):
            return '<div class="wl">' + "".join(f'<span><span class="ck" style="width:4.5mm;height:4.5mm;margin:0;{"background:" + RED if show else ""}"></span>{rb(NAMES[o])}</span>' for o in objs) + '</div>'
    else:
        inst = f"えの 中[なか]に、ものが <b style='color:{RED}'>{n}こ</b> かくれて います（さかさまの ものも）。見[み]つけた ものの なまえを 書[か]きましょう。"
        def lst(show):
            cells = "".join(f'<div style="display:flex;align-items:center;gap:1.5mm;font-size:12pt"><b>{i + 1}</b><div style="width:30mm;height:9mm;border-bottom:.5mm solid #2B3A55;color:{RED};font-size:15pt;font-weight:700">{plain(NAMES[o]) if show else ""}</div></div>' for i, o in enumerate(objs))
            return f'<div style="display:grid;grid-template-columns:repeat(5,auto);gap:1.5mm 4mm;justify-content:center">{cells}</div>'
    def body(show):
        return pic(show) + lst(show) + ("" if show else voice("見[み]つけた ものの なまえを 声[こえ]に 出[だ]して 言[い]いましょう", 0))
    sub = f"「{sname}」に かくれて いるのは？"
    return ([page("注意・見る力", "かくし絵[え]", sub, lv, inst, body(False), no)], [page("注意・見る力", "かくし絵[え]", sub, lv, "", body(True), no, answer=True)],
            {"kind": "kakushie", "scene": scene, "objs": objs})

# =============== お絵かきロジック（ノノグラム）（推理・見る力） ===============
def _runs(line):
    r, c = [], 0
    for v in line:
        if v: c += 1
        elif c: r.append(c); c = 0
    if c: r.append(c)
    return r or [0]
def _line_solve(clue, known, n):
    """known: list of None/0/1 → 当てはまる 並べ方 すべての 共通部分"""
    clue = [c for c in clue if c]
    res = None
    def rec(i, pos, cur):
        nonlocal res
        if i == len(clue):
            full = cur + [0] * (n - len(cur))
            if any(k is not None and k != v for k, v in zip(known, full)): return
            res = full[:] if res is None else [a if a == b else None for a, b in zip(res, full)]
            return
        rest = sum(clue[i + 1:]) + len(clue) - i - 1
        for st in range(pos, n - rest - clue[i] + 1):
            seg = [0] * (st - pos) + [1] * clue[i] + ([0] if i < len(clue) - 1 else [])
            new = cur + seg
            if any(k is not None and k != v for k, v in zip(known[:len(new)], new)): continue
            rec(i + 1, len(new), new)
    rec(0, 0, [])
    return res
def nono_unique(bm):
    H, W = len(bm), len(bm[0])
    rows = [_runs(r) for r in bm]; cols = [_runs([bm[y][x] for y in range(H)]) for x in range(W)]
    g = [[None] * W for _ in range(H)]
    ch = True
    while ch:
        ch = False
        for y in range(H):
            r = _line_solve(rows[y], g[y], W)
            if r is None: return False
            for x in range(W):
                if g[y][x] is None and r[x] is not None: g[y][x] = r[x]; ch = True
        for x in range(W):
            col = [g[y][x] for y in range(H)]
            r = _line_solve(cols[x], col, H)
            if r is None: return False
            for y in range(H):
                if g[y][x] is None and r[y] is not None: g[y][x] = r[y]; ch = True
    return all(v is not None for row in g for v in row)
def _raster(poly, N, pad=0.06, off=(0, 0), sc=1.0):
    from PIL import Image, ImageDraw
    R = 400
    im = Image.new("L", (R, R), 0); d = ImageDraw.Draw(im)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    mn, mx = min(min(xs), min(ys)), max(max(xs), max(ys))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys)) / sc
    pts = [((x - cx) / span * (1 - 2 * pad) * R + R / 2 + off[0] * R / N, (y - cy) / span * (1 - 2 * pad) * R + R / 2 + off[1] * R / N) for x, y in poly]
    d.polygon(pts, fill=255)
    small = im.resize((N, N), Image.BOX)
    return [[1 if small.getpixel((x, y)) >= 118 else 0 for x in range(N)] for y in range(N)]
NONO_SMALL = {"ハート": [".#.#.", "#####", "#####", ".###.", "..#.."], "き": ["..#..", ".###.", "#####", "..#..", "..#.."],
              "いえ": ["..#..", ".###.", "#####", ".#.#.", ".###."], "やじるし": ["..#..", ".###.", "#.#.#", "..#..", "..#.."]}
NONO10 = {"ねこ": ["##......##", "###....###", "##########", "##########", "#..####..#", "##########", "####..####", "###.##.###", ".########.", "..######.."],
          "いえ": ["....##....", "...####...", "..######..", ".########.", "##########", ".##.##.##.", ".##.##.##.", ".########.", ".###..###.", ".###..###."],
          "かさ": ["....##....", "..######..", ".########.", "##########", "##########", "....#.....", "....#.....", "....#.....", "..#.#.....", "...#......"],
          "ゆきだるま": ["...####...", "..#.##.#..", "..######..", "...####...", "..######..", ".########.", "####..####", "##########", "####..####", ".########."]}
NONO15 = {"だるま": [".....#####.....", "...#########...", "..###########..", ".####.....####.", ".###.......###.", "###..#...#..###", "###.........###", "###..#####..###", "####.......####", "#####.....#####", "###############", "######...######", ".#############.", "..###########..", "....#######...."],
          "ふじさん": ["............##.", "......###...##.", ".....#####.....", "....#.#.#.#....", "...#########...", "...#########...", "..###########..", "..###########..", ".#############.", ".#############.", "###############", "###############", "...............", "##..##..##..##.", "..............."],
          "グリーングリーン": [".....##.##.....", "......###......", ".......#.......", "......###......", ".....#####.....", "....#######....", "...#########...", "..###########..", ".#############.", "..###########..", "..#..#####..#..", "..#..#####..#..", "..####...####..", "..####...####..", "..####...####.."]}
def nono_bitmap(lv, rng):
    if lv > 1:
        d = NONO10 if lv == 2 else NONO15
        name = rng.choice(list(d)); bm = [[1 if c == "#" else 0 for c in r] for r in d[name]]
        assert nono_unique(bm), name
        return name, bm
    if lv == 1:
        name = rng.choice(list(NONO_SMALL)); bm = [[1 if c == "#" else 0 for c in r] for r in NONO_SMALL[name]]
        return name, bm
    N = 10 if lv == 2 else 15
    names = list(SHAPES); rng.shuffle(names)
    for name in names:
        poly = SHAPES[name][0]
        for _ in range(40):
            bm = _raster(poly, N, pad=rng.uniform(.02, .1), off=(rng.uniform(-.4, .4), rng.uniform(-.4, .4)), sc=rng.uniform(.95, 1.05))
            if sum(map(sum, bm)) < N * N * .25: continue
            if nono_unique(bm): return name, bm
    raise RuntimeError("ロジックの 絵が 作れません")
def oekaki(lv, rng, no):
    name, bm = nono_bitmap(lv, rng)
    H, W = len(bm), len(bm[0])
    rows = [_runs(r) for r in bm]; cols = [_runs([bm[y][x] for y in range(H)]) for x in range(W)]
    mr = max(len(r) for r in rows); mc = max(len(c) for c in cols)
    cs = {1: 17, 2: 11, 3: 8}[lv]; cw = cs * .62 if lv > 1 else cs * .55
    ox, oy = mr * cw + 2, mc * cw + 2
    TW, TH = ox + W * cs + 1, oy + H * cs + 1
    fs = cs * (.5 if lv > 1 else .42)
    def grid(show):
        s = f'<rect x="{ox}" y="0" width="{W * cs}" height="{oy}" fill="#EAF4FB"/><rect x="0" y="{oy}" width="{ox}" height="{H * cs}" fill="#EAF4FB"/>'
        for y in range(H):
            for x in range(W):
                if show and bm[y][x]: s += f'<rect x="{ox + x * cs}" y="{oy + y * cs}" width="{cs}" height="{cs}" fill="#2B3A55"/>'
        for i in range(W + 1):
            s += f'<path d="M{ox + i * cs} {0 if i % 5 == 0 else oy} L{ox + i * cs} {oy + H * cs}" stroke="#2B3A55" stroke-width="{.7 if i % 5 == 0 else .25}"/>'
        for i in range(H + 1):
            s += f'<path d="M{0 if i % 5 == 0 else ox} {oy + i * cs} L{ox + W * cs} {oy + i * cs}" stroke="#2B3A55" stroke-width="{.7 if i % 5 == 0 else .25}"/>'
        T = f'font-size="{fs:.1f}" font-weight="700" text-anchor="middle" fill="#2B3A55" font-family="BIZ UDPGothic"'
        for x, c in enumerate(cols):
            for j, v in enumerate(reversed(c)):
                s += f'<text x="{ox + x * cs + cs / 2:.1f}" y="{oy - 1.2 - j * cw:.1f}" {T}>{v}</text>'
        for y, r in enumerate(rows):
            for j, v in enumerate(reversed(r)):
                s += f'<text x="{ox - cw / 2 - j * cw:.1f}" y="{oy + y * cs + cs / 2 + fs * .36:.1f}" {T}>{v}</text>'
        return svg(TW, TH, s, 168 if lv > 1 else 120, fit=True)
    rule = ('<div style="display:flex;align-items:center;gap:4mm;font-size:12pt;background:#F7FAFC;border:.4mm solid #CBD5E0;border-radius:3mm;padding:1.5mm 3mm;width:100%">'
            '<b>れい</b><svg viewBox="0 0 64 12" style="width:56mm;height:10.5mm"><text x="5" y="8.5" font-size="7" font-weight="700" fill="#2B3A55" font-family="BIZ UDPGothic">2 1</text>'
            + "".join(f'<rect x="{18 + i * 9}" y="1" width="9" height="9" fill="{"#2B3A55" if v else "#fff"}" stroke="#2B3A55" stroke-width=".5"/>' for i, v in enumerate([1, 1, 0, 1, 0]))
            + '</svg><span>「2 1」は、つづけて 2マス、1マス あけて、1マス ぬる と いう いみ。数[かず]の じゅんばんも その まま。</span></div>')
    inst = "マスの よこと 上[うえ]の 数[かず]の とおりに マスを ぬりましょう。えが できたら、なまえを 書[か]きましょう。"
    def body(show):
        return (rule if not show else "") + grid(show) + f'<div class="ansrow">できた えは？ {kboxes(name, show, 13)}</div>' + ("" if show else voice("えの なまえを 声[こえ]に 出[だ]して 3かい 言[い]いましょう"))
    sub = {1: "5×5[ご かける ご]マス", 2: "10×10[じゅう かける じゅう]マス", 3: "15×15[じゅうご かける じゅうご]マス"}[lv]
    return ([page("推理・注意", "お絵[え]かき ロジック", sub, lv, inst, body(False), no)], [page("推理・注意", "お絵[え]かき ロジック", sub, lv, "", body(True), no, answer=True)],
            {"kind": "oekaki", "name": name, "size": [W, H]})

# =============== ひらがな クロスワード（ことば・記憶） ===============
CLUES = {"みかん": "ふゆに こたつで たべる、オレンジいろの くだもの", "りんご": "あかくて まるい くだもの。アップルパイの なかみ",
         "だるま": "あかくて まるい。目[め]を 書[か]きいれて ねがいを かける", "こま": "ひもを まいて まわす、お正月[しょうがつ]の あそび",
         "たこ": "あしが 8ほん。空[そら]に あげる ものも おなじ なまえ", "すず": "ふると チリンと なる", "うめ": "はるの はじめに さく はな。すっぱい みも",
         "ねぎ": "なべに いれる、ながくて しろと みどりの やさい", "たまご": "にわとりが うむ。めだまやきに なる", "さかな": "うみや かわで およぐ",
         "とうふ": "しろくて しかくい。みそしるに いれる", "おもち": "お正月[しょうがつ]に たべる、のびる たべもの", "なす": "むらさきいろの やさい",
         "ぶどう": "つぶつぶが たくさん。ワインの もと", "いえ": "ひとが すむ ところ", "バナナ": "きいろくて ながい くだもの", "トマト": "あかい やさい。ケチャップの もと",
         "パン": "あさごはんに たべる。こむぎこで つくる", "にんじん": "オレンジいろの やさい。うまが すき", "だいこん": "しろくて ながい やさい。おでんに いれる",
         "おにぎり": "ごはんを にぎった もの。のりを まく", "ゆきだるま": "ゆきで つくる、まるが 2つの にんぎょう", "てぶくろ": "さむい ひに 手[て]に はめる", "ゆのみ": "おちゃを のむ いれもの"}
CW_WORDS = [k for k, v in KANA_ALL.items() if v in CLUES]
def _cw(words, target, rng, tries=300, maxdim=9):
    best = None
    for _ in range(tries):
        ws = words[:]; rng.shuffle(ws); ws.sort(key=lambda k: -len(KANA_ALL[k]) + rng.random() * 2)
        g = {}; placed = []
        w0 = KANA_ALL[ws[0]]
        for i, ch in enumerate(w0): g[(i, 0)] = ch
        placed.append((ws[0], 0, 0, 1, 0))
        for k in ws[1:]:
            if len(placed) >= target: break
            w = KANA_ALL[k]; opts = []
            for (cx, cy), ch in list(g.items()):
                for i, wc in enumerate(w):
                    if wc != ch: continue
                    for dx, dy in ((1, 0), (0, 1)):
                        x0, y0 = cx - dx * i, cy - dy * i
                        cells = [(x0 + dx * j, y0 + dy * j) for j in range(len(w))]
                        ok, cross = True, 0
                        if (x0 - dx, y0 - dy) in g or (x0 + dx * len(w), y0 + dy * len(w)) in g: continue
                        for c, wc2 in zip(cells, w):
                            if c in g:
                                if g[c] != wc2: ok = False; break
                                # 同じ 向きの ことばと 重なるのは だめ
                                if any(p[3] == dx and p[4] == dy and c in [(p[1] + p[3] * q, p[2] + p[4] * q) for q in range(len(KANA_ALL[p[0]]))] for p in placed): ok = False; break
                                cross += 1
                            else:
                                px, py = dy, dx
                                if (c[0] + px, c[1] + py) in g or (c[0] - px, c[1] - py) in g: ok = False; break
                        if not ok or cross == 0: continue
                        xs = [c[0] for c in list(g) + cells]; ys = [c[1] for c in list(g) + cells]
                        if max(xs) - min(xs) + 1 > maxdim or max(ys) - min(ys) + 1 > maxdim: continue
                        opts.append((cross, rng.random(), x0, y0, dx, dy, cells))
            if opts:
                opts.sort(reverse=True); _, _, x0, y0, dx, dy, cells = opts[0]
                for c, wc in zip(cells, w): g[c] = wc
                placed.append((k, x0, y0, dx, dy))
        if len(placed) >= target:
            xs = [c[0] for c in g]; ys = [c[1] for c in g]
            sc = (max(xs) - min(xs) + 1) * (max(ys) - min(ys) + 1)
            if best is None or sc < best[0]: best = (sc, g, placed)
    if not best: raise RuntimeError("クロスワードが 作れません")
    _, g, placed = best
    mx, my = min(c[0] for c in g), min(c[1] for c in g)
    g = {(x - mx, y - my): ch for (x, y), ch in g.items()}
    placed = [(k, x - mx, y - my, dx, dy) for k, x, y, dx, dy in placed]
    return g, placed
SECRET = ["みどり", "ことば", "げんき", "えがお", "うたう", "なかま", "あいさつ", "ありがとう", "おはよう", "たのしい", "にこにこ", "こたつ", "おしょうがつ", "おんがく", "こんにちは", "おげんきで", "ごきげん", "かんごし", "おまつり", "にんぎょう", "おりがみ", "まめまき", "おおみそか", "おせち", "たこあげ", "すごろく", "かるた", "うたごえ", "なごやか"]
def crossword(lv, rng, no):
    target = {1: 4, 2: 6, 3: 8}[lv]
    for attempt in range(40):
        g, placed = _cw(CW_WORDS, target, rng, tries=80, maxdim={1: 7, 2: 8, 3: 9}[lv])
        # かぎの 番号（左上から）
        starts = {}
        for k, x, y, dx, dy in placed: starts.setdefault((x, y), []).append((k, dx, dy))
        order = sorted(starts, key=lambda c: (c[1], c[0])); num = {c: i + 1 for i, c in enumerate(order)}
        # 二重マス（ひみつの ことば）
        secret, scells = None, []
        if lv == 1: break
        for w in rng.sample(SECRET, len(SECRET)):
            used, cs_ = set(), []
            for ch in w:
                cand = [c for c, v in g.items() if v == ch and c not in used]
                if not cand: break
                c = rng.choice(cand); used.add(c); cs_.append(c)
            else:
                if len(w) >= 3: secret, scells = w, cs_; break
        if secret: break
    W_ = max(c[0] for c in g) + 1; H_ = max(c[1] for c in g) + 1
    cs = min(150 / W_, 108 / H_, 22)
    def grid(show):
        s = ""
        for (x, y), ch in g.items():
            s += f'<rect x="{x * cs}" y="{y * cs}" width="{cs}" height="{cs}" fill="#FFFFFF" stroke="#2B3A55" stroke-width=".7"/>'
            if (x, y) in num: s += f'<text x="{x * cs + 1}" y="{y * cs + cs * .27:.1f}" font-size="{cs * .24:.1f}" font-weight="700" fill="#2B3A55" font-family="BIZ UDPGothic">{num[(x, y)]}</text>'
            if (x, y) in scells:
                i = scells.index((x, y))
                s += f'<circle cx="{x * cs + cs / 2:.1f}" cy="{y * cs + cs / 2 + 1:.1f}" r="{cs * .36:.1f}" fill="none" stroke="#F28DB5" stroke-width="{cs * .05:.2f}"/><text x="{x * cs + cs - 1.2:.1f}" y="{y * cs + cs - 1.2:.1f}" font-size="{cs * .22:.1f}" text-anchor="end" fill="#E0679A" font-weight="700" font-family="BIZ UDPGothic">{"ABCDEFGH"[i]}</text>'
            if show: s += f'<text x="{x * cs + cs / 2:.1f}" y="{y * cs + cs * .74:.1f}" font-size="{cs * .55:.1f}" font-weight="700" text-anchor="middle" fill="{RED}" font-family="BIZ UDPGothic">{ch}</text>'
        return svg(W_ * cs, H_ * cs, s, W_ * cs, fit=True)
    def clue_item(k, use_pic):
        L = len(KANA_ALL[k])
        hint = svg_icon(k, 12 if lv == 1 else 10) if use_pic else f'<span style="font-size:12pt">{rb(CLUES[KANA_ALL[k]])}</span>'
        return f'<div style="display:flex;align-items:center;gap:2mm">{hint}<span style="color:#718096;font-size:10.5pt;white-space:nowrap">（{L}字[じ]）</span></div>'
    def clues():
        cols = []
        for (dx, dy), lab in (((1, 0), "よこ →"), ((0, 1), "たて ↓")):
            items = []
            for c in order:
                for k, ddx, ddy in starts[c]:
                    if (ddx, ddy) == (dx, dy):
                        use_pic = lv == 1 or (lv == 2 and rng.random() < .65)
                        items.append(f'<div style="display:flex;gap:2mm;align-items:center;padding:.8mm 0;border-bottom:.3mm dashed #E2E8F0"><b style="font-size:13pt;min-width:6mm">{num[c]}</b>{clue_item(k, use_pic)}</div>')
            cols.append(f'<div style="flex:1"><div style="font-weight:700;font-size:13pt;background:#E6F4E2;border-radius:2mm;padding:.5mm 2mm">{lab}</div>{"".join(items)}</div>')
        return f'<div style="display:flex;gap:5mm;width:100%">{"".join(cols)}</div>'
    clue_html = clues()
    inst = ("えの なまえを ひらがな（カタカナ）で マスに 書[か]きましょう。" if lv == 1 else "ヒントの ことばを マスに 書[か]きましょう。") + ("ピンクの 〇の 字を A から ならべると？" if secret else "")
    def body(show):
        sec = f'<div class="ansrow" style="font-size:14pt">〇の 字を A から ならべると {kboxes(secret, show, 11)}</div>' if secret else ""
        return grid(show) + clue_html + sec + ("" if show else voice("できた ことばを ひとつずつ 声[こえ]に 出[だ]して 読[よ]みましょう", 0))
    sub = {1: "えを 見[み]て 書[か]こう", 2: "えと ヒントで 書[か]こう", 3: "ヒントを 読[よ]んで 書[か]こう"}[lv]
    return ([page("記憶", "ひらがな クロスワード", sub, lv, inst, body(False), no)], [page("記憶", "ひらがな クロスワード", sub, lv, "", body(True), no, answer=True)],
            {"kind": "crossword", "words": [KANA_ALL[p[0]] for p in placed], "secret": secret})

# =============== 判じ絵（ことば・推理） ===============
# ("pic", key) 絵 / ("add", "字") たす / ("cut", "字") とる / ("rev",) さかさま
HANJI = {1: [([("pic", "suzu"), ("add", "め")], "すずめ"), ([("pic", "ha"), ("add", "な")], "はな"), ([("pic", "pan"), ("add", "ダ")], "パンダ"),
             ([("pic", "te"), ("add", "がみ")], "てがみ"), ([("pic", "sakana"), ("add", "や")], "さかなや"), ([("pic", "ki"), ("add", "つね")], "きつね"),
             ([("pic", "tako"), ("add", "やき")], "たこやき"), ([("pic", "me"), ("add", "だか")], "めだか"), ([("pic", "ume"), ("add", "ぼし")], "うめぼし")],
         2: [([("pic", "mikan"), ("cut", "み")], "かん"), ([("pic", "sakana"), ("cut", "な")], "さか"), ([("pic", "ha"), ("pic", "nasu")], "はなす"),
             ([("pic", "suzu"), ("pic", "ki")], "すずき"), ([("pic", "tamago"), ("cut", "た")], "まご"), ([("pic", "ie"), ("cut", "い")], "え"),
             ([("pic", "te"), ("pic", "ie")], "てがみ" if False else "ていえ")],
         3: [([("pic", "nasu"), ("rev",)], "すな"), ([("pic", "ie"), ("rev",)], "えい"), ([("pic", "tako"), ("rev",), ("add", "つ")], "こたつ"),
             ([("pic", "tamago"), ("cut", "ご"), ("pic", "negi")], "たまねぎ"), ([("pic", "sakana"), ("cut", "さ")], "かな"), ([("pic", "tofu"), ("cut", "ふ"), ("add", "きょう")], "とうきょう"),
             ([("pic", "daruma"), ("cut", "だ"), ("rev",)], "まる")]}
HANJI[2] = [h for h in HANJI[2] if h[1] != "ていえ"]
def _hj_check():
    for lv, items in HANJI.items():
        for toks, ans in items:
            w = ""
            for t in toks:
                if t[0] == "pic": w += KANA_ALL[t[1]]
                elif t[0] == "add": w += t[1]
                elif t[0] == "cut": assert t[1] in w, (toks, w); w = w.replace(t[1], "", 1)
                elif t[0] == "rev": w = w[::-1]
            assert w == ans, (toks, w, ans)
_hj_check()
def hanjie(lv, rng, no):
    items = rng.sample(HANJI[lv], 4)
    def tok(t, show):
        if t[0] == "pic":
            cap = f'<div style="font-size:10pt;color:#718096">{KANA_ALL[t[1]]}</div>' if lv == 1 else ""
            return f'<div style="display:flex;flex-direction:column;align-items:center;background:#fff;border:.6mm solid #CBD5E0;border-radius:3mm;padding:1mm 2mm">{svg_icon(t[1], 17)}{cap}</div>'
        if t[0] == "add":
            return f'<span style="font-size:22pt;font-weight:700">＋</span><span style="font-size:22pt;font-weight:700;background:#FFF3B0;border:.6mm solid #E0B83A;border-radius:2mm;padding:0 2mm">{t[1]}</span>'
        if t[0] == "cut":
            return (f'<span style="font-size:22pt;font-weight:700">－</span><span style="position:relative;font-size:22pt;font-weight:700;background:#FDE8F1;border:.6mm solid #F28DB5;border-radius:2mm;padding:0 2mm">{t[1]}'
                    f'<span style="position:absolute;left:10%;right:10%;top:48%;border-top:.8mm solid {RED};transform:rotate(-18deg)"></span></span><span style="font-size:10pt">を とる</span>')
        if t[0] == "rev":
            return '<span style="font-size:13pt;font-weight:700;background:#E3F0FC;border:.6mm solid #5FA8E8;border-radius:2mm;padding:1mm 2mm;white-space:nowrap">⟲ さかさま</span>'
    def body(show):
        rows = ""
        for i, (toks, ans) in enumerate(items):
            first = True; parts = ""
            for t in toks:
                if t[0] == "pic" and not first: parts += '<span style="font-size:22pt;font-weight:700">＋</span>'
                parts += tok(t, show); first = False
            rows += (f'<div style="display:flex;align-items:center;gap:2.5mm;width:100%;padding:2mm 0;border-bottom:.4mm dashed #CBD5E0;flex-wrap:wrap">'
                     f'<b style="font-size:18pt;margin-right:1mm">{"①②③④"[i]}</b>{parts}<span style="font-size:22pt;font-weight:700">＝</span>{kboxes(ans, show, 12)}</div>')
        rule = ('<div style="font-size:11.5pt;line-height:1.7;background:#F7FAFC;border:.4mm solid #CBD5E0;border-radius:3mm;padding:1.5mm 3mm;width:100%">'
                '<b>れい</b>　〔歯[は]の え〕＋ な ＝ はな　／　〔みかんの え〕－ み を とる ＝ かん　／　〔なすの え〕⟲さかさま ＝ すな</div>')
        return (rb(rule) if not show else "") + rows + ("" if show else voice("こたえの ことばを 声[こえ]に 出[だ]して 言[い]いましょう", 0))
    inst = {1: "えの なまえに 字[じ]を たすと、べつの ことばに なります。こたえを わくに 書[か]きましょう。",
            2: "えの なまえを つないだり、字[じ]を とったり すると、べつの ことばに なります。",
            3: "えの なまえを さかさまに したり、字[じ]を とったり たしたり して、ことばを 見[み]つけましょう。"}[lv]
    sub = {1: "えと 字[じ]で ことばを つくろう", 2: "つなぐ・とる", 3: "さかさま・2だんかい"}[lv]
    return ([page("推理", "判[はん]じ絵[え]", sub, lv, inst, body(False), no)], [page("推理", "判[はん]じ絵[え]", sub, lv, "", body(True), no, answer=True)],
            {"kind": "hanjie", "answers": [a for _, a in items]})

# =============== 推理パズル（推理・段取り） ===============
PEOPLE = ["やまださん", "たなかさん", "すずきさん", "さとうさん"]
CAT_DRINK = ("のみもの", ["おちゃ", "コーヒー", "こうちゃ", "ジュース"])
CAT_SONG = ("うたった うた", ["ふるさと", "もみじ", "はるの おがわ", "うみ"])
CAT_SEAT = ("すわった せき", ["まどぎわ", "ドアの そば", "まんなか", "テレビの まえ"])
def _sent(c, kind, a, b):
    if kind == "pos":
        return {"のみもの": f"{a}は {b}を のみました。", "うたった うた": f"{a}は「{b}」を うたいました。", "すわった せき": f"{a}は {b}に すわりました。"}[c]
    if kind == "neg":
        return {"のみもの": f"{a}は {b}を のんで いません。", "うたった うた": f"{a}は「{b}」を うたって いません。", "すわった せき": f"{a}は {b}に すわって いません。"}[c]
def suiri(lv, rng, no):
    n = 3 if lv < 3 else 4
    people = PEOPLE[:n]
    cats = [CAT_DRINK] if lv == 1 else rng.sample([CAT_DRINK, CAT_SONG, CAT_SEAT], 2)
    cats = [(c, rng.sample(v, n)) for c, v in cats]
    sol = [rng.sample(range(n), n) for _ in cats]  # sol[k][person] = 値の 番号
    def all_sols():
        for ps in itertools.product(*[list(itertools.permutations(range(n))) for _ in cats]):
            yield ps
    clues_all = []
    for k, (c, vals) in enumerate(cats):
        for p in range(n):
            for v in range(n):
                if sol[k][p] == v: clues_all.append(("pos", k, p, v))
                else: clues_all.append(("neg", k, p, v))
    if len(cats) == 2:
        for v1 in range(n):
            for v2 in range(n):
                p1 = sol[0].index(v1)
                clues_all.append(("link" if sol[1][p1] == v2 else "nlink", 0, v1, v2))
    def holds(cl, ps):
        t, k, a, b = cl
        if t == "pos": return ps[k][a] == b
        if t == "neg": return ps[k][a] != b
        p1 = ps[0].index(a)
        return (ps[1][p1] == b) if t == "link" else (ps[1][p1] != b)
    sols = list(all_sols())
    def pick(order):
        chosen, cand = [], sols
        for cl in order:
            nc = [s_ for s_ in cand if holds(cl, s_)]
            if len(nc) < len(cand): chosen.append(cl); cand = nc
            if len(cand) == 1: break
        for cl in chosen[:]:
            rest = [c for c in chosen if c is not cl]
            if sum(1 for s_ in sols if all(holds(c, s_) for c in rest)) == 1: chosen = rest
        return chosen
    best = None
    maxpos = {1: 1, 2: 1, 3: 2}[lv]
    for _ in range(160):
        order = clues_all[:]; rng.shuffle(order)
        order.sort(key=lambda c: {"pos": 1.6, "neg": .4, "link": .2, "nlink": .6}[c[0]] + rng.random())
        ch = pick(order)
        if sum(1 for c in ch if c[0] == "pos") > maxpos: continue
        sc = len(ch) - .3 * len({c[0] for c in ch})
        if best is None or sc < best[0]: best = (sc, ch)
    chosen = best[1]
    assert sum(1 for s_ in sols if all(holds(c, s_) for c in chosen)) == 1
    rng.shuffle(chosen)
    def text(cl):
        t, k, a, b = cl
        c, vals = cats[k]
        if t in ("pos", "neg"): return _sent(c, t, people[a], vals[b])
        c0, v0 = cats[0]; c1, v1 = cats[1]
        left = {"のみもの": f"{v0[a]}を のんだ 人[ひと]は", "うたった うた": f"「{v0[a]}」を うたった 人[ひと]は", "すわった せき": f"{v0[a]}に すわった 人[ひと]は"}[c0]
        right = {"のみもの": (f"{v1[b]}を のみました。", f"{v1[b]}を のんで いません。"), "うたった うた": (f"「{v1[b]}」を うたいました。", f"「{v1[b]}」を うたって いません。"),
                 "すわった せき": (f"{v1[b]}に すわりました。", f"{v1[b]}に すわって いません。")}[c1][0 if t == "link" else 1]
        return f"{left} {right}"
    story = {1: "グリーン・グリーンの おちゃの じかん。3人[にん]が それぞれ ちがう のみものを のみました。",
             2: "グリーン・グリーンの うたの じかん。3人[にん]は それぞれ ちがう ものを えらびました。",
             3: "グリーン・グリーンの 1日[にち]。4人[にん]は それぞれ ちがう ものを えらびました。"}[lv]
    cl_html = "".join(f'<div style="display:flex;gap:2mm;font-size:{14 if lv < 3 else 12.5}pt;line-height:{1.6 if lv < 3 else 1.45}"><b style="color:#6DB86A">ヒント{i + 1}</b><span>{rb(text(c))}</span></div>' for i, c in enumerate(chosen))
    cs = {1: 15, 2: 12, 3: 10}[lv]
    def table(k, show):
        c, vals = cats[k]
        head = "".join(f'<th style="font-size:{11 if lv < 3 else 9.5}pt;padding:1mm;border:.4mm solid #2B3A55;background:#EFF8EC;min-width:{cs}mm">{v}</th>' for v in vals)
        rows = ""
        for p in range(n):
            tds = "".join(f'<td style="border:.4mm solid #2B3A55;height:{cs * .8}mm;text-align:center;font-size:15pt;font-weight:700;color:{RED};background:#fff">{("〇" if sol[k][p] == v else "×") if show else ""}</td>' for v in range(n))
            rows += f'<tr><th style="font-size:12pt;padding:1mm 2mm;border:.4mm solid #2B3A55;background:#EFF8EC;white-space:nowrap">{people[p]}</th>{tds}</tr>'
        return f'<table style="border-collapse:collapse"><caption style="font-weight:700;font-size:12pt">{c}</caption><tr><th></th>{head}</tr>{rows}</table>'
    def anst(show):
        hd = "".join(f'<th style="border:.4mm solid #2B3A55;padding:1mm 3mm;background:#FFF3B0;font-size:12pt">{c}</th>' for c, _ in cats)
        rows = "".join(f'<tr><th style="border:.4mm solid #2B3A55;padding:1mm 3mm;font-size:12pt;background:#FFF3B0">{people[p]}</th>' + "".join(f'<td style="border:.4mm solid #2B3A55;min-width:32mm;height:9mm;text-align:center;font-size:13pt;font-weight:700;color:{RED};background:#fff">{cats[k][1][sol[k][p]] if show else ""}</td>' for k in range(len(cats))) + '</tr>' for p in range(n))
        return f'<div style="font-weight:700;font-size:13pt">こたえを 書[か]きましょう</div><table style="border-collapse:collapse"><tr><th></th>{hd}</tr>{rows}</table>'
    def body(show):
        tabs = '<div style="display:flex;gap:6mm;justify-content:center;flex-wrap:wrap">' + "".join(table(k, show) for k in range(len(cats))) + '</div>'
        return (f'<div style="width:100%;background:#F7FAFC;border:.4mm solid #CBD5E0;border-radius:3mm;padding:2mm 4mm;font-size:13.5pt">{rb(story)}</div>'
                + f'<div style="width:100%;display:flex;flex-direction:column;gap:.6mm">{cl_html}</div>' + tabs + rb(anst(show))
                + ("" if show else voice("こたえを 「〇〇さんは 〜です」と 声[こえ]に 出[だ]して 言[い]いましょう", 0)))
    inst = "ヒントを よく 読[よ]んで、ひょうに 〇と ×を 書[か]きこみましょう。ちがうと わかった ところは ×。"
    sub = {1: "おちゃの じかん", 2: "だれが なにを えらんだ？", 3: "4人[にん]の 1日[にち]"}[lv]
    return ([page("推理・段取り" if False else "推理", "推理[すいり] パズル", sub, lv, inst, body(False), no)], [page("推理", "推理[すいり] パズル", sub, lv, "", body(True), no, answer=True)],
            {"kind": "suiri", "clues": len(chosen)})

# =============== はんぶん写し（見る力・段取り） ===============
SYM = {1: [("いえ", 8, 8, [[(4, 1), (0, 4), (1, 4), (1, 8), (4, 8)], [(3, 8), (3, 5), (4, 5)], [(2, 5), (2, 6)]]),
           ("ハート", 8, 8, [[(4, 7), (1, 4), (0, 3), (0, 2), (1, 1), (2, 1), (3, 1), (4, 2)]]),
           ("きのこ", 8, 8, [[(4, 1), (2, 1), (1, 2), (0, 4), (4, 4)], [(3, 4), (3, 7), (4, 7)], [(2, 2), (3, 2), (3, 3), (2, 3), (2, 2)]])],
       2: [("ねこ", 10, 10, [[(5, 3), (3, 3), (1, 0), (1, 6), (2, 8), (4, 9), (5, 9)], [(3, 5), (3, 6)], [(5, 7), (4, 6)], [(0, 6), (2, 7)], [(0, 8), (2, 8)]]),
           ("チューリップ", 10, 10, [[(5, 6), (3, 6), (2, 5), (1, 1), (3, 3), (4, 1), (5, 3)], [(5, 6), (5, 10)], [(5, 9), (3, 7), (2, 7), (3, 9), (5, 10)]]),
           ("かさ", 10, 10, [[(5, 1), (3, 1), (1, 3), (0, 5), (1, 4), (2, 5), (3, 4), (4, 5), (5, 4)], [(5, 1), (5, 0)], [(5, 4), (5, 9), (4, 10), (3, 9)]])],
       3: [("グリーングリーン", 12, 12, [[(6, 3), (1, 6), (2, 6), (2, 12), (6, 12)], [(5, 12), (5, 9), (6, 9)], [(3, 7), (4, 7), (4, 9), (3, 9), (3, 7)], [(6, 3), (5, 1), (3, 0), (4, 2), (6, 3)]]),
           ("ちょうちょ", 12, 12, [[(6, 3), (6, 10)], [(6, 4), (4, 1), (1, 1), (0, 3), (1, 6), (6, 6)], [(6, 6), (2, 7), (1, 9), (2, 11), (4, 11), (6, 8)], [(6, 3), (5, 1), (4, 0)], [(2, 3), (3, 3), (3, 4), (2, 4), (2, 3)]]),
           ("だるま", 12, 12, [[(6, 1), (4, 1), (2, 3), (1, 6), (2, 10), (4, 11), (6, 11)], [(6, 3), (4, 3), (3, 5), (4, 7), (6, 7)], [(4, 4), (5, 4), (5, 5), (4, 5), (4, 4)], [(4, 9), (6, 10)]])]}
def hanbun(lv, rng, no):
    name, W_, H_, segs = rng.choice(SYM[lv])
    cx = W_ / 2
    cs = min(150 / W_, 150 / H_)
    pad = 4
    def draw(show):
        s = ""
        for x in range(W_ + 1):
            for y in range(H_ + 1):
                s += f'<circle cx="{pad + x * cs:.1f}" cy="{pad + y * cs:.1f}" r="{.75 if lv < 3 else .6}" fill="#8A93A3"/>'
        s += "".join(f'<path d="M{pad + x * cs:.1f} {pad} L{pad + x * cs:.1f} {pad + H_ * cs:.1f}" stroke="#E2E8F0" stroke-width=".3"/>' for x in range(W_ + 1))
        s += "".join(f'<path d="M{pad} {pad + y * cs:.1f} L{pad + W_ * cs:.1f} {pad + y * cs:.1f}" stroke="#E2E8F0" stroke-width=".3"/>' for y in range(H_ + 1))
        s += f'<path d="M{pad + cx * cs:.1f} {pad - 3} L{pad + cx * cs:.1f} {pad + H_ * cs + 3:.1f}" stroke="{RED}" stroke-width=".8" stroke-dasharray="3 2"/>'
        for seg in segs:
            pts = " ".join(f"{pad + x * cs:.1f},{pad + y * cs:.1f}" for x, y in seg)
            s += f'<polyline points="{pts}" fill="none" stroke="#2B3A55" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>'
            if show:
                mp = " ".join(f"{pad + (2 * cx - x) * cs:.1f},{pad + y * cs:.1f}" for x, y in seg)
                s += f'<polyline points="{mp}" fill="none" stroke="{RED}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>'
        return svg(W_ * cs + pad * 2, H_ * cs + pad * 2, s, 160, fit=True)
    inst = "赤[あか]い 点線[てんせん]が かがみです。左[ひだり]の 線[せん]と おなじ ように、右[みぎ]に うつして かきましょう。なんの えに なるかな？"
    def body(show):
        return draw(show) + f'<div class="ansrow">できた えは？ {kboxes(name, show, 12 if len(name) <= 6 else 10)}</div>' + ("" if show else voice("えの なまえを 声[こえ]に 出[だ]して 3かい 言[い]いましょう"))
    sub = {1: "かがみの むこうへ うつそう", 2: "マスを 数[かぞ]えて うつそう", 3: "こまかい ところも うつそう"}[lv]
    return ([page("見る力・段取り", "はんぶん うつし", sub, lv, inst, body(False), no)], [page("見る力・段取り", "はんぶん うつし", sub, lv, "", body(True), no, answer=True)],
            {"kind": "hanbun", "name": name})

KINDS3 = {"kakushie": kakushie, "oekaki": oekaki, "crossword": crossword, "hanjie": hanjie, "suiri": suiri, "hanbun": hanbun}
KIND_NAME3 = {"kakushie": "かくし絵", "oekaki": "お絵かきロジック", "crossword": "ひらがなクロスワード", "hanjie": "判じ絵", "suiri": "推理パズル", "hanbun": "はんぶんうつし"}
