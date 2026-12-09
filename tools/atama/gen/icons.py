"""あたまの たいそう プリント：絵（100×100 の SVG の 中身）と 暗号の 記号（40×40）。
   太い 紺の 線・やさしい 色・白黒で 印刷しても 形で 見分けが つく ように。"""
S = "#2B3A55"
OR, RD, DR, YE, GR, BL, PK, CR, BR, PU, GY = "#FFB547", "#F47C7C", "#E9545B", "#FFE07A", "#8CCB7E", "#8EC5FC", "#F9A8C9", "#FFF1D6", "#C98A4B", "#B79CE0", "#E3E6EA"
W = 'stroke="%s" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"' % S

def _leaf(x, y, flip=False):
    if flip:
        return f'<path d="M{x} {y} C{x-8} {y-12} {x-22} {y-10} {x-24} {y-6} C{x-18} {y+2} {x-6} {y+4} {x} {y}Z" fill="{GR}" {W}/>'
    return f'<path d="M{x} {y} C{x+8} {y-12} {x+22} {y-10} {x+24} {y-6} C{x+18} {y+2} {x+6} {y+4} {x} {y}Z" fill="{GR}" {W}/>'

def mikan(leaf=True):
    s = f'<circle cx="50" cy="56" r="33" fill="{OR}" {W}/><ellipse cx="37" cy="44" rx="8" ry="5" fill="#FFD9A0"/>'
    s += "".join(f'<circle cx="{x}" cy="{y}" r="1.8" fill="#E08A2E"/>' for x, y in [(60, 50), (66, 62), (52, 70), (40, 64), (58, 78), (70, 74)])
    s += f'<path d="M50 23 L50 16" {W} fill="none"/>'
    return s + (_leaf(50, 20) if leaf else "")

def ringo():
    return (f'<path d="M50 32 C36 18 12 28 15 56 C18 80 36 93 50 86 C64 93 82 80 85 56 C88 28 64 18 50 32Z" fill="{RD}" {W}/>'
            f'<ellipse cx="32" cy="50" rx="6" ry="9" fill="#F9B0B0"/><path d="M50 32 C50 24 52 18 56 12" fill="none" {W}/>' + _leaf(53, 22))

def banana():
    return (f'<path d="M16 28 C18 70 54 90 86 70 C88 66 86 61 81 62 C58 73 34 60 30 30 C29 22 17 21 16 28Z" fill="{YE}" {W}/>'
            f'<path d="M34 46 C40 60 52 68 66 70" fill="none" stroke="#E0B83A" stroke-width="3" stroke-linecap="round"/><path d="M16 28 L14 20" {W}/>')

def daikon():
    s = (f'<path d="M50 30 C44 18 34 10 28 8 C30 18 38 28 46 32Z" fill="{GR}" {W}/><path d="M50 30 C56 18 66 10 72 8 C70 18 62 28 54 32Z" fill="{GR}" {W}/>'
         f'<path d="M50 30 C50 18 50 10 50 4" fill="none" {W}/>')
    s += f'<path d="M37 32 L63 32 C64 58 58 80 50 96 C42 80 36 58 37 32Z" fill="#FFFFFF" {W}/><path d="M38 34 L62 34 L61 44 L39 44Z" fill="#D7EFC9"/>'
    return s + f'<path d="M44 60 L48 60 M52 72 L56 72" {W}/>'

def ninjin():
    s = (f'<path d="M50 30 C42 16 32 12 26 12 C30 22 40 30 47 32Z" fill="{GR}" {W}/><path d="M50 30 C58 16 68 12 74 12 C70 22 60 30 53 32Z" fill="{GR}" {W}/>')
    s += f'<path d="M34 30 L66 30 C64 56 58 78 50 96 C42 78 36 56 34 30Z" fill="#FF9A4D" {W}/>'
    return s + f'<path d="M40 46 L48 46 M52 60 L60 60 M44 72 L51 72" {W}/>'

