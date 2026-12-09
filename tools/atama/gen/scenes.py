"""まちがいさがしの 場面。部品ごとに「元」と「かえた 形」を 持つ。
   かえる ときは 色だけで なく 形・数・ある／ない（白黒で 印刷しても わかる）。
   ALT = [(部品, かえ方, 難しさ 1=はっきり 2=ふつう 3=こまかい, 答えの ことば, 〇の 中心x, y, 半径)]"""
import math
from icons import S, OR, RD, DR, YE, GR, BL, PK, CR, BR, PU, W, ICONS, mascot_g

def _ic(name, x, y, size, **kw):
    return f'<g transform="translate({x} {y}) scale({size / 100})">{ICONS[name](**kw)}</g>'

# ---------------- こたつの へや ----------------
def kotatsu_room(alt, uid):
    a = lambda part: alt.get(part)
    s = f'<rect x="0" y="0" width="600" height="252" fill="#FFF4E0"/><rect x="0" y="250" width="600" height="130" fill="#EADFAE"/>'
    s += "".join(f'<path d="M{x} 252 L{x} 380" stroke="#CDBF85" stroke-width="3"/>' for x in (150, 300, 450)) + '<path d="M0 316 L600 316" stroke="#CDBF85" stroke-width="3"/>'
    s += f'<path d="M0 250 L600 250" {W}/>'
    # まど（雪の 外）
    s += f'<rect x="30" y="28" width="150" height="112" fill="#CFE8FF" {W}/><path d="M30 118 C70 100 120 112 180 100 L180 140 L30 140Z" fill="#FFFFFF" stroke="none"/>'
    s += "".join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#FFFFFF" stroke="#8FB3D9" stroke-width="1.5"/>' for x, y in [(52, 48), (90, 60), (140, 44), (66, 86), (118, 84), (160, 70), (100, 40)])
    s += f'<rect x="30" y="28" width="150" height="112" fill="none" {W}/><path d="M105 28 L105 140 M30 84 L180 84" {W}/>'
    if a("curtain") != "none":
        s += f'<path d="M172 22 L200 22 C196 60 204 110 196 150 L172 150Z" fill="{PK}" {W}/><path d="M180 30 C178 70 184 110 180 146 M190 30 C188 70 194 110 190 146" fill="none" stroke="#E27FA6" stroke-width="2.5"/>'
        s += f'<path d="M168 22 L206 22" {W}/>'
    # 時計
    s += f'<circle cx="244" cy="70" r="30" fill="#FFFFFF" {W}/>' + "".join(f'<circle cx="{244 + 23 * math.cos(math.radians(t)):.1f}" cy="{70 + 23 * math.sin(math.radians(t)):.1f}" r="2.2" fill="{S}"/>' for t in range(0, 360, 30))
    hr = 30 if a("clock") == "hand" else 0  # 3時 → 4時
    ang = math.radians(hr)
    s += f'<path d="M244 70 L244 50" {W}/><path d="M244 70 L{244 + 15 * math.cos(ang):.1f} {70 + 15 * math.sin(ang):.1f}" {W} stroke-width="5"/><circle cx="244" cy="70" r="3.5" fill="{S}"/>'
    # でんき
    cord = 64 if a("lamp") == "cord" else 38
    s += f'<path d="M305 0 L305 {cord}" {W}/>'
    if a("lamp") == "shape":
        s += f'<path d="M275 {cord + 30} C275 {cord - 6} 335 {cord - 6} 335 {cord + 30}Z" fill="{YE}" {W}/>'
    else:
        s += f'<path d="M290 {cord} L320 {cord} L337 {cord + 30} L273 {cord + 30}Z" fill="{YE}" {W}/>'
    s += f'<circle cx="305" cy="{cord + 36}" r="6" fill="#FFFFFF" {W}/>'
    # カレンダー
    if a("calendar") != "none":
        s += f'<rect x="352" y="30" width="72" height="92" fill="#FFFFFF" {W}/><rect x="352" y="30" width="72" height="20" fill="{RD}" {W}/>'
        cells = [(362 + 14 * i, 60 + 14 * j) for j in range(4) for i in range(4)]
        mark = 9 if a("calendar") == "mark" else 6
        for k, (x, y) in enumerate(cells):
            s += f'<rect x="{x}" y="{y}" width="8" height="8" fill="{GY_}" />'
            if k == mark:
                s += f'<circle cx="{x + 4}" cy="{y + 4}" r="8" fill="none" stroke="{DR}" stroke-width="3"/>'
    # たな
    s += f'<rect x="440" y="118" width="148" height="10" fill="{BR}" {W}/><path d="M456 128 L456 144 L470 128 M572 128 L572 144 L558 128" {W} fill="none"/>'
    if a("daruma") != "none":
        s += _ic("daruma", 448, 62, 56, eyes=(1 if a("daruma") == "eye" else 2))
    if a("mochi") != "none":
        s += _ic("mochi", 518, 58, 60, orange=(a("mochi") != "orange"))
    # 植木
    if True:
        leaves = [(-1, 0), (1, 0), (0, 1)] if a("plant") != "leaf" else [(-1, 0), (1, 0)]
        for side, up in leaves:
            if up:
                s += f'<path d="M90 216 C84 196 86 176 90 166 C96 178 98 198 90 216Z" fill="{GR}" {W}/>'
            else:
                s += f'<path d="M90 216 C{90 + side * 30} 206 {90 + side * 40} 186 {90 + side * 36} 176 C{90 + side * 20} 184 {90 + side * 6} 200 90 216Z" fill="#6DB86A" {W}/>'
        if a("plant") != "flower":
            s += f'<path d="M90 166 L90 158" {W}/>' + "".join(f'<circle cx="{90 + 9 * math.cos(math.radians(-90 + 72 * i)):.1f}" cy="{150 + 9 * math.sin(math.radians(-90 + 72 * i)):.1f}" r="6.5" fill="{PK}" {W}/>' for i in range(5)) + f'<circle cx="90" cy="150" r="4.5" fill="{YE}" stroke="{S}" stroke-width="2"/>'
        s += f'<path d="M64 214 L116 214 L108 250 L72 250Z" fill="#E8915B" {W}/>'
    # こたつ
    s += f'<defs><clipPath id="fu{uid}"><path d="M160 192 L440 192 L458 302 Q300 318 142 302Z"/></clipPath></defs>'
    s += f'<path d="M160 192 L440 192 L458 302 Q300 318 142 302Z" fill="#F7B6B6"/>'
    if a("futon") == "stripe":
        s += f'<g clip-path="url(#fu{uid})">' + "".join(f'<rect x="{x}" y="190" width="14" height="130" fill="#FFFFFF"/>' for x in range(150, 460, 36)) + '</g>'
    else:
        s += f'<g clip-path="url(#fu{uid})">' + "".join(f'<circle cx="{x + (18 if (y // 30) % 2 else 0)}" cy="{y}" r="6" fill="#FFFFFF"/>' for y in range(206, 316, 30) for x in range(160, 460, 36)) + '</g>'
    s += f'<path d="M160 192 L440 192 L458 302 Q300 318 142 302Z" fill="none" {W}/><rect x="146" y="176" width="308" height="18" rx="3" fill="{BR}" {W}/>'
    # みかんの かご
    n = 2 if a("mikan") == "two" else 3
    for x, y in [(206, 150), (246, 150), (226, 140)][:n] if n == 3 else [(206, 150), (246, 150)]:
        s += f'<circle cx="{x}" cy="{y}" r="14" fill="{OR}" {W}/><path d="M{x} {y - 14} L{x + 2} {y - 19}" {W}/>'
    s += f'<path d="M190 156 L262 156 L254 176 L198 176Z" fill="#E8B96A" {W}/><path d="M200 166 L252 166" stroke="{S}" stroke-width="2"/>'
    # 湯のみ
    s += _ic("yunomi", 350, 122, 58, steam=(a("yunomi") != "steam"))
    # ねこ
    if a("cat") != "none":
        if a("cat") == "tail":
            s += f'<path d="M560 330 C580 316 584 294 572 282" fill="none" stroke="{S}" stroke-width="10" stroke-linecap="round"/><path d="M560 330 C580 316 584 294 572 282" fill="none" stroke="#D5D8DE" stroke-width="5" stroke-linecap="round"/>'
        else:
            s += f'<path d="M558 338 C582 344 588 360 566 362" fill="none" stroke="{S}" stroke-width="10" stroke-linecap="round"/><path d="M558 338 C582 344 588 360 566 362" fill="none" stroke="#D5D8DE" stroke-width="5" stroke-linecap="round"/>'
        s += f'<ellipse cx="512" cy="336" rx="52" ry="22" fill="#D5D8DE" {W}/><path d="M498 318 C502 330 500 344 494 354 M520 316 C524 330 522 344 516 356" fill="none" stroke="#A9AEB8" stroke-width="3"/>'
        s += f'<path d="M448 316 L450 296 L462 308Z M470 306 L482 294 L484 314Z" fill="#D5D8DE" {W}/><circle cx="466" cy="326" r="20" fill="#D5D8DE" {W}/>'
        s += f'<path d="M454 324 C457 328 461 328 464 324 M470 324 C473 328 477 328 480 324" fill="none" stroke="{S}" stroke-width="2.5" stroke-linecap="round"/><path d="M464 334 L468 336 L472 334" fill="none" stroke="{S}" stroke-width="2"/>'
    # ざぶとん
    if a("zabuton") != "none":
        s += f'<rect x="28" y="306" width="120" height="52" rx="16" fill="{BL}" {W}/><path d="M50 332 L126 332" stroke="#6FA8E0" stroke-width="3"/>'
        s += "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{YE}" stroke="{S}" stroke-width="2"/>' for x, y in [(30, 308), (146, 308), (30, 356), (146, 356)])
    s += f'<rect x="2" y="2" width="596" height="376" rx="10" fill="none" {W}/>'
    return s
