"""あたまの たいそう：ひとりで 最後まで できる 問題（2026-12-08 松本さんの 意見で 追加・変更）
   ・ことばめいろ（とおった 道の 字で ことばが できる）・てんつなぎ（線で 絵が できる→名前を 書く）
   ・ことばさがし（のこった 字で ことばが できる）・あんごう（早口ことばは 声に 出す）・さがして〇（字の 見分け）
   グリーン・グリーン／失語（字・50音・なまえ）／発声（声に 出す）の 要素を テーマに 入れる"""
import math, random
from icons import S, OR, RD, YE, GR, PK, icon, svg_icon, glyph, NGLYPH, mic_svg, KANA, NAMES
from sheets import page, rb, plain, svg, RED, CSS, machigai, sagashi as sagashi_pic, _maze, _path

CSS2 = CSS + """
.voice { display: flex; align-items: center; gap: 2.5mm; background: #FDF2F7; border: .6mm solid #F28DB5; border-radius: 4mm; padding: 1.4mm 4mm; font-size: 12.5pt; flex: none; font-weight: 700; width: 100% }
.voice .vt { font-family: 'Zen Maru Gothic'; background: #F28DB5; color: #fff; border-radius: 3mm; padding: .5mm 2.5mm; font-size: 11pt; white-space: nowrap }
.ck { width: 6.5mm; height: 6.5mm; border: .6mm solid #2B3A55; border-radius: 1.4mm; display: inline-block; margin-left: 1.5mm; background: #fff; flex: none }
.kb { display: flex; gap: 1.6mm; align-items: center }
.kb i { font-style: normal; display: flex; align-items: center; justify-content: center; border: .6mm solid #2B3A55; border-radius: 2mm; background: #fff; font-weight: 700; color: #E5483F }
.ansrow { display: flex; align-items: center; gap: 4mm; font-size: 16pt; font-weight: 700; flex-wrap: wrap; justify-content: center }
.wl { display: flex; flex-wrap: wrap; gap: 2mm 3mm; justify-content: center; font-size: 15pt; font-weight: 700 }
.wl span { border: .5mm solid #CBD5E0; border-radius: 3mm; padding: .6mm 2.6mm; background: #fff; display: inline-flex; align-items: center; gap: 1.5mm }
"""

def voice(text, n=3):
    cks = "".join('<span class="ck"></span>' for _ in range(n))
    return f'<div class="voice">{mic_svg(8)}<span class="vt">こえの たいそう</span><span style="flex:1">{rb(text)}</span>{cks}</div>'

def kboxes(word, show, size=12):
    return '<div class="kb">' + "".join(f'<i style="width:{size}mm;height:{size}mm;font-size:{size * 1.45:.0f}pt">{ch if show else ""}</i>' for ch in word) + '</div>'

HIRA = "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわん"

# =============== ことばめいろ（見る力・段取り・ことば） ===============
MEIRO_WORDS = {1: ["みどり", "ことば", "うたう", "えがお", "げんき", "なかま"],
               2: ["ありがとう", "こんにちは", "たのしいね", "おはようさん", "いいてんき"],
               3: ["グリーングリーン", "みんなでうたおう", "ことばのリハビリ", "こえをだしましょう", "メリークリスマス", "いつもありがとう",
                   "おげんきですか", "きょうもげんきに", "ことばをたのしもう", "みどりのかぜがふく"]}