def tamago():
    return f'<ellipse cx="50" cy="55" rx="28" ry="36" fill="#FFF6E2" {W}/><ellipse cx="40" cy="40" rx="6" ry="9" fill="#FFFFFF"/>'

def sakana():
    return (f'<path d="M74 50 L94 32 L92 68Z" fill="{BL}" {W}/><path d="M10 50 C26 24 64 24 78 50 C64 76 26 76 10 50Z" fill="{BL}" {W}/>'
            f'<circle cx="26" cy="46" r="4.5" fill="{S}"/><path d="M40 38 C46 46 46 54 40 62" fill="none" {W}/>')

def pan():
    return (f'<path d="M20 48 C14 26 38 18 50 28 C62 18 86 26 80 48 L76 48 L76 86 L24 86 L24 48Z" fill="#E7B06A" {W}/>'
            f'<path d="M30 50 C27 36 42 32 50 38 C58 32 73 36 70 50 L70 80 L30 80Z" fill="#FFF1D6"/>')

def gyunyu():
    return (f'<rect x="28" y="38" width="44" height="54" fill="#FFFFFF" {W}/><path d="M28 38 L50 20 L72 38Z" fill="#FFFFFF" {W}/>'
            f'<rect x="43" y="10" width="14" height="10" fill="#FFFFFF" {W}/><rect x="28" y="56" width="44" height="18" fill="{BL}" {W}/>'
            f'<circle cx="50" cy="65" r="5" fill="#FFFFFF" {W}/>')

def tofu():
    return (f'<path d="M14 80 C14 94 86 94 86 80" fill="{BL}" {W}/><path d="M20 82 L20 46 L62 46 L62 82Z" fill="#FFFFFF" {W}/>'
            f'<path d="M20 46 L36 32 L78 32 L62 46Z" fill="#F6F6F6" {W}/><path d="M62 46 L78 32 L78 68 L62 82Z" fill="#E6E8EC" {W}/>')

def negi():
    return (f'<g transform="rotate(-35 50 50)"><rect x="42" y="6" width="16" height="88" rx="8" fill="#FFFFFF" {W}/>'
            f'<path d="M42 50 L42 14 C42 2 58 2 58 14 L58 50Z" fill="{GR}" {W}/>'
            f'<path d="M46 94 L44 100 M50 94 L50 101 M54 94 L56 100" {W}/></g>')

def kagamimochi(orange=True):
    s = (f'<path d="M22 84 L78 84 L72 96 L28 96Z" fill="{BR}" {W}/><ellipse cx="50" cy="72" rx="33" ry="14" fill="#FFFFFF" {W}/>'
         f'<ellipse cx="50" cy="55" rx="24" ry="11" fill="#FFFFFF" {W}/>')
    if orange:
        s += f'<circle cx="50" cy="36" r="10" fill="{OR}" {W}/>' + _leaf(52, 27)
    return s

def daruma(eyes=2):
    s = (f'<ellipse cx="50" cy="56" rx="36" ry="39" fill="{DR}" {W}/><ellipse cx="50" cy="45" rx="23" ry="18" fill="#FFF1E0" {W}/>'
         f'<path d="M34 37 C38 33 44 33 46 36 M54 36 C56 33 62 33 66 37" fill="none" {W}/><path d="M42 55 C46 52 54 52 58 55" fill="none" {W}/>'
         f'<ellipse cx="50" cy="80" rx="12" ry="6" fill="{YE}" {W}/>')
    for i, x in enumerate((41, 59)):
        if (eyes == 2) or (eyes == 1 and i == 0):
            s += f'<circle cx="{x}" cy="45" r="5" fill="{S}"/>'
        else:
            s += f'<circle cx="{x}" cy="45" r="5" fill="#FFFFFF" stroke="{S}" stroke-width="2.5"/>'
    return s

