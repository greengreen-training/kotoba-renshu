"""絵の ことば（146語）の 絵のテスト（2026-12-08〜。tools/pw_images。毎晩 10枚ずつ 作る）
   ・一覧（manifest）：146語・絵文字と ファイル名が 重ならない・アプリの ことばと 同じ・できた 絵の ファイルが ある
   ・全部 そろう までは アプリは 絵文字の まま（live が false なら 絵の 一覧は 空）
   ・絵が ある ときは 絵文字の かわりに 絵（大きさは 絵文字と 同じ くらい）。読みこめない ときは 絵文字に もどる
   ・pw.py add：白い 背景が すける・512×512"""
import os as _os, json, subprocess, tempfile
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CHROME = _os.environ.get("CHROME") or ("/usr/bin/google-chrome" if _os.path.exists("/usr/bin/google-chrome") else None)
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
BAD = []
def check(name, ok, info=""):
    print(("OK  " if ok else "NG  ") + name, "" if ok else info)
    if not ok: BAD.append(name)
man = json.load(open(f"{ROOT}/tools/pw_images/manifest.json", encoding="utf-8"))
words = json.loads(subprocess.run(["node", "-e", "const fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');eval(s.replace(/^const /gm,'var ').replace(/^function /gm,'var _f=function '));console.log(JSON.stringify(PW_DATA.map(d=>[d[0],d[1].replace(/\\[[^\\]]*\\]/g,'')])))", f"{ROOT}/newapps/apps/picwords.js"], capture_output=True, text=True, check=True).stdout)
it = man["items"]
check("一覧：146語・絵文字と ファイル名が 重ならない", len(it) == 146 and len({x["emo"] for x in it}) == 146 and len({x["file"] for x in it}) == 146)
check("一覧の ことば＝アプリの ことば", sorted([x["emo"], x["word"]] for x in it) == sorted(words), "ずれ")
done = [x for x in it if x["done"]]
check(f"できた 絵（{len(done)}枚）の ファイルが ある", all(_os.path.exists(f"{ROOT}/src/pw_images/{x['file']}") for x in done))
check("できた 絵は 512×512・すける 背景", all(Image.open(f"{ROOT}/src/pw_images/{x['file']}").size == (512, 512) and Image.open(f"{ROOT}/src/pw_images/{x['file']}").getpixel((2, 2))[3] == 0 for x in done))
check("組み立てで images に 入る", all(_os.path.exists(f"{ROOT}/work/deliver/netlify/images/{x['file']}") for x in done))
# pw.py add の 白い 背景を すける しかけ
d = tempfile.mkdtemp(); src = f"{d}/a.png"
im = Image.new("RGB", (400, 300), "white"); g = ImageDraw.Draw(im); g.ellipse((120, 60, 280, 240), fill=(230, 80, 80), outline=(20, 30, 70), width=10); g.ellipse((180, 120, 220, 160), fill="white"); im.save(src)
import importlib.util
spec = importlib.util.spec_from_file_location("pw", f"{ROOT}/tools/pw_images/pw.py"); pw = importlib.util.module_from_spec(spec); spec.loader.exec_module(pw)
pw.clean(src, f"{d}/o.webp"); o = Image.open(f"{d}/o.webp")
check("pw.py：外の 白は すけ、絵の 中の 白は 残る・512×512", o.size == (512, 512) and o.getpixel((3, 3))[3] == 0 and o.getpixel((256, 256))[3] == 255, (o.size, o.getpixel((3, 3)), o.getpixel((256, 256))))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]); errs = []
    pg = b.new_page(viewport={"width": 900, "height": 900}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(800)
    pg.click('.app[data-app="kiku"]'); pg.wait_for_timeout(1200)
    f = [x for x in pg.frames if x != pg.main_frame][0]
    n = f.evaluate("Object.keys(PW_IMG).length")
    check("全部 そろう までは 絵の 一覧は 空（絵文字の まま）" if not man["live"] else "公開中：絵の 一覧に 146語", n == (146 if man["live"] else 0), n)
    if done:
        x = done[0]
        r = f.evaluate("""async ([emo, file]) => {
          PW_IMG[emo] = file; PW_IMG['🧪'] = 'pw_nai.webp';
          const box = document.createElement('div'); box.innerHTML = `<span class="emo" style="font-size:100px">${pwPic(emo)}</span><span class="emo" id="ng" style="font-size:100px">${pwPic('🧪')}</span>`; document.body.appendChild(box);
          const img = box.querySelector('img'); await new Promise(r => { if (img.complete) r(); else { img.onload = r; setTimeout(r, 3000); } }); await new Promise(r => setTimeout(r, 600));
          const ng = document.getElementById('ng');
          return { w: img.naturalWidth, size: Math.round(img.getBoundingClientRect().width), fb: ng.innerText, fbImg: !!ng.querySelector('img') }; }""", [x["emo"], x["file"]])
        check("絵が ある ことばは 絵（大きさは 絵文字と 同じ くらい）", r["w"] == 512 and 100 <= r["size"] <= 125, r)
        check("読みこめない 絵は 絵文字に もどる", r["fb"] == "🧪" and not r["fbImg"], r)
    check("ページの エラーなし", not errs, errs[:3])
    b.close()
print("BAD", BAD)
raise SystemExit(1 if BAD else 0)