KATA = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワン"
def kotoba_meiro(lv, rng, no):
    cw, chh = {1: (10, 12), 2: (15, 18), 3: (20, 24)}[lv]
    word = rng.choice(MEIRO_WORDS[lv]); k = len(word)
    c = min(146 / cw, 168 / chh); mw, mh = cw * c, chh * c
    ox, top = 21, 3; W_, H_ = mw + 42, mh + 12
    walls, D = _maze(cw, chh, rng)
    start, goal = (0, 0), (cw - 1, chh - 1)
    walls[start]["W"] = 0; walls[goal]["E"] = 0
    route = _path(walls, D, start, goal)
    L = len(route)
    idx = [round(2 + (j + 0.5) * (L - 4) / k) for j in range(k)]
    letters = {route[i]: ch for i, ch in zip(idx, word)}
    pset = set(route)
    nd = {1: 4, 2: 8, 3: 14}[lv]
    cand = [cell for cell in walls if cell not in pset]
    rng.shuffle(cand); decoys = {}
    # まぎらわしい 字：カタカナの 入った ことばは カタカナも まぜる（ひらがなだけだと 見分けが かんたんに なる）
    kata = any(ch in KATA or ch == "ー" for ch in word)
    pool = [h for h in (HIRA + (KATA if kata else "")) if h not in word]
    for cell in cand:
        if len(decoys) >= nd: break
        if all(abs(cell[0] - o[0]) + abs(cell[1] - o[1]) >= 3 for o in list(letters) + list(decoys)):
            decoys[cell] = rng.choice(pool)
    sw = max(1.0, c * 0.1)
    lines = []
    for (x, y), w in walls.items():
        X, Y = ox + x * c, top + y * c
        if w["N"]: lines.append(f"M{X:.2f} {Y:.2f} L{X + c:.2f} {Y:.2f}")
        if w["W"]: lines.append(f"M{X:.2f} {Y:.2f} L{X:.2f} {Y + c:.2f}")
        if w["S"] and y == chh - 1: lines.append(f"M{X:.2f} {Y + c:.2f} L{X + c:.2f} {Y + c:.2f}")
        if w["E"] and x == cw - 1: lines.append(f"M{X + c:.2f} {Y:.2f} L{X + c:.2f} {Y + c:.2f}")
    floor = f'<rect x="{ox}" y="{top}" width="{mw:.2f}" height="{mh:.2f}" fill="#F4FAF1" rx="1.5"/>'
    wl = f'<path d="{" ".join(lines)}" stroke="#2B3A55" stroke-width="{sw:.2f}" stroke-linecap="round" fill="none"/>'
    def lett(show_route):
        s = ""
        for (x, y), ch in list(letters.items()) + list(decoys.items()):
            cx, cy = ox + x * c + c / 2, top + y * c + c / 2
            s += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{c * .4:.2f}" fill="#FFF3B0" stroke="#E0B83A" stroke-width="{max(.3, c * .04):.2f}"/>'
            s += f'<text x="{cx:.2f}" y="{cy + c * .19:.2f}" font-size="{c * .52:.2f}" font-weight="700" text-anchor="middle" fill="#2B3A55" font-family="BIZ UDPGothic">{ch}</text>'
        return s
    deco = icon("mascot", 0, top + c / 2 - 10, 19) + icon("gg", ox + mw + 2, top + mh - c / 2 - 12, 20)
    deco += f'<text x="9.5" y="{top + c / 2 + 14:.1f}" font-size="4.2" font-weight="700" text-anchor="middle" fill="#2B3A55" font-family="Zen Maru Gothic">スタート</text>'
    deco += f'<text x="{ox + mw + 12:.1f}" y="{top + mh - c / 2 - 13:.1f}" font-size="4.2" font-weight="700" text-anchor="middle" fill="#2B3A55" font-family="Zen Maru Gothic">ゴール</text>'
    pts = [(ox - 3, top + c / 2)] + [(ox + x * c + c / 2, top + y * c + c / 2) for x, y in route] + [(ox + mw + 3, top + mh - c / 2)]
    rp = f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{RED}" stroke-width="{c * .3:.2f}" stroke-linejoin="round" stroke-linecap="round" opacity=".55"/>'
    inst = "グリーン・グリーンまで みちを なぞりましょう。とおった みちの 字を じゅんばんに 書[か]きましょう。"
    if lv == 3: inst = "グリーン・グリーンまで みちを なぞり、とおった みちの 字を じゅんばんに 書[か]きましょう（ほかの 道の 字は つかいません）。"
    sub = {1: "グリーン・グリーンへ いこう", 2: "字を あつめて ゴールへ", 3: "大[おお]めいろ・字を あつめて ゴールへ"}[lv]
    def body(show):
        return (svg(W_, H_, floor + (rp if show else "") + wl + lett(show) + deco, W_, fit=True)
                + f'<div class="ansrow">できた ことば {kboxes(word, show, 13 if k <= 6 else 11)}</div>'
                + ("" if show else voice("できた ことばを 声[こえ]に 出[だ]して 3かい 言[い]いましょう")))
    prob = page("見る力・段取り", "ことば めいろ", sub, lv, inst, body(False), no)
    ans = page("見る力・段取り", "ことば めいろ", sub, lv, "", body(True), no, answer=True)
    return [prob], [ans], {"kind": "meiro", "word": word, "size": [cw, chh]}