def koma():
    return (f'<rect x="45" y="10" width="10" height="22" rx="3" fill="{BR}" {W}/>'
            f'<path d="M14 42 C14 32 86 32 86 42 C86 56 62 70 50 90 C38 70 14 56 14 42Z" fill="{GR}" {W}/>'
            f'<path d="M15 46 C30 54 70 54 85 46 C83 52 79 57 74 61 C60 64 40 64 26 61 C21 57 17 52 15 46Z" fill="{RD}" {W}/>')

def tako():
    return (f'<path d="M50 80 C46 86 58 88 54 94 C50 98 60 100 58 100" fill="none" {W}/><path d="M48 88 L42 84 L44 92Z M56 94 L62 90 L62 98Z" fill="{RD}" {W}/>'
            f'<path d="M50 6 L86 42 L50 80 L14 42Z" fill="{YE}" {W}/><path d="M50 6 L50 80 M14 42 L86 42" {W}/>'
            f'<circle cx="38" cy="32" r="6" fill="{RD}" {W}/>')

def yukidaruma():
    return (f'<circle cx="50" cy="70" r="25" fill="#FFFFFF" {W}/><circle cx="50" cy="36" r="18" fill="#FFFFFF" {W}/>'
            f'<path d="M34 50 C44 56 56 56 66 50 L68 58 C56 64 44 64 32 58Z" fill="{RD}" {W}/><path d="M60 56 L66 72 L58 70Z" fill="{RD}" {W}/>'
            f'<circle cx="44" cy="33" r="2.8" fill="{S}"/><circle cx="56" cy="33" r="2.8" fill="{S}"/><path d="M50 39 L58 42 L50 43Z" fill="{OR}" stroke="{S}" stroke-width="2"/>'
            f'<circle cx="50" cy="70" r="2.8" fill="{S}"/><circle cx="50" cy="80" r="2.8" fill="{S}"/>')

def tebukuro():
    return (f'<path d="M32 60 C16 58 14 40 28 40" fill="{PK}" {W}/><path d="M30 80 L30 46 C30 22 72 22 72 46 L72 80Z" fill="{PK}" {W}/>'
            f'<path d="M30 46 C20 42 16 54 30 60" fill="{PK}" {W}/><rect x="27" y="78" width="48" height="16" rx="4" fill="#FFFFFF" {W}/>'
            f'<path d="M40 40 L46 46 L52 40 L58 46 L64 40" fill="none" stroke="#FFFFFF" stroke-width="3"/>')

def yunomi(steam=True):
    s = f'<path d="M24 42 L76 42 L70 88 C68 93 32 93 30 88Z" fill="#A8D8B9" {W}/><path d="M26 56 L74 56" {W}/>'
    if steam:
        s += "".join(f'<path d="M{x} 34 C{x-6} 28 {x+6} 22 {x} 14" fill="none" {W}/>' for x in (38, 50, 62))
    return s

def suzu():
    return (f'<circle cx="50" cy="20" r="7" fill="none" {W}/><circle cx="50" cy="56" r="31" fill="{YE}" {W}/>'
            f'<path d="M20 50 C36 58 64 58 80 50" fill="none" {W}/><circle cx="50" cy="66" r="5" fill="{S}"/><path d="M50 70 L50 86" {W}/>')

def ume():
    import math
    s = ""
    for i in range(5):
        a = math.radians(-90 + 72 * i); x, y = 50 + 21 * math.cos(a), 52 + 21 * math.sin(a)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="{PK}" {W}/>'
    s += f'<circle cx="50" cy="52" r="11" fill="{YE}" {W}/>'
    return s + "".join(f'<circle cx="{50 + 6 * math.cos(math.radians(a)):.1f}" cy="{52 + 6 * math.sin(math.radians(a)):.1f}" r="1.8" fill="{S}"/>' for a in (0, 72, 144, 216, 288))

def ie():
    return (f'<rect x="22" y="46" width="56" height="44" fill="{CR}" {W}/><path d="M12 48 L50 14 L88 48Z" fill="{RD}" {W}/>'
            f'<rect x="44" y="62" width="16" height="28" fill="{BR}" {W}/><rect x="28" y="56" width="12" height="12" fill="{BL}" {W}/>')

