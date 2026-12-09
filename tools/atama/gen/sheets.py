"""あたまの たいそう プリント：ページの 形と 5種類の 問題（3段階）。
   各 問題は (問題の ページ[], 答えの ページ[]) を 返す。答えは プログラムで 出す ので まちがえない。"""
import re, random, math
from icons import S, OR, RD, DR, YE, GR, BL, PK, CR, BR, PU, icon, svg_icon, glyph, NGLYPH, mascot, NAMES, KANA, FOODS, FOOD_GROUP
from scenes import SCENES

LV = {1: ("やさしい", "★☆☆"), 2: ("ふつう", "★★☆"), 3: ("むずかしい", "★★★")}
CAT = {"注意": ("#FFB547", "#FFF1DC"), "記憶": ("#F28DB5", "#FDE8F1"), "推理": ("#6DB86A", "#E6F4E2"), "見る力": ("#5FA8E8", "#E3F0FC"),
       "注意・見る力": ("#FFB547", "#FFF1DC"), "見る力・段取り": ("#5FA8E8", "#E3F0FC"), "推理・注意": ("#6DB86A", "#E6F4E2")}
CAT_R = {"注意": "注意[ちゅうい]", "記憶": "記憶[きおく]", "推理": "推理[すいり]", "見る力": "見[み]る力[ちから]", "段取り": "段取[だんど]り"}
RED = "#E5483F"

def rb(t):
    return re.sub(r"([一-龥々〆ヵヶ]+)\[([^\]]+)\]", r"<ruby>\1<rt>\2</rt></ruby>", t)
def plain(t):
    return re.sub(r"\[[^\]]+\]", "", t)

def page(cat, title, sub, lv, inst, body, no, answer=False, timer=True, extra=""):
    col, light = CAT[cat]
    chips = "".join(f'<span class="chip" style="background:{CAT[c][0] if c in CAT else col}">{rb(CAT_R.get(c, c))}</span>' for c in cat.split("・"))
    if answer:
        chips = f'<span class="chip" style="background:{RED}">こたえ</span>' + chips
    lvname, stars = LV[lv]
    meta = "" if answer else (f'<div class="meta"><span>なまえ<b class="ln" style="width:62mm"></b></span><span><b class="ln" style="width:10mm"></b>月[がつ]<b class="ln" style="width:10mm"></b>日[にち]</span>'
                              + (f'<span>かかった じかん<b class="ln" style="width:12mm"></b>分[ふん]</span>' if timer else "") + '</div>')
    ins = (f'<div class="inst">{mascot(17)}<div class="bub">{rb(inst)}</div></div>' if inst else "")
    return (f'<section class="page{" ans" if answer else ""}"><div class="hd" style="background:{light};border-color:{col}">{chips}'
            f'<div class="ttl">{rb(title)}<span class="sub">{rb(sub)}</span></div><div class="lv"><span class="st" style="color:{col}">{stars}</span>{lvname}</div></div>'
            f'{rb(meta)}{ins}<div class="body">{body}</div>{extra}'
            f'<div class="ft">あたまの たいそう　{no}　・　ことばの リハビリ デイサービス グリーン・グリーン{"　（スタッフ用）" if answer else ""}</div></section>')

CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; color: #2B3A55; font-family: 'BIZ UDPGothic', sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact }
ruby rt { font-size: 0.5em; font-weight: 400 }
.page { width: 210mm; height: 297mm; padding: 9mm 11mm 7mm; position: relative; overflow: hidden; page-break-after: always; display: flex; flex-direction: column; gap: 3mm }
.hd { display: flex; align-items: center; gap: 3mm; border: 1.2mm solid; border-radius: 6mm; padding: 2.5mm 4mm }
.chip { color: #fff; font-weight: 700; font-size: 11pt; border-radius: 4mm; padding: 1.2mm 3mm; white-space: nowrap; line-height: 1.5 }
.chip rt { color: #fff }
.ttl { flex: 1; font-family: 'Zen Maru Gothic', sans-serif; font-weight: 700; font-size: 25pt; line-height: 1.25 }
.ttl .sub { display: block; font-size: 13pt; font-weight: 700; opacity: .8; margin-top: .5mm }
.lv { text-align: center; font-size: 11pt; font-weight: 700; line-height: 1.2; white-space: nowrap }
.lv .st { display: block; font-size: 19pt; letter-spacing: 1px }
.meta { display: flex; gap: 7mm; font-size: 13pt; align-items: flex-end; padding: 0 2mm }
.meta .ln { display: inline-block; border-bottom: .5mm solid #2B3A55; height: 6mm; margin: 0 1.5mm }
.inst { display: flex; align-items: center; gap: 3mm }
.bub { position: relative; flex: 1; background: #fff; border: .7mm solid #2B3A55; border-radius: 5mm; padding: 2.4mm 4.5mm; font-size: 16pt; line-height: 1.75; font-weight: 700 }
.bub::before { content: ""; position: absolute; left: -3.2mm; top: 50%; margin-top: -2.4mm; border: 2.4mm solid transparent; border-right-color: #2B3A55; border-left: 0 }
.body { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3mm; min-height: 0 }
.ft { font-size: 8.5pt; color: #8A93A3; text-align: center }
.ans .hd { opacity: .95 }
.cnt { font-size: 16pt; font-weight: 700 }
.box { display: inline-block; width: 16mm; height: 11mm; border: .6mm solid #2B3A55; border-radius: 2mm; vertical-align: middle; margin: 0 1.5mm; text-align: center; font-size: 17pt; line-height: 10mm; color: #E5483F }
.tag { font-family: 'Zen Maru Gothic'; font-weight: 700; font-size: 12pt; background: #2B3A55; color: #fff; border-radius: 3mm; padding: .6mm 2.6mm; position: absolute; left: 2.5mm; top: 2.5mm }
.tag2 { font-family: 'Zen Maru Gothic'; font-weight: 700; font-size: 12pt; background: #2B3A55; color: #fff; border-radius: 3mm; padding: .6mm 2mm; align-self: flex-start; writing-mode: horizontal-tb; flex: none }
.note { font-size: 10.5pt; line-height: 1.6; color: #4A5568; border-top: .4mm dashed #A0AEC0; padding-top: 1.5mm }
"""

def svg(vb_w, vb_h, inner, w_mm, extra_style="", fit=False):
    if fit:  # 残りの 高さに あわせて ちぢむ（はみ出さない）
        return f'<svg viewBox="0 0 {vb_w} {vb_h}" style="flex:1 1 0;min-height:0;width:100%;max-width:{w_mm}mm;overflow:visible;{extra_style}">{inner}</svg>'
    return f'<svg viewBox="0 0 {vb_w} {vb_h}" style="width:{w_mm}mm;height:{w_mm * vb_h / vb_w:.1f}mm;overflow:visible;flex:none;{extra_style}">{inner}</svg>'

# =============== 1. まちがいさがし（注意・見る力） ===============
def machigai(lv, rng, no, scene="kotatsu", foot=""):
    name, fn, alts = SCENES[scene]
    need = {1: {1: 3}, 2: {1: 2, 2: 3}, 3: {1: 1, 2: 3, 3: 3}}[lv]
    pick, used = [], set()
    for d, k in need.items():
        cand = [a for a in alts if a[2] == d and a[0] not in used]
        rng.shuffle(cand)
        for a in cand:
            if k == 0: break
            pick.append(a); used.add(a[0]); k -= 1
    n = len(pick)
    alt = {a[0]: a[1] for a in pick}
    w = 140 if foot else 146
    box = 'style="flex:1 1 0;min-height:0;width:100%;display:flex;gap:2mm;justify-content:center;align-items:stretch"'
    top = f'<div {box}><span class="tag2">上[うえ]</span>{svg(600, 380, fn({}, f"{no}a"), w, "height:100%;flex:none;width:auto;max-width:none", )}</div>'
    bot = f'<div {box}><span class="tag2">下[した]</span>{svg(600, 380, fn(alt, f"{no}b"), w, "height:100%;flex:none;width:auto;max-width:none")}</div>'
    inst = f"上[うえ]の えと 下[した]の えで、ちがう ところが <b style='color:{RED};font-size:21pt'>{n}つ</b> あります。下[した]の えに 〇を つけましょう。"
    body = rb(top + bot) + f'<div class="cnt">みつけた かず<span class="box"></span>/ {n}</div>' + foot
    prob = page("注意・見る力", "まちがいさがし", f"「{name}」", lv, inst, body, no)
    circ = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{RED}" stroke-width="5"/><circle cx="{x + r * .72:.0f}" cy="{y - r * .72:.0f}" r="13" fill="{RED}"/><text x="{x + r * .72:.0f}" y="{y - r * .72 + 6:.0f}" font-size="17" font-weight="700" fill="#fff" text-anchor="middle" font-family="BIZ UDPGothic">{i + 1}</text>' for i, (_, _, _, lab, x, y, r) in enumerate(pick))
    lst = "".join(f'<div style="font-size:14pt;line-height:1.8"><b style="color:{RED}">{i + 1}</b>　{rb(lab)}　<span style="color:#718096;font-size:11pt">（{"ない" if v == "none" else "ちがう"}）</span></div>' for i, (_, v, _, lab, *_r) in enumerate(pick))
    abody = rb(f'<div style="display:flex;gap:2mm"><span class="tag2">下[した]</span>{svg(600, 380, fn(alt, f"{no}c") + circ, 160)}</div>') + f'<div style="columns:2;column-gap:12mm">{lst}</div>'
    ans = page("注意・見る力", "まちがいさがし", f"「{name}」", lv, "", abody, no, answer=True)
    return [prob], [ans], {"kind": "machigai", "scene": scene, "diffs": [p[3] for p in pick]}

# =============== 2. さがして〇（注意：抹消） ===============
def sagashi(lv, rng, no, foot=""):
    if lv == 1:
        cols, rows, targets, dist, rot = 5, 6, [("daruma", {})], ["mikan", "koma", "suzu", "tako", "ume"], 10
        tcount = {0: rng.randint(6, 8)}; title = "だるまを さがせ！"
    elif lv == 2:
        cols, rows, targets, dist, rot = 7, 8, [("mikan", {}), ("suzu", {})], ["ringo", "ume", "koma", "daruma", "tamago", "tomato"], 14
        tcount = {0: rng.randint(6, 9), 1: rng.randint(5, 8)}; title = "みかんと すずを さがせ！"
    else:
        cols, rows, targets, dist, rot = 9, 10, [("mikan", {"leaf": True})], [("mikan", {"leaf": False})] * 4 + ["ringo", "tomato", "suzu", "ume"], 28
        tcount = {0: rng.randint(10, 13)}; title = "はっぱの ある みかんを さがせ！"
    N = cols * rows
    cells = []
    for ti, k in tcount.items():
        cells += [(targets[ti][0], targets[ti][1], ti)] * k
    while len(cells) < N:
        d = rng.choice(dist)
        cells.append((d[0], d[1], -1) if isinstance(d, tuple) else (d, {}, -1))
    rng.shuffle(cells)
    # 同じ ものが 3つ 横に 続かない ように 少し まぜる
    W_, H_ = 186, 178
    cw, ch = W_ / cols, H_ / rows; sz = min(cw, ch) * (0.74 if lv < 3 else 0.8)
    inner, ainner = "", ""
    for i, (nm, kw, ti) in enumerate(cells):
        c, r = i % cols, i // cols
        x = c * cw + (cw - sz) / 2 + rng.uniform(-0.12, 0.12) * cw
        y = r * ch + (ch - sz) / 2 + rng.uniform(-0.12, 0.12) * ch
        g = icon(nm, x, y, sz, rot=rng.uniform(-rot, rot), **kw)
        inner += g; ainner += g
        if ti >= 0:
            ainner += f'<circle cx="{x + sz / 2:.1f}" cy="{y + sz / 2:.1f}" r="{sz * .62:.1f}" fill="none" stroke="{RED}" stroke-width="{max(.8, sz * .07):.2f}"/>'
    tshow = "".join(f'<span style="display:inline-flex;align-items:center;gap:1mm;background:#FFF;border:.6mm solid #2B3A55;border-radius:3mm;padding:.5mm 2mm;margin:0 1mm">{svg_icon(t[0], 13, **t[1])}</span>' for t in targets)
    inst = (f"{tshow} と おなじ えを さがして、〇を つけましょう。" + ("<br><span style='font-size:13pt'>（はっぱの ない みかんは ちがいます）</span>" if lv == 3 else ""))
    cnt = "".join(f'<span class="cnt" style="margin:0 4mm">{svg_icon(t[0], 10, **t[1])}<span class="box"></span>こ</span>' for t in targets)
    body = svg(W_, H_, inner, W_, fit=True) + f'<div>ぜんぶで いくつ？ {cnt}</div>' + foot
    prob = page("注意", "さがして 〇", title, lv, inst, body, no)
    acnt = "".join(f'<span class="cnt" style="margin:0 4mm">{svg_icon(t[0], 10, **t[1])}<span class="box">{tcount[i]}</span>こ</span>' for i, t in enumerate(targets))
    ans = page("注意", "さがして 〇", title, lv, "", svg(W_, H_, ainner, W_, fit=True) + f'<div>{acnt}</div>', no, answer=True)
    return [prob], [ans], {"kind": "sagashi", "counts": list(tcount.values())}

# =============== 3. めいろ（見る力・段取り） ===============
def _maze(cw, chh, rng):
    walls = {(x, y): {"N": 1, "S": 1, "E": 1, "W": 1} for x in range(cw) for y in range(chh)}
    D = {"N": (0, -1, "S"), "S": (0, 1, "N"), "E": (1, 0, "W"), "W": (-1, 0, "E")}
    st, seen = [(0, 0)], {(0, 0)}
    while st:
        x, y = st[-1]
        nb = [(d, x + dx, y + dy, o) for d, (dx, dy, o) in D.items() if (x + dx, y + dy) in walls and (x + dx, y + dy) not in seen]
        if not nb: st.pop(); continue
        d, nx, ny, o = rng.choice(nb)
        walls[(x, y)][d] = 0; walls[(nx, ny)][o] = 0; seen.add((nx, ny)); st.append((nx, ny))
    return walls, D
def _path(walls, D, a, b):
    prev, q = {a: None}, [a]
    while q:
        c = q.pop(0)
        if c == b: break
        for d, (dx, dy, o) in D.items():
            n = (c[0] + dx, c[1] + dy)
            if n in walls and not walls[c][d] and n not in prev: prev[n] = c; q.append(n)
    p, c = [], b
    while c is not None: p.append(c); c = prev[c]
    return p[::-1]
def meiro(lv, rng, no):
    cw, chh = {1: (6, 7), 2: (10, 12), 3: (13, 16)}[lv]
    W_ = 176; c = min(W_ / cw, 160 / chh); mw, mh = cw * c, chh * c
    top = 20; H_ = mh + 42
    ox = (W_ - mw) / 2
    walls, D = _maze(cw, chh, rng)
    start, goal = (0, 0), (cw - 1, chh - 1)
    walls[start]["N"] = 0; walls[goal]["S"] = 0
    main = _path(walls, D, start, goal)
    bell = None
    if lv == 3:
        mset = set(main)
        # 本道から 分かれて いる 所（遠すぎない）
        far = [k for k in walls if k not in mset and 6 <= len(_path(walls, D, k, main[len(main) // 2])) and min(len(_path(walls, D, k, m)) for m in main[::3]) >= 5]
        bell = rng.choice(far) if far else rng.choice([k for k in walls if k not in mset])
        route = _path(walls, D, start, bell) + _path(walls, D, bell, goal)[1:]
    else:
        route = main
    sw = max(1.1, c * 0.11)
    lines = []
    for (x, y), w in walls.items():
        X, Y = ox + x * c, top + y * c
        if w["N"]: lines.append(f"M{X:.2f} {Y:.2f} L{X + c:.2f} {Y:.2f}")
        if w["W"]: lines.append(f"M{X:.2f} {Y:.2f} L{X:.2f} {Y + c:.2f}")
        if w["S"] and y == chh - 1: lines.append(f"M{X:.2f} {Y + c:.2f} L{X + c:.2f} {Y + c:.2f}")
        if w["E"] and x == cw - 1: lines.append(f"M{X + c:.2f} {Y:.2f} L{X + c:.2f} {Y + c:.2f}")
    floor = f'<rect x="{ox}" y="{top}" width="{mw}" height="{mh}" fill="#F4FAFF" rx="2"/>'
    wl = f'<path d="{" ".join(lines)}" stroke="#2B3A55" stroke-width="{sw:.2f}" stroke-linecap="round" fill="none"/>'
    deco = icon("yukidaruma", ox - 2, 0, 21) + icon("ie", ox + mw - c / 2 - 12, top + mh + 1, 24)
    deco += f'<text x="{ox + 22}" y="13" font-size="6" font-weight="700" fill="#2B3A55" font-family="Zen Maru Gothic">スタート</text><text x="{ox + mw - c / 2 - 30}" y="{top + mh + 15}" font-size="6" font-weight="700" fill="#2B3A55" font-family="Zen Maru Gothic" text-anchor="end">ゴール</text>'
    arrow = f'<path d="M{ox + c / 2:.1f} {top - 6} L{ox + c / 2:.1f} {top + 2}" stroke="{RED}" stroke-width="1.6" stroke-linecap="round"/><path d="M{ox + c / 2 - 2.5:.1f} {top - 1} L{ox + c / 2:.1f} {top + 2.5} L{ox + c / 2 + 2.5:.1f} {top - 1}" fill="none" stroke="{RED}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    if bell:
        bs = c * 0.8
        deco += f'<circle cx="{ox + bell[0] * c + c / 2:.1f}" cy="{top + bell[1] * c + c / 2:.1f}" r="{c * .46:.1f}" fill="#FFF3B0"/>' + icon("suzu", ox + bell[0] * c + (c - bs) / 2, top + bell[1] * c + (c - bs) / 2, bs)
    pts = [(ox + x * c + c / 2, top + y * c + c / 2) for x, y in route]
    pts = [(pts[0][0], top - 2)] + pts + [(pts[-1][0], top + mh + 2)]
    rp = f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{RED}" stroke-width="{c * .28:.2f}" stroke-linejoin="round" stroke-linecap="round" opacity=".75"/>'
    if lv == 3:
        inst = "雪[ゆき]だるまくんが <b>すず</b>を ひろってから、おうちに かえります。みちを えんぴつで なぞりましょう。"
    else:
        inst = "雪[ゆき]だるまくんが おうちに かえります。スタートから ゴールまで、みちを えんぴつで なぞりましょう。"
    sub = "すずを ひろって おうちへ" if lv == 3 else "雪[ゆき]だるまくん、おうちへ かえろう"
    prob = page("見る力・段取り", "めいろ", sub, lv, inst, svg(W_, H_, floor + wl + deco + arrow, W_), no)
    ans = page("見る力・段取り", "めいろ", sub, lv, "", svg(W_, H_, floor + rp + wl + deco, W_), no, answer=True)
    return [prob], [ans], {"kind": "meiro", "size": [cw, chh], "bell": bell}

# =============== 4. 暗号とき（推理・注意） ===============
WORDS2 = ["こたつ", "ゆきだるま", "おおみそか", "としこし", "はつもうで", "おぞうに", "かどまつ", "てぶくろ", "すいせん", "かるた", "たこあげ", "すごろく", "ふくわらい", "はねつき", "かがみもち", "おせち", "ふゆやすみ", "やきいも"]
RIDDLES = [("パンは パンでも たべられない パンは なあに", "フライパン"), ("とっても とっても へらない ものは なあに", "とし（年[とし]）"),
           ("さかさまに すると かるく なる どうぶつは なあに", "いるか（さかさまに すると「かるい」）"), ("うえは おおみず したは おおかじ なあに", "おふろ")]
def angou(lv, rng, no):
    if lv == 1:
        qs = rng.sample([k for k in KANA if len(KANA[k]) <= 3], 3)
        words = [KANA[k] for k in qs]; extra = 2
    elif lv == 2:
        words = rng.sample([w for w in WORDS2 if len(w) <= 5], 3); extra = 3
    else:
        rid = rng.choice(RIDDLES); words = rid[0].split(" "); extra = 4
    chars = []
    for w in words:
        for ch in w:
            if ch not in chars: chars.append(ch)
    pool = [c for c in "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん" if c not in chars]
    keych = chars + rng.sample(pool, extra)
    rng.shuffle(keych)
    gid = rng.sample(range(NGLYPH), len(keych))
    gm = dict(zip(keych, gid))
    gs = {1: 16, 2: 14, 3: 11}[lv]
    keycells = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;border:.5mm solid #2B3A55;border-radius:2mm;background:#fff;padding:.8mm 1mm;min-width:{gs + 3}mm">{glyph(gm[ch], gs)}<div style="font-size:{15 if lv < 3 else 14}pt;font-weight:700;line-height:1.25">{ch}</div></div>' for ch in keych)
    keybox = f'<div style="border:.8mm solid #6DB86A;background:#EFF8EC;border-radius:4mm;padding:2mm 3mm;width:100%"><div style="font-weight:700;font-size:13pt;margin-bottom:1.5mm">あんごうの ひょう</div><div style="display:flex;flex-wrap:wrap;gap:1.6mm;justify-content:center">{keycells}</div></div>'
    def coded(w, show):
        return "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:1mm">{glyph(gm[ch], gs + 2)}<div style="width:{gs + 3}mm;height:{gs + 3}mm;border:.6mm solid #2B3A55;border-radius:2mm;background:#fff;font-size:{gs + 6}pt;font-weight:700;color:{RED};display:flex;align-items:center;justify-content:center">{ch if show else ""}</div></div>' for ch in w)
    def body_for(show):
        if lv == 1:
            rows = ""
            for i, (k, w) in enumerate(zip(qs, words)):
                others = rng.sample([x for x in KANA if x != k], 2) if not show else ch_cache[i]
                if not show: ch_cache.append(others)
                opts = [k] + others
                rng2 = random.Random(f"{no}-{i}"); rng2.shuffle(opts)
                pics = "".join(f'<div style="border:.6mm solid {RED if (show and o == k) else "#CBD5E0"};border-radius:50%;padding:1mm;{"box-shadow:0 0 0 1mm " + RED if (show and o == k) else ""}">{svg_icon(o, 15)}</div>' for o in opts)
                rows += f'<div style="display:flex;align-items:center;gap:4mm;width:100%;border-bottom:.4mm dashed #CBD5E0;padding:2mm 0"><b style="font-size:18pt">{"①②③"[i]}</b><div style="display:flex;gap:2mm">{coded(w, show)}</div><div style="font-size:20pt">→</div><div style="display:flex;gap:3mm">{pics}</div></div>'
            return keybox + rows
        if lv == 2:
            rows = "".join(f'<div style="display:flex;align-items:center;gap:4mm;width:100%;padding:2.5mm 0;border-bottom:.4mm dashed #CBD5E0"><b style="font-size:18pt">{"①②③"[i]}</b><div style="display:flex;gap:2mm;flex-wrap:wrap">{coded(w, show)}</div></div>' for i, w in enumerate(words))
            return keybox + rows
        lines = "".join(f'<div style="display:flex;gap:1.6mm;margin:0 0 3mm 0;padding:1.5mm 2mm;border:.4mm solid #CBD5E0;border-radius:3mm;background:#FAFBFC">{coded(w, show)}</div>' for w in words)
        return (keybox + f'<div style="display:flex;flex-wrap:wrap;column-gap:5mm;justify-content:flex-start;width:100%;padding:2mm 0">{lines}</div><div style="font-size:11pt;color:#718096;width:100%;margin-top:-2mm">（わくの ひとまとまりが ひとつの ことばです）</div>'
                + f'<div style="font-size:17pt;font-weight:700;display:flex;align-items:center;gap:3mm;width:100%">なぞなぞの こたえは？<div style="flex:1;height:14mm;border:.7mm solid #2B3A55;border-radius:3mm;background:#fff;color:{RED};display:flex;align-items:center;padding-left:4mm">{rb(rid[1]) if show else ""}</div></div>')
    ch_cache = []
    if lv == 1:
        inst = "ひょうを 見て、きごうを ひらがなに しましょう。あう えに 〇を つけましょう。"
    elif lv == 2:
        inst = "ひょうを 見て、きごうを ひらがなに なおしましょう。お正月[しょうがつ]や 冬[ふゆ]の ことばが かくれて います。"
    else:
        inst = "あんごうで なぞなぞが 書[か]いて あります。ひらがなに なおして、なぞなぞに こたえましょう。"
    sub = {1: "かくれた ものは なあに？", 2: "冬[ふゆ]の ことばを とけ！", 3: "あんごうの なぞなぞ"}[lv]
    prob = page("推理・注意", "あんごう とき", sub, lv, inst, body_for(False), no)
    ans = page("推理・注意", "あんごう とき", sub, lv, "", body_for(True), no, answer=True)
    return [prob], [ans], {"kind": "angou", "words": words}

# =============== 5. おぼえて こたえよう（記憶） ===============
def kioku(lv, rng, no):
    n, m = {1: (3, 8), 2: (5, 12), 3: (7, 16)}[lv]
    if lv == 3:
        memo = rng.sample(FOODS, n); shelf = FOODS[:]
    else:
        shelf = rng.sample(FOODS, m); memo = rng.sample(shelf, n)
    rng.shuffle(shelf)
    isz = {1: 30, 2: 24, 3: 19}[lv]
    rows = "".join(f'<div style="display:flex;align-items:center;gap:5mm;border-bottom:.5mm dashed #E2B8C9;padding:{1.2 if lv == 3 else 2}mm 0">{svg_icon(k, isz)}<span style="font-size:{26 if lv < 3 else 22}pt;font-weight:700">{rb(NAMES[k])}</span></div>' for k in memo)
    memo_box = (f'<div style="width:118mm;background:#FFFBEA;border:.8mm solid #2B3A55;border-radius:4mm;padding:4mm 8mm 6mm;box-shadow:2mm 2mm 0 #F2D27A;position:relative">'
                f'<div style="position:absolute;top:-5mm;left:50%;margin-left:-15mm;width:30mm;height:9mm;background:#F9A8C9;opacity:.85;transform:rotate(-3deg);border-radius:1mm"></div>'
                f'<div style="font-family:Zen Maru Gothic;font-weight:700;font-size:20pt;text-align:center;margin:1mm 0 2mm">かいもの メモ</div>{rows}</div>')
    staff = ('<div class="note" style="width:100%">スタッフの方へ：メモを 1分 ほど 見て もらい、紙を うらがえして 次の 紙で こたえます。'
             'すぐ こたえる ほかに、間に 1〜2分 ほかの 話を はさむと むずかしく なります（遅延再生）。</div>')
    p1 = page("記憶", "おつかい メモを おぼえよう", "① メモを おぼえる", lv,
              f"おつかいに 行[い]きます。メモの <b style='color:{RED}'>{n}こ</b>を よく 見て おぼえましょう。おぼえたら 紙を うらがえして ください。", memo_box, no, timer=False, extra=staff)
    cols = 4
    cell = 186 / cols
    def shelfsvg(show):
        rws = math.ceil(len(shelf) / cols); ch = 42 if lv < 3 else 40
        H_ = rws * ch + 6
        s = ""
        for r in range(rws):
            y = r * ch + ch - 6
            s += f'<rect x="2" y="{y}" width="182" height="4" rx="1" fill="#C98A4B" stroke="#2B3A55" stroke-width=".8"/>'
        for i, k in enumerate(shelf):
            c, r = i % cols, i // cols
            sz = 24 if lv < 3 else 22
            x = c * cell + (cell - sz) / 2; y = r * ch + 1
            s += icon(k, x, y, sz)
            s += f'<text x="{c * cell + cell / 2:.1f}" y="{y + sz + 7:.1f}" font-size="6.2" font-weight="700" text-anchor="middle" fill="#2B3A55" font-family="BIZ UDPGothic">{plain(NAMES[k])}</text>'
            if show and k in memo:
                s += f'<circle cx="{x + sz / 2:.1f}" cy="{y + sz / 2 + 2:.1f}" r="{sz * .68:.1f}" fill="none" stroke="{RED}" stroke-width="1.6"/>'
                if lv == 3:
                    s += f'<circle cx="{x + sz + 2:.1f}" cy="{y + 3:.1f}" r="4.2" fill="{RED}"/><text x="{x + sz + 2:.1f}" y="{y + 5.3:.1f}" font-size="6" font-weight="700" fill="#fff" text-anchor="middle" font-family="BIZ UDPGothic">{memo.index(k) + 1}</text>'
        return svg(186, H_, s, 186)
    inst2 = "メモに あった ものに 〇を つけましょう。" + ("<br><span style='font-size:13pt'>できたら メモの じゅんばんも 1・2・3… と 書[か]きましょう。</span>" if lv == 3 else "")
    shop = '<div style="font-family:Zen Maru Gothic;font-weight:700;font-size:16pt;background:#FDE8F1;border:.7mm solid #F28DB5;border-radius:3mm;padding:1mm 6mm">グリーンマート</div>'
    p2 = page("記憶", "おつかい メモを おぼえよう", "② お店[みせ]で えらぶ", lv, inst2,
              shop + shelfsvg(False) + f'<div class="cnt">〇の かず<span class="box"></span>こ</div>', no, timer=False)
    memo_list = "、".join(f"{i + 1} {plain(NAMES[k])}" for i, k in enumerate(memo))
    ans = page("記憶", "おつかい メモを おぼえよう", "② お店[みせ]で えらぶ", lv, "", shop + shelfsvg(True) + f'<div style="font-size:14pt">メモ：{memo_list}（{n}こ）</div>', no, answer=True)
    return [p1, p2], [ans], {"kind": "kioku", "memo": memo}

KINDS = {"machigai": machigai, "sagashi": sagashi, "meiro": meiro, "angou": angou, "kioku": kioku}
KIND_NAME = {"machigai": "まちがいさがし", "sagashi": "さがして〇", "meiro": "めいろ", "angou": "あんごうとき", "kioku": "おぼえてこたえよう"}