# =============== てんつなぎ（見る力・注意・ことば） ===============
def _arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]
def _cub(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1); u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0], u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out
def _shapes():
    G = 'stroke="#2B3A55" stroke-width="1" fill="none" stroke-linecap="round"'
    sh = {}
    sh["さかな"] = (_cub((8, 50), (24, 26), (56, 24), (72, 42), 12)[:-1] + [(72, 42), (90, 24), (82, 50), (90, 76), (72, 58)] + _cub((72, 58), (56, 76), (24, 74), (8, 50), 12)[1:-1],
                   f'<circle cx="23" cy="45" r="2.6" fill="#2B3A55"/><path d="M36 38 C41 45 41 55 36 62" {G}/>')
    sh["いえ"] = ([(20, 92), (20, 54), (8, 54), (50, 16), (66, 30), (66, 18), (78, 18), (78, 41), (92, 54), (80, 54), (80, 92)],
                 f'<rect x="42" y="66" width="16" height="26" {G}/><rect x="26" y="60" width="11" height="11" {G}/><rect x="63" y="60" width="11" height="11" {G}/>')
    st = []
    for i in range(10):
        r = 44 if i % 2 == 0 else 19; a = math.radians(-90 + 36 * i); st.append((50 + r * math.cos(a), 54 + r * math.sin(a)))
    sh["ほし"] = (st, f'<circle cx="42" cy="52" r="2" fill="#2B3A55"/><circle cx="58" cy="52" r="2" fill="#2B3A55"/><path d="M45 60 C48 63 52 63 55 60" {G}/>')
    sh["かさ"] = (_arc(50, 54, 44, 180, 360, 15) + [(81, 48), (72, 54), (61, 48), (50, 54), (39, 48), (28, 54), (19, 48)],
                 f'<path d="M50 54 L50 88 C50 96 40 96 40 88" {G} stroke-width="1.6"/><path d="M50 10 L50 6" {G} stroke-width="1.6"/>')
    sh["ゆきだるま"] = (_arc(50, 30, 19, 118, 422, 14)[:-1] + _arc(50, 70, 27, 296, 604, 16)[1:-1],
                      f'<circle cx="43" cy="27" r="2.2" fill="#2B3A55"/><circle cx="57" cy="27" r="2.2" fill="#2B3A55"/><path d="M50 32 L60 35 L50 36Z" fill="#2B3A55"/><circle cx="50" cy="62" r="2.2" fill="#2B3A55"/><circle cx="50" cy="74" r="2.2" fill="#2B3A55"/>')
    sh["ねこ"] = ([(22, 48), (22, 12), (42, 30), (58, 30), (78, 12), (78, 48)] + _arc(50, 54, 30, 12, 168, 12)[1:-1],
                 f'<circle cx="38" cy="54" r="2.6" fill="#2B3A55"/><circle cx="62" cy="54" r="2.6" fill="#2B3A55"/><path d="M47 62 L53 62 L50 66Z" fill="#2B3A55"/><path d="M50 66 L50 70 M30 64 L12 60 M30 68 L12 70 M70 64 L88 60 M70 68 L88 70" {G}/>')
    sh["ふじさん"] = ([(4, 86), (24, 56), (34, 38), (42, 24), (48, 22), (54, 24), (62, 38), (72, 56), (96, 86), (75, 86), (50, 86), (25, 86)],
                    f'<path d="M34 38 L40 44 L46 38 L52 44 L58 38 L62 40" {G}/><circle cx="84" cy="22" r="8" {G}/>')
    sh["りんご"] = (_cub((50, 32), (36, 18), (12, 28), (15, 56), 8)[:-1] + _cub((15, 56), (18, 80), (36, 93), (50, 86), 8)[:-1] + _cub((50, 86), (64, 93), (82, 80), (85, 56), 8)[:-1] + _cub((85, 56), (88, 28), (64, 18), (50, 32), 8)[:-1],
                  f'<path d="M50 32 C50 24 52 18 56 12" {G} stroke-width="1.6"/><path d="M53 22 C60 12 72 14 74 18 C66 26 58 26 53 22Z" {G}/>')
    return sh