def tomato():
    return (f'<circle cx="50" cy="58" r="32" fill="{DR}" {W}/>'
            f'<path d="M50 30 L42 22 L46 32 L34 30 L44 36 L50 34 L56 36 L66 30 L54 32 L58 22Z" fill="{GR}" {W}/><ellipse cx="36" cy="50" rx="6" ry="8" fill="#F59A9E"/>')

def nasu():
    return (f'<path d="M58 30 C76 40 82 70 66 86 C50 98 24 90 22 70 C20 54 38 48 46 36 C50 30 54 28 58 30Z" fill="{PU}" {W}/>'
            f'<path d="M48 34 C52 22 64 20 70 26 C66 30 62 32 58 34Z" fill="{GR}" {W}/><path d="M62 24 L66 12" {W}/>')

def onigiri():
    return (f'<path d="M50 12 C58 12 88 66 86 78 C84 90 16 90 14 78 C12 66 42 12 50 12Z" fill="#FFFFFF" {W}/>'
            f'<rect x="34" y="62" width="32" height="26" rx="2" fill="#3E5060" {W}/>')

def budou():
    s = f'<path d="M50 16 L50 8" {W}/>' + _leaf(50, 14)
    for x, y in [(38, 30), (52, 28), (66, 32), (44, 44), (58, 44), (36, 56), (50, 58), (64, 56), (44, 70), (58, 70), (51, 84)]:
        s += f'<circle cx="{x}" cy="{y}" r="9" fill="{PU}" {W}/>'
    return s

ICONS = {"mikan": mikan, "ringo": ringo, "banana": banana, "daikon": daikon, "ninjin": ninjin, "tamago": tamago, "sakana": sakana,
         "pan": pan, "gyunyu": gyunyu, "tofu": tofu, "negi": negi, "mochi": kagamimochi, "daruma": daruma, "koma": koma, "tako": tako,
         "yukidaruma": yukidaruma, "tebukuro": tebukuro, "yunomi": yunomi, "suzu": suzu, "ume": ume, "ie": ie,
         "tomato": tomato, "nasu": nasu, "onigiri": onigiri, "budou": budou}
# ことば（ふりがなは 漢字[よみ]）
NAMES = {"mikan": "みかん", "ringo": "りんご", "banana": "バナナ", "daikon": "大根[だいこん]", "ninjin": "にんじん", "tamago": "たまご",
         "sakana": "魚[さかな]", "pan": "パン", "gyunyu": "牛乳[ぎゅうにゅう]", "tofu": "とうふ", "negi": "ねぎ", "mochi": "おもち",
         "daruma": "だるま", "koma": "こま", "tako": "たこ", "yukidaruma": "雪[ゆき]だるま", "tebukuro": "手[て]ぶくろ", "yunomi": "湯[ゆ]のみ",
         "suzu": "すず", "ume": "うめ", "ie": "家[いえ]", "tomato": "トマト", "nasu": "なす", "onigiri": "おにぎり", "budou": "ぶどう"}
KANA = {"mikan": "みかん", "ringo": "りんご", "daruma": "だるま", "koma": "こま", "tako": "たこ", "suzu": "すず", "ume": "うめ",
        "negi": "ねぎ", "tamago": "たまご", "sakana": "さかな", "tofu": "とうふ", "mochi": "おもち", "nasu": "なす", "budou": "ぶどう"}
FOODS = ["mikan", "ringo", "banana", "budou", "daikon", "ninjin", "negi", "tomato", "nasu", "tamago", "sakana", "pan", "gyunyu", "tofu", "onigiri", "mochi"]
FOOD_GROUP = {"mikan": "くだもの", "ringo": "くだもの", "banana": "くだもの", "budou": "くだもの", "daikon": "やさい", "ninjin": "やさい", "negi": "やさい",
              "tomato": "やさい", "nasu": "やさい", "tamago": "そのほか", "sakana": "そのほか", "pan": "そのほか", "gyunyu": "そのほか", "tofu": "そのほか", "onigiri": "そのほか", "mochi": "そのほか"}

