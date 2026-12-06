# 挨拶語トレーニング：人の出ない場面の絵（AIの絵に近い、太い紺の線・やさしい色）
import asyncio, math, random, os, sys
# 使い方：python3 tools/aisatsu_scenes/make.py　→ tools/aisatsu_scenes/out/ に svg・png、src/aisatsu_images/ に hana_p1.webp などを書く
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
from playwright.async_api import async_playwright
from PIL import Image
L = '#1e2a44'   # 線の色
W = 7           # 線の太さ
def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">{body}</svg>'
def room(wall='#fbf1dc', floor='#e3b98a', fy=520):
    s = f'<rect width="1280" height="720" fill="{wall}"/>'
    s += f'<rect y="{fy-46}" width="1280" height="46" fill="#c99a6b" stroke="{L}" stroke-width="5"/>'
    s += f'<rect y="{fy}" width="1280" height="{720-fy}" fill="{floor}"/>'
    for x in range(-200, 1400, 170):
        s += f'<line x1="{x}" y1="{fy}" x2="{x-120}" y2="720" stroke="#cf9f70" stroke-width="4"/>'
    s += f'<line x1="0" y1="{fy}" x2="1280" y2="{fy}" stroke="{L}" stroke-width="5"/>'
    return s
def window(x, y, w, h, sky='#bfe3fb'):
    s = f'<rect x="{x-14}" y="{y-14}" width="{w+28}" height="{h+28}" rx="6" fill="#c99a6b" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{sky}" stroke="{L}" stroke-width="5"/>'
    s += f'<ellipse cx="{x+w*0.28}" cy="{y+h*0.35}" rx="{w*0.16}" ry="{h*0.09}" fill="#fff"/>'
    s += f'<ellipse cx="{x+w*0.36}" cy="{y+h*0.3}" rx="{w*0.12}" ry="{h*0.1}" fill="#fff"/>'
    s += f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="{L}" stroke-width="6"/>'
    return s
def cup(cx, by, sc=1.0, color='#9fd3a8', steam=True):
    w, h = 74*sc, 78*sc
    s = f'<path d="M{cx-w/2},{by-h} L{cx+w/2},{by-h} L{cx+w*0.4},{by} L{cx-w*0.4},{by} Z" fill="{color}" stroke="{L}" stroke-width="{W*sc:.1f}" stroke-linejoin="round"/>'
    s += f'<ellipse cx="{cx}" cy="{by-h}" rx="{w/2}" ry="{12*sc}" fill="#7cb46b" stroke="{L}" stroke-width="{5*sc:.1f}"/>'
    s += f'<path d="M{cx-w*0.38},{by-h*0.55} Q{cx},{by-h*0.4} {cx+w*0.38},{by-h*0.55}" fill="none" stroke="#fff" stroke-width="{6*sc:.1f}" opacity=".7"/>'
    if steam:
        for d in (-18, 6, 28):
            x0 = cx + d*sc
            s += f'<path d="M{x0},{by-h-22*sc} q{-14*sc},{-22*sc} 0,{-44*sc} q{14*sc},{-22*sc} 0,{-44*sc}" fill="none" stroke="#c7cfdb" stroke-width="{7*sc:.1f}" stroke-linecap="round" opacity=".9"/>'
    return s
def manju(cx, cy, sc=1.0):
    s = f'<ellipse cx="{cx}" cy="{cy+10*sc}" rx="{80*sc}" ry="{24*sc}" fill="#fff" stroke="{L}" stroke-width="{6*sc:.1f}"/>'
    for dx in (-28, 28):
        s += f'<path d="M{cx+dx*sc-30*sc},{cy+6*sc} q{0},{-46*sc} {30*sc},{-46*sc} q{30*sc},{0} {30*sc},{46*sc} Z" fill="#e9b27a" stroke="{L}" stroke-width="{6*sc:.1f}"/>'
        s += f'<ellipse cx="{cx+dx*sc}" cy="{cy-22*sc}" rx="{9*sc}" ry="{5*sc}" fill="#f6d2a8"/>'
    return s
def sofa(x, y, w):
    s = f'<rect x="{x}" y="{y-150}" width="{w}" height="120" rx="34" fill="#dfe4ec" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="{x-30}" y="{y-80}" width="70" height="110" rx="26" fill="#d2d8e2" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="{x+w-40}" y="{y-80}" width="70" height="110" rx="26" fill="#d2d8e2" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="{x+30}" y="{y-60}" width="{w-60}" height="70" rx="18" fill="#e9edf3" stroke="{L}" stroke-width="{W}"/>'
    return s