SHAPES = _shapes()
def _resample(anch, n):
    P = anch[:]; m = len(P)
    # 角（向きが 大きく 変わる 所）は かならず 点に する
    def turn(i):
        a, b, c = P[i - 1], P[i], P[(i + 1) % m]
        v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
        n1, n2 = math.hypot(*v1) or 1, math.hypot(*v2) or 1
        return math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / n1 / n2))))
    must = [i for i in range(m) if turn(i) > 32]
    if not must: must = [0]
    if len(must) > n: must = must[:n]
    # 角と 角の 間に、長さに あわせて 点を 足す
    seg = []
    for j, i in enumerate(must):
        e = must[(j + 1) % len(must)]
        pts = [P[i]]; k = i
        while k != e:
            k = (k + 1) % m; pts.append(P[k])
        seg.append(pts)
    lens = [sum(math.dist(p[q], p[q + 1]) for q in range(len(p) - 1)) for p in seg]
    extra = n - len(must); tot = sum(lens)
    alloc = [int(extra * l / tot) for l in lens]
    for q in sorted(range(len(seg)), key=lambda q: -(extra * lens[q] / tot - alloc[q]))[:extra - sum(alloc)]: alloc[q] += 1
    out = []
    for pts, L, a in zip(seg, lens, alloc):
        out.append(pts[0])
        for j in range(1, a + 1):
            d = L * j / (a + 1); acc = 0
            for q in range(len(pts) - 1):
                sl = math.dist(pts[q], pts[q + 1])
                if acc + sl >= d:
                    t = (d - acc) / sl if sl else 0
                    out.append((pts[q][0] + (pts[q + 1][0] - pts[q][0]) * t, pts[q][1] + (pts[q + 1][1] - pts[q][1]) * t)); break
                acc += sl
    return out
SEQ_KANA = "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほ"
_USED = set()
def tentsunagi(lv, rng, no):
    cand = [k for k in SHAPES if k not in _USED] or list(SHAPES)
    name = rng.choice(cand); _USED.add(name); anch, det = SHAPES[name]
    n = {1: 18, 2: 25, 3: 28}[lv]
    pts = _resample(anch, n)
    st = rng.randrange(len(pts)); pts = pts[st:] + pts[:st]
    if lv == 1: labs = [str(i + 1) for i in range(n)]
    elif lv == 2: labs = list(SEQ_KANA[:n])
    else: labs = [str(i // 2 + 1) if i % 2 == 0 else SEQ_KANA[i // 2] for i in range(n)]
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    dots, labels = "", ""
    placed_l = []; best_s = -1; best_alt = None
    for i, (x, y) in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1
        nx, ny = ty / L * sgn, -tx / L * sgn
        best = None; best_s = -1; best_alt = None
        for dist in (4.6, 6.2, 7.8):
            for rot in (0, 35, -35, 70, -70):
                r = math.radians(rot); vx, vy = nx * math.cos(r) - ny * math.sin(r), nx * math.sin(r) + ny * math.cos(r)
                cx, cy = x + vx * dist, y + vy * dist
                score = min([math.dist((cx, cy), q) for q in placed_l] + [99]) * 1.0
                dmin = min([math.dist((cx, cy), q) for j, q in enumerate(pts) if j != i] + [99])
                ok = score >= 4.4 and dmin >= 3.2
                if ok: best = (cx, cy); break
                if best is None or (min(score, dmin * 1.3) > best_s): best_s = min(score, dmin * 1.3); best_alt = (cx, cy)
            if best: break
        if not best: best = best_alt
        placed_l.append(best)
        lx, ly = best[0], best[1] + 1.3
        first = i == 0
        dots += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{1.25 if not first else 1.6}" fill="{RED if first else "#2B3A55"}"/>'
        labels += f'<text x="{lx:.2f}" y="{ly:.2f}" font-size="{3.6 if lv < 3 else 3.4}" font-weight="700" text-anchor="middle" fill="{RED if first else "#2B3A55"}" font-family="BIZ UDPGothic">{labs[i]}</text>'
    line = f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in pts)}" fill="#FFF3D6" stroke="#2B3A55" stroke-width="1.1" stroke-linejoin="round"/>'
    gray = det.replace('#2B3A55', '#B8C0CC')
    if lv == 1: inst = "1 から じゅんばんに 線[せん]で つなぎましょう。なんの えが できるかな？ なまえを 書[か]きましょう。"
    elif lv == 2: inst = "「あ」から あいうえお じゅんに 線[せん]で つなぎましょう。なんの えが できるかな？"
    else: inst = "1→あ→2→い→3→う… と、数[かず]と 字を こうごに つなぎましょう。なんの えが できるかな？"
    sub = {1: "1・2・3で つなごう", 2: "あいうえおで つなごう", 3: "数[かず]と 字を こうごに"}[lv]
    def body(show):
        inner = (line + det if show else "") + dots + labels
        return (svg(110, 104, f'<g transform="translate(5 2)">{inner}</g>', 160, fit=True)
                + f'<div class="ansrow">できた えは？ {kboxes(name, show, 14)}</div>'
                + ("" if show else voice("えの なまえを 声[こえ]に 出[だ]して 3かい 言[い]いましょう")))
    prob = page("見る力・段取り", "てん つなぎ", sub, lv, inst, body(False), no)
    ans = page("見る力・段取り", "てん つなぎ", sub, lv, "", body(True), no, answer=True)
    return [prob], [ans], {"kind": "tentsunagi", "name": name, "n": n}