def icon(name, x, y, size, rot=0, **kw):
    """(x,y) は 左上。size は 一辺。"""
    k = size / 100
    r = f' rotate({rot} 50 50)' if rot else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f}){r}">{ICONS[name](**kw)}</g>'

def svg_icon(name, size_mm, **kw):
    return f'<svg viewBox="-6 -6 112 112" style="width:{size_mm}mm;height:{size_mm}mm">{ICONS[name](**kw)}</svg>'

# ---- 暗号の 記号（40×40）。白黒でも 形で わかる 24こ ----
G = 'stroke="%s" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"' % S
def _g(i):
    import math
    if i == 0: return f'<circle cx="20" cy="20" r="14" fill="none" {G}/>'
    if i == 1: return f'<circle cx="20" cy="20" r="14" fill="{S}" {G}/>'
    if i == 2: return f'<path d="M20 5 L35 33 L5 33Z" fill="none" {G}/>'
    if i == 3: return f'<path d="M20 5 L35 33 L5 33Z" fill="{S}" {G}/>'
    if i == 4: return f'<rect x="7" y="7" width="26" height="26" fill="none" {G}/>'
    if i == 5: return f'<rect x="7" y="7" width="26" height="26" fill="{S}" {G}/>'
    if i == 6:
        p = " ".join(f"{20 + (16 if j % 2 == 0 else 7) * math.cos(math.radians(-90 + 36 * j)):.1f},{21 + (16 if j % 2 == 0 else 7) * math.sin(math.radians(-90 + 36 * j)):.1f}" for j in range(10))
        return f'<polygon points="{p}" fill="none" {G}/>'
    if i == 7: return f'<path d="M20 34 C4 22 6 8 14 8 C18 8 20 12 20 14 C20 12 22 8 26 8 C34 8 36 22 20 34Z" fill="none" {G}/>'
    if i == 8: return f'<path d="M20 4 L36 20 L20 36 L4 20Z" fill="none" {G}/>'
    if i == 9: return f'<path d="M26 6 C12 8 8 30 26 34 C14 28 14 12 26 6Z" fill="{S}" {G}/>'
    if i == 10: return f'<path d="M20 6 L20 34 M6 20 L34 20" fill="none" {G} stroke-width="4.5"/>'
    if i == 11: return f'<path d="M8 8 L32 32 M32 8 L8 32" fill="none" {G} stroke-width="4.5"/>'
    if i == 12: return f'<path d="M20 34 L20 8 M10 18 L20 7 L30 18" fill="none" {G} stroke-width="4"/>'
    if i == 13: return f'<path d="M4 15 C10 9 14 9 20 15 C26 21 30 21 36 15 M4 27 C10 21 14 21 20 27 C26 33 30 33 36 27" fill="none" {G}/>'
    if i == 14: return f'<circle cx="12" cy="20" r="5" fill="{S}"/><circle cx="28" cy="20" r="5" fill="{S}"/>'
    if i == 15: return f'<path d="M6 10 L34 10 M6 20 L34 20 M6 30 L34 30" fill="none" {G} stroke-width="3.6"/>'
    if i == 16: return f'<path d="M20 4 C26 14 32 20 32 26 C32 33 26 36 20 36 C14 36 8 33 8 26 C8 20 14 14 20 4Z" fill="none" {G}/>'
    if i == 17: return f'<circle cx="20" cy="20" r="6" fill="{S}"/>' + "".join(f'<path d="M{20 + 9 * math.cos(math.radians(a)):.1f} {20 + 9 * math.sin(math.radians(a)):.1f} L{20 + 16 * math.cos(math.radians(a)):.1f} {20 + 16 * math.sin(math.radians(a)):.1f}" {G}/>' for a in range(0, 360, 45))
    if i == 18: return f'<path d="M10 30 C2 30 2 18 11 19 C11 10 24 8 26 16 C34 13 38 24 31 28 C31 31 28 31 26 30Z" fill="none" {G}/>'
    if i == 19: return f'<circle cx="20" cy="20" r="14" fill="none" {G}/><path d="M20 6 A14 14 0 0 1 20 34Z" fill="{S}"/>'
    if i == 20:
        p = " ".join(f"{20 + 15 * math.cos(math.radians(60 * j)):.1f},{20 + 15 * math.sin(math.radians(60 * j)):.1f}" for j in range(6))
        return f'<polygon points="{p}" fill="none" {G}/>'
    if i == 21: return f'<path d="M20 35 L35 7 L5 7Z" fill="none" {G}/>'
    if i == 22: return f'<path d="M6 18 L20 6 L34 18 L34 34 L6 34Z" fill="none" {G}/>'
    if i == 23: return f'<circle cx="20" cy="20" r="14" fill="none" {G}/><circle cx="20" cy="20" r="5" fill="{S}"/>'