def scene_tea():
    s = room()
    s += window(470, 70, 340, 230)
    s += sofa(330, 520, 620)
    s += f'<rect x="1080" y="300" width="130" height="190" rx="10" fill="#c99a6b" stroke="{L}" stroke-width="{W}"/>'
    s += f'<line x1="1080" y1="395" x2="1210" y2="395" stroke="{L}" stroke-width="5"/>'
    s += f'<circle cx="1145" cy="350" r="7" fill="{L}"/><circle cx="1145" cy="445" r="7" fill="{L}"/>'
    s += f'<path d="M1120,300 q-30,-80 25,-120 q50,40 25,120 Z" fill="#8cc78a" stroke="{L}" stroke-width="6"/>'
    # ひくい つくえ
    s += f'<path d="M210,560 L1070,560 L1130,640 L150,640 Z" fill="#c98f5a" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    s += f'<rect x="150" y="640" width="980" height="34" rx="6" fill="#a8703f" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="190" y="674" width="34" height="46" fill="#a8703f" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="1056" y="674" width="34" height="46" fill="#a8703f" stroke="{L}" stroke-width="{W}"/>'
    # おぼん
    s += f'<ellipse cx="640" cy="600" rx="300" ry="62" fill="#b0623f" stroke="{L}" stroke-width="{W}"/>'
    s += f'<ellipse cx="640" cy="592" rx="270" ry="48" fill="#c9774f"/>'
    s += cup(520, 612, 1.0, '#9fd3a8')
    s += cup(660, 612, 1.0, '#f4c7c3')
    s += manju(800, 600, 0.9)
    return svg(s)

def street():
    s = '<rect width="1280" height="720" fill="#bfe3fb"/>'
    s += '<ellipse cx="260" cy="110" rx="110" ry="40" fill="#fff"/><ellipse cx="330" cy="90" rx="80" ry="44" fill="#fff"/>'
    s += '<ellipse cx="980" cy="140" rx="120" ry="40" fill="#fff"/>'
    s += f'<path d="M0,330 Q320,260 640,320 T1280,300 L1280,420 L0,420 Z" fill="#a9d6a0"/>'
    for x, c in ((150, '#f7d9b8'), (520, '#f3e3c3')):
        s += f'<rect x="{x}" y="230" width="230" height="190" fill="{c}" stroke="{L}" stroke-width="{W}"/>'
        s += f'<path d="M{x-25},235 L{x+115},150 L{x+255},235 Z" fill="#b65f4b" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
        s += f'<rect x="{x+40}" y="280" width="60" height="55" fill="#bfe3fb" stroke="{L}" stroke-width="5"/>'
        s += f'<rect x="{x+140}" y="300" width="56" height="120" fill="#a8703f" stroke="{L}" stroke-width="5"/>'
    s += f'<rect x="900" y="250" width="26" height="180" fill="#8b5a36" stroke="{L}" stroke-width="6"/>'
    s += f'<circle cx="913" cy="225" r="80" fill="#7fbf73" stroke="{L}" stroke-width="{W}"/>'
    s += f'<circle cx="868" cy="250" r="46" fill="#8fcb82" stroke="{L}" stroke-width="{W}"/>'
    s += f'<rect x="0" y="390" width="1280" height="60" fill="#e8dccb" stroke="{L}" stroke-width="5"/>'
    for x in range(0, 1280, 120):
        s += f'<line x1="{x}" y1="390" x2="{x}" y2="450" stroke="#c9b9a2" stroke-width="4"/>'
    s += f'<rect x="0" y="450" width="1280" height="270" fill="#d9dde3"/>'
    for x in range(-100, 1400, 210):
        s += f'<line x1="{x}" y1="450" x2="{x-160}" y2="720" stroke="#bcc2cb" stroke-width="5"/>'
    s += f'<line x1="0" y1="450" x2="1280" y2="450" stroke="{L}" stroke-width="5"/>'
    return s
def hanky(cx, cy, rot=0, sc=1.0):
    g = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({sc})">'
    g += f'<path d="M-95,-70 L95,-80 L100,70 L-100,78 Z" fill="#a9d8f5" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    for t in (-50, 0, 50):
        g += f'<line x1="{t}" y1="-76" x2="{t+3}" y2="74" stroke="#7fbce6" stroke-width="10"/>'
        g += f'<line x1="-97" y1="{t}" x2="98" y2="{t-4}" stroke="#7fbce6" stroke-width="10"/>'
    g += f'<path d="M-95,-70 L95,-80 L100,70 L-100,78 Z" fill="none" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    g += '</g>'
    return g