GY_ = "#C9CED6"
ALT_KOTATSU = [
    ("curtain", "none", 1, "カーテン", 186, 86, 70),
    ("calendar", "none", 1, "カレンダー", 388, 76, 58),
    ("daruma", "none", 1, "だるま", 476, 90, 38),
    ("mochi", "none", 1, "かがみもち", 548, 88, 38),
    ("cat", "none", 1, "ねこ", 512, 330, 76),
    ("zabuton", "none", 1, "ざぶとん", 88, 332, 70),
    ("mochi", "orange", 2, "かがみもちの みかん", 548, 64, 24),
    ("futon", "stripe", 2, "こたつ ぶとんの もよう", 300, 255, 70),
    ("mikan", "two", 2, "みかんの かず", 226, 150, 34),
    ("yunomi", "steam", 2, "湯のみの ゆげ", 379, 134, 26),
    ("cat", "tail", 2, "ねこの しっぽ", 572, 330, 38),
    ("lamp", "shape", 2, "でんきの かさ", 305, 60, 40),
    ("plant", "flower", 2, "うえきの はな", 90, 150, 22),
    ("clock", "hand", 3, "とけいの はり", 244, 70, 36),
    ("calendar", "mark", 3, "カレンダーの しるし", 388, 88, 40),
    ("daruma", "eye", 3, "だるまの 目", 476, 86, 32),
    ("lamp", "cord", 3, "でんきの ひも", 305, 40, 34),
    ("plant", "leaf", 3, "うえきの はっぱ", 90, 196, 30),
]