NGLYPH = 24
def glyph(i, size_mm):
    return f'<svg viewBox="0 0 40 40" style="width:{size_mm}mm;height:{size_mm}mm">{_g(i)}</svg>'

def mascot(size_mm=18):
    """グリーン・グリーンの 葉っぱの 子（オリジナル）"""
    return (f'<svg viewBox="0 0 100 100" style="width:{size_mm}mm;height:{size_mm}mm;flex:none">'
            f'<path d="M50 30 C40 10 20 8 14 14 C20 26 36 32 50 30Z" fill="{GR}" {W}/><path d="M50 30 C60 8 82 6 88 12 C82 26 64 32 50 30Z" fill="#6DB86A" {W}/>'
            f'<ellipse cx="50" cy="62" rx="36" ry="32" fill="#CDEBC2" {W}/><circle cx="38" cy="58" r="4" fill="{S}"/><circle cx="62" cy="58" r="4" fill="{S}"/>'
            f'<ellipse cx="29" cy="70" rx="6" ry="4" fill="{PK}"/><ellipse cx="71" cy="70" rx="6" ry="4" fill="{PK}"/>'
            f'<path d="M42 70 C46 76 54 76 58 70" fill="none" {W}/></svg>')

def mascot_g(leaves=2, cheeks=True):
    s = ""
    if leaves >= 1: s += f'<path d="M50 30 C40 10 20 8 14 14 C20 26 36 32 50 30Z" fill="{GR}" {W}/>'
    if leaves >= 2: s += f'<path d="M50 30 C60 8 82 6 88 12 C82 26 64 32 50 30Z" fill="#6DB86A" {W}/>'
    s += f'<ellipse cx="50" cy="62" rx="36" ry="32" fill="#CDEBC2" {W}/><circle cx="38" cy="58" r="4" fill="{S}"/><circle cx="62" cy="58" r="4" fill="{S}"/>'
    if cheeks: s += f'<ellipse cx="29" cy="70" rx="6" ry="4" fill="{PK}"/><ellipse cx="71" cy="70" rx="6" ry="4" fill="{PK}"/>'
    return s + f'<path d="M42 70 C46 76 54 76 58 70" fill="none" {W}/>'

def gg():
    """グリーン・グリーンの たてもの（オリジナルの 絵）"""
    return (f'<rect x="16" y="44" width="68" height="48" fill="#FFFFFF" {W}/><path d="M8 48 L50 16 L92 48Z" fill="#6DB86A" {W}/>'
            f'<path d="M50 16 C44 4 34 4 30 8 C34 14 42 16 50 16Z" fill="{GR}" {W}/><path d="M50 16 C56 4 66 4 70 8 C66 14 58 16 50 16Z" fill="#8CCB7E" {W}/>'
            f'<rect x="42" y="64" width="16" height="28" fill="{BR}" {W}/><rect x="22" y="54" width="14" height="12" fill="{BL}" {W}/><rect x="64" y="54" width="14" height="12" fill="{BL}" {W}/>')