# =============== ことばさがし（注意・ことば） ===============
WS_BANK = ["こえ", "うた", "ことば", "えがお", "あいさつ", "はなし", "みどり", "げんき", "なかま", "たいそう", "しりとり", "かるた", "はっぱ", "にこにこ", "おちゃ", "おはよう", "てがみ", "なまえ", "あくしゅ", "はくしゅ", "まいにち", "みかん", "こたつ", "おもち", "ゆき", "すごろく"]
WS_MSG = {2: ["グリーングリーン", "みんなでうたおう", "こえをだそう", "ありがとう"], 3: ["ことばのリハビリグリーングリーン", "きょうもげんきにこえをだそう", "みんなでたのしくうたいましょう"]}
DIRS = {1: [(1, 0), (0, 1)], 2: [(1, 0), (0, 1), (-1, 0), (0, -1)], 3: [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]}
def _place(N, words, dirs, rng, target_cover=None, max_words=99, tries=4000):
    for _ in range(tries):
        g = {}; placed = []
        ws = words[:]; rng.shuffle(ws)
        for w in ws:
            if len(placed) >= max_words: break
            if target_cover is not None and len(g) >= target_cover: break
            for _t in range(60):
                dx, dy = rng.choice(dirs); x0, y0 = rng.randrange(N), rng.randrange(N)
                cells = [(x0 + dx * i, y0 + dy * i) for i in range(len(w))]
                if not all(0 <= x < N and 0 <= y < N for x, y in cells): continue
                if any(c in g and g[c] != ch for c, ch in zip(cells, w)): continue
                if sum(1 for c in cells if c in g) > 1: continue
                if target_cover is not None and len(g | {c: 1 for c in cells}) > target_cover: continue
                for c, ch in zip(cells, w): g[c] = ch
                placed.append((w, cells)); break
        if target_cover is None or len(g) == target_cover:
            return g, placed
    return None, None