def sparkle(x, y, r=26, c='#f9c74f'):
    return (f'<path d="M{x},{y-r} Q{x+r*0.18},{y-r*0.18} {x+r},{y} Q{x+r*0.18},{y+r*0.18} {x},{y+r} '
            f'Q{x-r*0.18},{y+r*0.18} {x-r},{y} Q{x-r*0.18},{y-r*0.18} {x},{y-r} Z" fill="{c}" stroke="{L}" stroke-width="4"/>')
def scene_hanky_drop():
    s = street()
    s += f'<ellipse cx="620" cy="625" rx="170" ry="26" fill="#000" opacity=".08"/>'
    s += hanky(620, 590, -8, 1.25).replace('rotate(-8)', 'rotate(-8) skewX(-20) scale(1,0.55)')
    s += sparkle(820, 500, 32) + sparkle(420, 530, 22) + sparkle(760, 640, 16)
    return svg(s)
def scene_hanky_give():
    s = street()
    # 右から のびる そで と 手。ハンカチの 角を つまんで さしだす
    s += f'<path d="M1300,300 L1030,330 Q990,336 986,372 L984,420 Q988,452 1026,456 L1300,480 Z" fill="#3d5a99" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    s += f'<rect x="958" y="322" width="44" height="142" rx="16" fill="#e9edf3" stroke="{L}" stroke-width="{W}"/>'
    # ハンカチ（角を 上に して たれさがる）
    s += '<g transform="translate(800,520) rotate(45)">'
    s += f'<rect x="-120" y="-120" width="240" height="240" rx="6" fill="#a9d8f5" stroke="{L}" stroke-width="{W}"/>'
    for t in (-60, 0, 60):
        s += f'<line x1="{t}" y1="-118" x2="{t}" y2="118" stroke="#7fbce6" stroke-width="12"/>'
        s += f'<line x1="-118" y1="{t}" x2="118" y2="{t}" stroke="#7fbce6" stroke-width="12"/>'
    s += f'<rect x="-120" y="-120" width="240" height="240" rx="6" fill="none" stroke="{L}" stroke-width="{W}"/>'
    s += '</g>'
    # 手（にぎった 形）
    s += f'<path d="M962,350 Q900,330 852,348 Q818,362 812,392 Q808,428 840,440 Q890,456 962,440 Z" fill="#fcd9b8" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    s += f'<path d="M846,372 Q872,362 900,372 M842,404 Q872,396 902,404" fill="none" stroke="#e7b48f" stroke-width="5" stroke-linecap="round"/>'
    s += f'<path d="M830,352 Q796,330 790,356 Q786,384 818,392" fill="#fcd9b8" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    s += sparkle(560, 380, 32) + sparkle(640, 690, 20) + sparkle(1010, 560, 22)
    return svg(s)

def party_room():
    s = room('#fdeef0', '#e3b98a', 540)
    # かざり（三角の旗）
    cols = ['#f28b82', '#fbbc04', '#81c995', '#8ab4f8', '#c58af9']
    s += f'<path d="M40,60 Q640,170 1240,60" fill="none" stroke="{L}" stroke-width="5"/>'
    for i in range(14):
        t = (i + 0.5) / 14; x = 40 + 1200 * t; y = 60 + 110 * 4 * t * (1 - t) * 0.92
        s += f'<path d="M{x-34},{y-4} L{x+34},{y+2} L{x+2},{y+62} Z" fill="{cols[i%5]}" stroke="{L}" stroke-width="5" stroke-linejoin="round"/>'
    # ふうせん
    for (x, y, c) in ((150, 250, '#f28b82'), (240, 210, '#8ab4f8'), (1110, 230, '#fbbc04'), (1190, 280, '#81c995')):
        s += f'<path d="M{x},{y+70} q-14,60 10,120" fill="none" stroke="{L}" stroke-width="4"/>'
        s += f'<ellipse cx="{x}" cy="{y}" rx="52" ry="64" fill="{c}" stroke="{L}" stroke-width="{W}"/>'
        s += f'<ellipse cx="{x-18}" cy="{y-24}" rx="10" ry="16" fill="#fff" opacity=".6"/>'
    # テーブル
    s += f'<path d="M120,520 L1160,520 L1230,640 L50,640 Z" fill="#fff6f0" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    s += f'<path d="M50,640 L1230,640 L1230,690 Q1100,720 960,690 Q820,720 640,690 Q460,720 320,690 Q180,720 50,690 Z" fill="#f9d5d3" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    # お皿
    for x in (260, 1020):
        s += f'<ellipse cx="{x}" cy="590" rx="90" ry="26" fill="#fff" stroke="{L}" stroke-width="6"/>'
        s += f'<line x1="{x+60}" y1="570" x2="{x+110}" y2="545" stroke="#b0b7c3" stroke-width="8" stroke-linecap="round"/>'
    return s