# ---------------- 冬の 公園（雪あそび） ----------------
def winter_park(alt, uid):
    a = lambda part: alt.get(part)
    s = f'<rect x="0" y="0" width="600" height="380" fill="#DDEFFF"/><path d="M0 250 C140 220 300 236 420 224 C500 218 560 226 600 232 L600 380 L0 380Z" fill="#FFFFFF" {W}/>'
    # 山
    s += f'<path d="M300 236 L392 120 L470 226" fill="#B9D7EF" {W}/><path d="M368 150 L392 120 L414 148 L402 144 L392 154 L380 144Z" fill="#FFFFFF" {W}/>'
    if a("mount2") != "none":
        s += f'<path d="M430 228 L500 150 L580 232" fill="#C7E0F4" {W}/><path d="M484 168 L500 150 L518 170 L508 166 L500 174 L492 166Z" fill="#FFFFFF" {W}/>'
    # 太陽
    rays = 8 if a("sun") != "rays" else 6
    s += f'<circle cx="80" cy="70" r="30" fill="{YE}" {W}/>' + "".join(f'<path d="M{80 + 40 * math.cos(math.radians(360 / rays * i)):.1f} {70 + 40 * math.sin(math.radians(360 / rays * i)):.1f} L{80 + 52 * math.cos(math.radians(360 / rays * i)):.1f} {70 + 52 * math.sin(math.radians(360 / rays * i)):.1f}" {W}/>' for i in range(rays))
    # 雲
    if a("cloud") != "none":
        s += f'<path d="M190 70 C176 70 176 50 192 50 C196 34 222 32 228 46 C244 40 256 56 246 68 C250 74 244 80 236 78 L196 78 C188 80 184 74 190 70Z" fill="#FFFFFF" {W}/>'
    # 鳥
    birds = [(250, 110), (280, 96), (300, 120)] if a("bird") != "two" else [(250, 110), (280, 96)]
    s += "".join(f'<path d="M{x - 10} {y} C{x - 6} {y - 7} {x - 2} {y - 7} {x} {y} C{x + 2} {y - 7} {x + 6} {y - 7} {x + 10} {y}" fill="none" {W}/>' for x, y in birds)
    # 木
    s += f'<rect x="512" y="150" width="20" height="90" fill="{BR}" {W}/><path d="M522 40 L582 152 L462 152Z" fill="#6DB86A" {W}/><path d="M522 40 L562 116 L482 116Z" fill="#8CCB7E" {W}/>'
    if a("tree") != "snow":
        s += f'<path d="M500 112 C510 104 530 104 544 112 C536 108 520 108 500 112Z M478 150 C500 140 540 140 566 150" fill="#FFFFFF" {W}/>'
    if a("star") != "none":
        s += f'<path d="M522 30 L527 41 L539 42 L530 50 L533 62 L522 56 L511 62 L514 50 L505 42 L517 41Z" fill="{YE}" {W}/>'
    # 雪だるま
    if a("snowman") != "none":
        s += f'<circle cx="150" cy="300" r="44" fill="#FFFFFF" {W}/><circle cx="150" cy="232" r="32" fill="#FFFFFF" {W}/>'
        if a("snowman") != "bucket":
            s += f'<path d="M124 210 L132 186 L168 186 L176 210Z" fill="{BL}" {W}/>'
        s += f'<circle cx="139" cy="228" r="4" fill="{S}"/><circle cx="161" cy="228" r="4" fill="{S}"/><path d="M150 236 L172 242 L150 244Z" fill="{OR}" {W}/>'
        btn = [(150, 286), (150, 306), (150, 326)] if a("snowman") != "button" else [(150, 286), (150, 306)]
        s += "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{S}"/>' for x, y in btn)
        arm = "M190 286 L226 258 M214 266 L222 252" if a("snowman") != "arm" else "M190 296 L226 310 M214 305 L224 296"
        s += f'<path d="M110 286 L76 262 M88 270 L80 256" {W} fill="none"/><path d="{arm}" {W} fill="none"/>'
    # そり
    if a("sled") != "none":
        s += f'<path d="M290 330 L390 330 L398 318" fill="none" {W}/><rect x="300" y="300" width="84" height="22" rx="4" fill="{RD}" {W}/><path d="M310 322 L310 330 M374 322 L374 330" {W}/>'
        if a("sled") != "rope":
            s += f'<path d="M384 306 C410 300 420 320 440 312" fill="none" stroke="{BR}" stroke-width="4" stroke-linecap="round"/>'
    # 手ぶくろ（雪の 上）
    if a("glove") != "none":
        s += _ic("tebukuro", 40, 300, 56)
    # 足あと
    n = 5 if a("steps") != "fewer" else 3
    s += "".join(f'<ellipse cx="{230 + 26 * i}" cy="{360 - (i % 2) * 14}" rx="7" ry="10" fill="#C9D9EA"/>' for i in range(n))
    # 雪
    flakes = [(30, 150), (120, 140), (260, 170), (350, 70), (440, 90), (590, 100), (60, 200), (220, 30)]
    if a("flake") == "fewer": flakes = flakes[:5]
    s += "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#FFFFFF" stroke="#8FB3D9" stroke-width="1.5"/>' for x, y in flakes)
    # うさぎ
    if a("rabbit") != "none":
        ear2 = a("rabbit") != "ear"
        s += f'<path d="M444 290 C440 262 448 252 452 268 L454 292Z" fill="#FFFFFF" {W}/>'
        if ear2:
            s += f'<path d="M458 290 C460 262 470 256 470 272 L464 294Z" fill="#FFFFFF" {W}/>'
        s += f'<ellipse cx="470" cy="318" rx="30" ry="22" fill="#FFFFFF" {W}/><circle cx="452" cy="300" r="16" fill="#FFFFFF" {W}/><circle cx="447" cy="298" r="2.8" fill="{DR}"/><circle cx="500" cy="316" r="6" fill="#FFFFFF" {W}/>'
    s += f'<rect x="2" y="2" width="596" height="376" rx="10" fill="none" {W}/>'
    return s