ICONS["gg"] = gg
ICONS["mascot"] = mascot_g

def mic_svg(size_mm=9):
    return (f'<svg viewBox="0 0 40 40" style="width:{size_mm}mm;height:{size_mm}mm;flex:none"><rect x="14" y="4" width="12" height="20" rx="6" fill="{PK}" stroke="{S}" stroke-width="2.5"/>'
            f'<path d="M9 18 C9 30 31 30 31 18 M20 29 L20 36 M13 36 L27 36" fill="none" stroke="{S}" stroke-width="2.5" stroke-linecap="round"/></svg>')

# ---- 判じ絵・かくし絵 用に 追加（2026-12-09） ----
def ha():
    return (f'<path d="M28 20 C40 12 60 12 72 20 C82 28 78 48 72 60 C68 72 66 88 59 89 C53 90 54 70 50 66 C46 70 47 90 41 89 C34 88 32 72 28 60 C22 48 18 28 28 20Z" fill="#FFFFFF" {W}/>'
            f'<path d="M36 28 C40 24 46 24 48 26" fill="none" stroke="#C9D9EA" stroke-width="4" stroke-linecap="round"/>')
def te():
    s = "".join(f'<rect x="{x}" y="{y}" width="11" height="{h}" rx="5.5" fill="#FFDDC2" {W}/>' for x, y, h in [(30, 14, 44), (43, 8, 50), (56, 10, 48), (69, 18, 40)])
    s += f'<path d="M30 46 L80 46 L80 70 C80 86 66 94 52 94 C38 94 28 86 26 74 L18 52 C16 44 26 42 30 50Z" fill="#FFDDC2" {W}/>'
    return s + f'<path d="M36 50 L74 50" stroke="#FFDDC2" stroke-width="6"/>'
def ki():
    return (f'<rect x="44" y="56" width="12" height="36" fill="{BR}" {W}/><circle cx="50" cy="36" r="24" fill="{GR}" {W}/>'
            f'<circle cx="30" cy="54" r="16" fill="{GR}" {W}/><circle cx="70" cy="54" r="16" fill="{GR}" {W}/><path d="M50 62 L50 92" {W}/>')
def me():
    return (f'<path d="M8 52 C28 22 72 22 92 52 C72 80 28 80 8 52Z" fill="#FFFFFF" {W}/><circle cx="50" cy="52" r="17" fill="#8B6A4E" {W}/>'
            f'<circle cx="50" cy="52" r="7" fill="{S}"/><circle cx="56" cy="46" r="3" fill="#FFFFFF"/>'
            f'<path d="M22 34 L16 26 M36 26 L33 17 M50 24 L50 14 M64 26 L67 17 M78 34 L84 26" {W}/>')
ICONS.update({"ha": ha, "te": te, "ki": ki, "me": me})
NAMES.update({"ha": "歯[は]", "te": "手[て]", "ki": "木[き]", "me": "目[め]", "gg": "グリーン・グリーン"})
KANA_ALL = {"mikan": "みかん", "ringo": "りんご", "daruma": "だるま", "koma": "こま", "tako": "たこ", "suzu": "すず", "ume": "うめ", "negi": "ねぎ",
            "tamago": "たまご", "sakana": "さかな", "tofu": "とうふ", "mochi": "おもち", "nasu": "なす", "budou": "ぶどう", "ie": "いえ", "banana": "バナナ",
            "tomato": "トマト", "pan": "パン", "ninjin": "にんじん", "daikon": "だいこん", "onigiri": "おにぎり", "yukidaruma": "ゆきだるま",
            "tebukuro": "てぶくろ", "yunomi": "ゆのみ", "ha": "は", "te": "て", "ki": "き", "me": "め"}