def cake(lit=True):
    s = f'<ellipse cx="640" cy="600" rx="230" ry="44" fill="#fff" stroke="{L}" stroke-width="{W}"/>'
    s += f'<path d="M450,420 L830,420 L830,580 Q640,624 450,580 Z" fill="#fff8f0" stroke="{L}" stroke-width="{W}" stroke-linejoin="round"/>'
    s += f'<path d="M450,500 Q640,540 830,500 L830,528 Q640,566 450,528 Z" fill="#f4a6b5" stroke="{L}" stroke-width="5"/>'
    s += f'<ellipse cx="640" cy="420" rx="190" ry="40" fill="#fffdf8" stroke="{L}" stroke-width="{W}"/>'
    for i in range(8):
        a = math.pi * 2 * i / 8; x = 640 + 150 * math.cos(a); y = 420 + 28 * math.sin(a)
        s += f'<path d="M{x-16},{y+4} q0,-26 16,-30 q16,4 16,30 q-16,10 -32,0 Z" fill="#e8455b" stroke="{L}" stroke-width="4"/>'
        s += f'<path d="M{x-8},{y-24} l8,-8 l8,8" fill="#5aa65a" stroke="{L}" stroke-width="3"/>'
    for i, x in enumerate((560, 610, 670, 720)):
        y = 400 + (8 if i in (0, 3) else 0)
        c = ['#8ab4f8', '#f9c74f', '#81c995', '#f28b82'][i]
        s += f'<rect x="{x-9}" y="{y-80}" width="18" height="80" rx="4" fill="{c}" stroke="{L}" stroke-width="5"/>'
        if lit:
            s += f'<path d="M{x},{y-138} q22,26 0,48 q-22,-22 0,-48 Z" fill="#ffd166" stroke="#f08a24" stroke-width="5"/>'
            s += f'<ellipse cx="{x}" cy="{y-104}" rx="5" ry="9" fill="#fff4c2"/>'
        else:
            s += f'<path d="M{x},{y-86} q-16,-22 0,-40 q16,-18 -4,-44" fill="none" stroke="#a8b0bd" stroke-width="7" stroke-linecap="round" opacity=".85"/>'
    return s
def confetti(seed=3, n=46):
    rnd = random.Random(seed); cols = ['#f28b82', '#fbbc04', '#81c995', '#8ab4f8', '#c58af9']
    s = ''
    for i in range(n):
        x = rnd.uniform(60, 1220); y = rnd.uniform(140, 470); r = rnd.uniform(0, 180)
        if 420 < x < 860 and y > 280: continue
        s += f'<rect x="{x:.0f}" y="{y:.0f}" width="22" height="12" rx="3" fill="{rnd.choice(cols)}" stroke="{L}" stroke-width="3" transform="rotate({r:.0f} {x:.0f} {y:.0f})"/>'
    return s
def scene_cake_lit():
    return svg(party_room() + cake(True))
def scene_cake_out():
    s = party_room() + cake(False) + confetti()
    # はくしゅ の しるし
    for (x, y) in ((330, 330), (950, 330)):
        s += f'<path d="M{x-40},{y} l-26,-18 M{x},{y-30} l0,-30 M{x+40},{y} l26,-18" stroke="#f08a24" stroke-width="8" stroke-linecap="round"/>'
    return svg(s)

SC = {k: v for k, v in {'p1': scene_tea, 'k1': scene_hanky_drop, 'k2': scene_hanky_give, 'o1': scene_cake_lit, 'o2': scene_cake_out}.items() if len(sys.argv) < 2 or k in sys.argv[1:]}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        for k, f in SC.items():
            os.makedirs(f'{HERE}/out', exist_ok=True); open(f'{HERE}/out/{k}.svg', 'w').write(f())
            await pg.set_content('<body style="margin:0">' + f() + '</body>')
            await pg.screenshot(path=f'{HERE}/out/{k}.png')
            Image.open(f'{HERE}/out/{k}.png').convert('RGB').save(f'{ROOT}/src/aisatsu_images/hana_{k}.webp', quality=86)
        await b.close()
asyncio.run(main())