ALT_PARK = [
    ("snowman", "none", 1, "雪だるま", 150, 268, 92),
    ("sled", "none", 1, "そり", 350, 316, 62),
    ("glove", "none", 1, "手ぶくろ", 68, 328, 38),
    ("rabbit", "none", 1, "うさぎ", 468, 300, 52),
    ("cloud", "none", 1, "くも", 214, 60, 46),
    ("mount2", "none", 1, "うしろの 山", 505, 190, 72),
    ("snowman", "bucket", 2, "雪だるまの バケツ", 150, 198, 34),
    ("star", "none", 2, "木の 上の ほし", 522, 46, 24),
    ("tree", "snow", 2, "木の 雪", 522, 130, 50),
    ("sled", "rope", 2, "そりの ひも", 412, 310, 32),
    ("bird", "two", 2, "とりの かず", 278, 108, 42),
    ("snowman", "arm", 2, "雪だるまの うで", 210, 284, 34),
    ("sun", "rays", 3, "たいようの ひかり", 80, 70, 56),
    ("snowman", "button", 3, "雪だるまの ボタン", 150, 306, 30),
    ("rabbit", "ear", 3, "うさぎの みみ", 460, 274, 26),
    ("steps", "fewer", 3, "足あとの かず", 300, 354, 80),
]
# ---------------- グリーン・グリーンの へや（50音ひょう・マイク） ----------------
def gg_room(alt, uid):
    a = lambda part: alt.get(part)
    T = 'font-family="BIZ UDPGothic" font-weight="700" fill="#2B3A55" text-anchor="middle"'
    s = f'<rect x="0" y="0" width="600" height="262" fill="#EEF7E8"/><rect x="0" y="260" width="600" height="120" fill="#E9D3A6"/>'
    s += "".join(f'<path d="M0 {y} L600 {y}" stroke="#D2B47E" stroke-width="2.5"/>' for y in (290, 322, 354)) + f'<path d="M0 260 L600 260" {W}/>'
    # かんばん
    name = "グリーン・グリーソ" if a("banner") == "text" else "グリーン・グリーン"
    s += f'<rect x="170" y="12" width="260" height="44" rx="10" fill="#FFFFFF" {W}/><text x="300" y="43" font-size="25" {T}>{name}</text>'
    s += f'<path d="M184 34 C178 24 170 22 166 24 C168 30 176 34 184 34Z M416 34 C422 24 430 22 434 24 C432 30 424 34 416 34Z" fill="{GR}" stroke="{S}" stroke-width="2.5"/>'
    # まど
    s += f'<rect x="22" y="72" width="122" height="112" fill="#CFE8FF" {W}/>'
    if a("tree") != "none":
        s += f'<rect x="76" y="140" width="12" height="44" fill="{BR}" stroke="{S}" stroke-width="2.5"/><circle cx="82" cy="124" r="30" fill="#8CCB7E" stroke="{S}" stroke-width="2.5"/>'
    s += f'<rect x="22" y="72" width="122" height="112" fill="none" {W}/><path d="M83 72 L83 184" {W}/>'
    # 50音ひょう
    kana = list("あいうえおかきくけこさしすせそたちつてと")
    if a("kana") == "char": kana[10] = "ち"
    s += f'<rect x="162" y="66" width="172" height="120" fill="#FFFFFF" {W}/><rect x="162" y="66" width="172" height="18" fill="#8CCB7E" {W}/>'
    for i, k in enumerate(kana):
        c, r = divmod(i, 5)
        s += f'<text x="{314 - c * 40}" y="{102 + r * 19:.1f}" font-size="16" {T}>{k}</text>'
    # マスコットの ポスター
    if a("poster") != "none":
        s += f'<rect x="352" y="72" width="96" height="112" rx="6" fill="#FFF8E1" {W}/><g transform="translate(360 88) scale(.8)">{mascot_g(leaves=(1 if a("poster") == "leaf" else 2))}</g>'
    # 時計
    s += f'<circle cx="506" cy="98" r="30" fill="#FFFFFF" {W}/>' + "".join(f'<circle cx="{506 + 23 * math.cos(math.radians(t)):.1f}" cy="{98 + 23 * math.sin(math.radians(t)):.1f}" r="2.2" fill="{S}"/>' for t in range(0, 360, 30))
    ang = math.radians(-90 + (60 if a("clock") == "hand" else 30))
    s += f'<path d="M506 98 L506 78" {W}/><path d="M506 98 L{506 + 15 * math.cos(ang):.1f} {98 + 15 * math.sin(ang):.1f}" {W} stroke-width="5"/><circle cx="506" cy="98" r="3.5" fill="{S}"/>'
    # しきもの
    if a("mat") != "none":
        s += f'<ellipse cx="300" cy="338" rx="200" ry="30" fill="#F9C9DA" {W}/><ellipse cx="300" cy="338" rx="170" ry="20" fill="none" stroke="#FFFFFF" stroke-width="4"/>'
    # いす
    def chair(x):
        return f'<rect x="{x}" y="226" width="14" height="70" fill="{BR}" {W}/><rect x="{x}" y="270" width="56" height="12" fill="{BR}" {W}/><path d="M{x + 6} 282 L{x + 6} 326 M{x + 50} 282 L{x + 50} 326" {W}/>'
    s += chair(86)
    if a("chair") != "none":
        s += f'<g transform="translate(600 0) scale(-1 1)">{chair(86)}</g>'
    # テーブル
    s += f'<rect x="140" y="236" width="320" height="16" rx="3" fill="#D9A867" {W}/><path d="M160 252 L160 330 M440 252 L440 330" {W} stroke-width="6"/>'
    s += f'<g transform="translate(170 186) scale(.5)">{ICONS["yunomi"](steam=True)}</g>'
    if a("cup") != "none":
        s += f'<g transform="translate(380 186) scale(.5)">{ICONS["yunomi"](steam=True)}</g>'
    s += f'<ellipse cx="290" cy="232" rx="48" ry="9" fill="#FFFFFF" {W}/>'
    for x, y in ([(270, 220), (310, 220), (290, 208)] if a("mikan") != "two" else [(270, 220), (310, 220)]):
        s += f'<circle cx="{x}" cy="{y}" r="13" fill="{OR}" {W}/>'
    # マイク
    if a("mic") != "none":
        s += f'<ellipse cx="552" cy="352" rx="26" ry="8" fill="#9AA5B4" {W}/><path d="M552 350 L552 214" {W} stroke-width="5"/><rect x="542" y="186" width="20" height="34" rx="10" fill="{PK}" {W}/>'
        notes = [(508, 178), (574, 152)] if a("note") != "one" else [(508, 178)]
        for x, y in notes:
            s += f'<path d="M{x} {y} L{x} {y - 26} L{x + 12} {y - 22}" fill="none" {W}/><ellipse cx="{x - 5}" cy="{y}" rx="7" ry="5" fill="{S}"/>'
    # うえき
    leaves = 5 if a("plant") != "leaf" else 4
    for i in range(leaves):
        t = math.radians(-160 + 140 / 4 * i)
        s += f'<path d="M44 300 C{44 + 30 * math.cos(t - .3):.0f} {300 + 50 * math.sin(t - .3):.0f} {44 + 52 * math.cos(t):.0f} {300 + 60 * math.sin(t):.0f} {44 + 54 * math.cos(t):.0f} {300 + 66 * math.sin(t):.0f} C{44 + 30 * math.cos(t + .3):.0f} {300 + 44 * math.sin(t + .3):.0f} 46 304 44 300Z" fill="#6DB86A" stroke="{S}" stroke-width="3"/>'
    s += f'<path d="M18 300 L70 300 L62 350 L26 350Z" fill="#E8915B" {W}/>'
    s += f'<rect x="2" y="2" width="596" height="376" rx="10" fill="none" {W}/>'
    return s