def kotobasagashi(lv, rng, no):
    if lv == 1:
        N = 5; keys = rng.sample([k for k in KANA if len(KANA[k]) <= 4], 4)
        g, placed = _place(N, [KANA[k] for k in keys], DIRS[1], rng, max_words=4)
        msg = ""
        fill = [rng.choice(HIRA) for _ in range(N * N)]
        for i in range(N * N):
            c = (i % N, i // N)
            if c not in g: g[c] = fill[i]
        cs = 21
    else:
        N = 6 if lv == 2 else 8
        for _ in range(200):
            msg = rng.choice(WS_MSG[lv])
            g, placed = _place(N, [w for w in WS_BANK if len(w) <= N], DIRS[lv], rng, target_cover=N * N - len(msg))
            if g: break
        rest = [(x, y) for y in range(N) for x in range(N) if (x, y) not in g]
        for c, ch in zip(rest, msg): g[c] = ch
        cs = 20 if lv == 2 else 16.5
    gw = N * cs
    def grid(show):
        s = f'<rect x="0" y="0" width="{gw}" height="{gw}" rx="3" fill="#FFFFFF" stroke="#2B3A55" stroke-width=".8"/>'
        s += "".join(f'<path d="M{i * cs} 0 L{i * cs} {gw} M0 {i * cs} L{gw} {i * cs}" stroke="#DDE3EA" stroke-width=".4"/>' for i in range(1, N))
        if show:
            for w, cells in placed:
                (x0, y0), (x1, y1) = cells[0], cells[-1]
                s += f'<path d="M{x0 * cs + cs / 2:.1f} {y0 * cs + cs / 2:.1f} L{x1 * cs + cs / 2:.1f} {y1 * cs + cs / 2:.1f}" stroke="{RED}" stroke-width="{cs * .74:.1f}" stroke-linecap="round" stroke-opacity=".2"/>'
                s += f'<path d="M{x0 * cs + cs / 2:.1f} {y0 * cs + cs / 2:.1f} L{x1 * cs + cs / 2:.1f} {y1 * cs + cs / 2:.1f}" stroke="{RED}" stroke-width="{cs * .74:.1f}" stroke-linecap="round" fill="none" stroke-opacity=".0"/>'
            if msg:
                used = {c for _, cells in placed for c in cells}
                for c in g:
                    if c not in used:
                        s += f'<rect x="{c[0] * cs + 1.5}" y="{c[1] * cs + 1.5}" width="{cs - 3}" height="{cs - 3}" rx="2" fill="#FFF3B0" stroke="#E0B83A" stroke-width=".6"/>'
        for (x, y), ch in g.items():
            s += f'<text x="{x * cs + cs / 2:.1f}" y="{y * cs + cs * .7:.1f}" font-size="{cs * .58:.1f}" font-weight="700" text-anchor="middle" fill="#2B3A55" font-family="BIZ UDPGothic">{ch}</text>'
        return svg(gw, gw, s, gw, fit=True)
    if lv == 1:
        inst = "下[した]の えの ことばが かくれて います。さがして かこみましょう（→ と ↓ だけ）。見つけたら わくに 書[か]きましょう。"
        def body(show):
            items = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:1.5mm">{svg_icon(k, 17)}{kboxes(KANA[k], show, 11)}</div>' for k in keys)
            return grid(show) + f'<div style="display:flex;gap:7mm;justify-content:center;flex-wrap:wrap">{items}</div>' + ("" if show else voice("見[み]つけた ことばを 声[こえ]に 出[だ]して 読[よ]みましょう"))
    else:
        dirtxt = "たて・よこ（ぎゃくも）" if lv == 2 else "たて・よこ・ななめ（ぎゃくも）"
        inst = f"下[した]の ことばを さがして かこみましょう（{dirtxt}）。のこった 字を 上[うえ]から じゅんに 読[よ]むと、ことばが でて きます。"
        def body(show):
            wl = '<div class="wl">' + "".join(f'<span><span class="ck" style="width:4.5mm;height:4.5mm;margin:0"></span>{w}</span>' for w, _ in sorted(placed, key=lambda p: len(p[0]))) + '</div>'
            return (grid(show) + wl + f'<div class="ansrow">のこった 字 {kboxes(msg, show, 11 if len(msg) <= 9 else 9.5)}</div>'
                    + ("" if show else voice("でて きた ことばを 声[こえ]に 出[だ]して 読[よ]みましょう")))
    sub = {1: "えの ことばを さがそう", 2: "のこった 字で ことばが できる", 3: "ななめも あるよ"}[lv]
    prob = page("注意", "ことば さがし", sub, lv, inst, body(False), no)
    ans = page("注意", "ことば さがし", sub, lv, "", body(True), no, answer=True)
    return [prob], [ans], {"kind": "kotobasagashi", "words": [w for w, _ in placed], "msg": msg}

# =============== あんごう（推理）：むずかしいは 早口ことば ===============
WORDS_GG = ["こんにちは", "ありがとう", "おはよう", "えがお", "げんき", "あいさつ", "みどり", "ことば", "うたごえ", "なかま", "はくしゅ"]
HAYA = ["なまむぎ なまごめ なまたまご", "あかまきがみ あおまきがみ きまきがみ", "すもも も もも も もも の うち", "かえる ぴょこぴょこ みぴょこぴょこ"]
RIDDLES = [("パンは パンでも たべられない パンは なあに", "フライパン"), ("とっても とっても へらない ものは なあに", "とし（年）"),
           ("さかさまに すると かるく なる どうぶつは なあに", "いるか")]
def angou2(lv, rng, no, mode=None):
    mode = mode or ("haya" if lv == 3 else "word")
    if lv == 1:
        qs = rng.sample([k for k in KANA if len(KANA[k]) <= 3], 3); words = [KANA[k] for k in qs]; extra = 2
    elif lv == 2:
        words = rng.sample([w for w in WORDS_GG if len(w) <= 5], 3); extra = 3
    else:
        if mode == "haya": text = rng.choice(HAYA); ansr = None
        else: text, ansr = rng.choice(RIDDLES)
        words = text.split(" "); extra = 3
    chars = []
    for w in words:
        for ch in w:
            if ch not in chars: chars.append(ch)
    pool = [c for c in HIRA if c not in chars]
    keych = chars + rng.sample(pool, min(extra, NGLYPH - len(chars)))
    rng.shuffle(keych)
    gm = dict(zip(keych, rng.sample(range(NGLYPH), len(keych))))
    gs = {1: 14, 2: 13, 3: 11}[lv]
    keycells = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;border:.5mm solid #2B3A55;border-radius:2mm;background:#fff;padding:.8mm 1mm;min-width:{gs + 3}mm">{glyph(gm[ch], gs)}<div style="font-size:15pt;font-weight:700;line-height:1.25">{ch}</div></div>' for ch in keych)
    keybox = f'<div style="border:.8mm solid #6DB86A;background:#EFF8EC;border-radius:4mm;padding:2mm 3mm;width:100%"><div style="font-weight:700;font-size:13pt;margin-bottom:1.5mm">あんごうの ひょう</div><div style="display:flex;flex-wrap:wrap;gap:1.6mm;justify-content:center">{keycells}</div></div>'
    def coded(w, show):
        return "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:1mm">{glyph(gm[ch], gs + 2)}<div style="width:{gs + 3}mm;height:{gs + 3}mm;border:.6mm solid #2B3A55;border-radius:2mm;background:#fff;font-size:{gs + 6}pt;font-weight:700;color:{RED};display:flex;align-items:center;justify-content:center">{ch if show else ""}</div></div>' for ch in w)
    cache = {}
    def body(show):
        if lv == 1:
            rows = ""
            for i, (k, w) in enumerate(zip(qs, words)):
                if i not in cache:
                    opts = [k] + random.Random(f"{no}-{i}").sample([x for x in KANA if x != k], 2); random.Random(f"{no}-o{i}").shuffle(opts); cache[i] = opts
                pics = "".join(f'<div style="border:.6mm solid {RED if (show and o == k) else "#CBD5E0"};border-radius:50%;padding:1mm;{"box-shadow:0 0 0 1mm " + RED if (show and o == k) else ""}">{svg_icon(o, 15)}</div>' for o in cache[i])
                rows += f'<div style="display:flex;align-items:center;gap:4mm;width:100%;border-bottom:.4mm dashed #CBD5E0;padding:2mm 0"><b style="font-size:18pt">{"①②③"[i]}</b><div style="display:flex;gap:2mm">{coded(w, show)}</div><div style="font-size:20pt">→</div><div style="display:flex;gap:3mm">{pics}</div></div>'
            return keybox + rows + ("" if show else voice("こたえの ことばを 声[こえ]に 出[だ]して 言[い]いましょう"))
        if lv == 2:
            rows = "".join(f'<div style="display:flex;align-items:center;gap:4mm;width:100%;padding:2.5mm 0;border-bottom:.4mm dashed #CBD5E0"><b style="font-size:18pt">{"①②③"[i]}</b><div style="display:flex;gap:2mm;flex-wrap:wrap">{coded(w, show)}</div></div>' for i, w in enumerate(words))
            return keybox + rows + ("" if show else voice("とけた ことばを 声[こえ]に 出[だ]して 言[い]いましょう"))
        lines = "".join(f'<div style="display:flex;gap:1.6mm;margin:0 0 3mm 0;padding:1.5mm 2mm;border:.4mm solid #CBD5E0;border-radius:3mm;background:#FAFBFC">{coded(w, show)}</div>' for w in words)
        out = keybox + f'<div style="display:flex;flex-wrap:wrap;column-gap:5mm;width:100%;padding:2mm 0">{lines}</div><div style="font-size:11pt;color:#718096;width:100%;margin-top:-2mm">（わくの ひとまとまりが ひとつの ことばです）</div>'
        if mode == "haya":
            return out + ("" if show else voice("とけたら 声[こえ]に 出[だ]して 読[よ]みましょう。3かい、だんだん はやく！"))
        return out + f'<div style="font-size:17pt;font-weight:700;display:flex;align-items:center;gap:3mm;width:100%">なぞなぞの こたえは？<div style="flex:1;height:14mm;border:.7mm solid #2B3A55;border-radius:3mm;background:#fff;color:{RED};display:flex;align-items:center;padding-left:4mm">{ansr if show else ""}</div></div>'
    if lv == 1: inst = "ひょうを 見[み]て、きごうを ひらがなに しましょう。あう えに 〇を つけましょう。"
    elif lv == 2: inst = "ひょうを 見[み]て、きごうを ひらがなに なおしましょう。あいさつや ことばの なかまが かくれて います。"
    elif mode == "haya": inst = "あんごうで 早口[はやくち]ことばが 書[か]いて あります。ひらがなに なおして、声[こえ]に 出[だ]して 読[よ]みましょう。"
    else: inst = "あんごうで なぞなぞが 書[か]いて あります。ひらがなに なおして、なぞなぞに こたえましょう。"
    sub = {1: "かくれた ものは なあに？", 2: "あいさつの ことばを とけ！", 3: "あんごうの 早口[はやくち]ことば" if mode == "haya" else "あんごうの なぞなぞ"}[lv]
    prob = page("推理・注意", "あんごう とき", sub, lv, inst, body(False), no)
    ans = page("推理・注意", "あんごう とき", sub, lv, "", body(True), no, answer=True)
    return [prob], [ans], {"kind": "angou", "words": words, "mode": mode}

# =============== さがして〇：むずかしいは 字の 見分け ===============
def sagashi2(lv, rng, no):
    if lv < 3:
        return sagashi_pic(lv, rng, no, foot=voice("見[み]つけた ものの なまえを 声[こえ]に 出[だ]して 言[い]いましょう", 0))
    target, dist = rng.choice([("ね", "れわぬめる"), ("さ", "ちきそ"), ("シ", "ツソン"), ("ぬ", "めねあ")])
    cols, rows = 11, 12; N = cols * rows; k = rng.randint(14, 18)
    cells = [target] * k + [rng.choice(dist) for _ in range(N - k)]; rng.shuffle(cells)
    W_, H_ = 186, 176; cw, ch = W_ / cols, H_ / rows
    def grid(show):
        s = ""
        for i, t in enumerate(cells):
            x, y = (i % cols) * cw + cw / 2, (i // cols) * ch + ch / 2
            s += f'<text x="{x:.1f}" y="{y + 3.4:.1f}" font-size="10" font-weight="400" text-anchor="middle" fill="#2B3A55" font-family="BIZ UDPGothic">{t}</text>'
            if show and t == target:
                s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.6" fill="none" stroke="{RED}" stroke-width="1"/>'
        return svg(W_, H_, s, W_, fit=True)
    others = "・".join(dist)
    inst = f"「<b style='font-size:21pt;color:{RED}'>{target}</b>」を さがして 〇を つけましょう。（{others}は ちがいます）ぜんぶで いくつ？"
    def body(show):
        return grid(show) + f'<div class="cnt">「{target}」は ぜんぶで<span class="box">{k if show else ""}</span>こ</div>' + ("" if show else voice(f"「{target}」を 見[み]つけるたびに 小[ちい]さな 声[こえ]で「{target}」と 言[い]いましょう", 0))
    prob = page("注意", "さがして 〇", f"「{target}」を さがせ！", lv, inst, body(False), no)
    ans = page("注意", "さがして 〇", f"「{target}」を さがせ！", lv, "", body(True), no, answer=True)
    return [prob], [ans], {"kind": "sagashi", "target": target, "count": k}

def machigai2(lv, rng, no, scene=None):
    from scenes import SCENES
    scene = scene or rng.choice(list(SCENES))
    p, a, info = machigai(lv, rng, no, scene, foot=voice("見[み]つけた ところを 声[こえ]に 出[だ]して 言[い]って みましょう", 0))
    return p, a, info

KINDS2 = {"machigai": machigai2, "sagashi": sagashi2, "meiro": kotoba_meiro, "tentsunagi": tentsunagi, "kotobasagashi": kotobasagashi, "angou": angou2}
KIND_NAME2 = {"machigai": "まちがいさがし", "sagashi": "さがして〇", "meiro": "ことばめいろ", "tentsunagi": "てんつなぎ", "kotobasagashi": "ことばさがし", "angou": "あんごうとき"}