ALT_GG = [
    ("poster", "none", 1, "はっぱの 子の ポスター", 400, 128, 62),
    ("chair", "none", 1, "右の いす", 486, 276, 52),
    ("mic", "none", 1, "マイク", 552, 268, 92),
    ("mat", "none", 1, "しきもの", 300, 338, 80),
    ("tree", "none", 2, "まどの そとの 木", 82, 132, 46),
    ("poster", "leaf", 2, "はっぱの 子の はっぱ", 400, 98, 30),
    ("cup", "none", 2, "湯のみの かず", 405, 212, 32),
    ("mikan", "two", 2, "みかんの かず", 290, 218, 34),
    ("note", "one", 2, "おんぷの かず", 576, 142, 26),
    ("banner", "text", 3, "かんばんの 字（ン→ソ）", 398, 34, 32),
    ("kana", "char", 3, "50音ひょうの 字（さ→ち）", 234, 96, 17),
    ("clock", "hand", 3, "とけいの はり", 506, 98, 36),
    ("plant", "leaf", 3, "うえきの はっぱ", 44, 262, 48),
]
SCENES = {"gg": ("グリーン・グリーンの へや", gg_room, ALT_GG), "kotatsu": ("こたつの へや", kotatsu_room, ALT_KOTATSU), "park": ("雪の こうえん", winter_park, ALT_PARK)}
