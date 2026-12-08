import os as _os
ROOT = _os.environ.get("KR_ROOT") or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import html, os
W=f"{ROOT}/work"
tpl=open(f"{W}/seiseki_template.html",encoding="utf-8").read()
logo=open(f"{ROOT}/assets/logo_b64.txt").read().strip()
qr=open(f"{ROOT}/vendor/qrcode/qrcode.js",encoding="utf-8").read()
assert "</script" not in qr.lower()
gas=open(f"{W}/deliver/成績受け取りスクリプト.gs",encoding="utf-8").read()
import subprocess, json
topics=subprocess.run(["node",f"{ROOT}/scripts/extract_topics.js"],check=True,capture_output=True,text=True).stdout
json.loads(topics)
assert tpl.count("/*@@TOPICS@@*/{}")==1
tpl=tpl.replace("/*@@TOPICS@@*/{}",topics.replace("</","<\\/"))
pk=json.loads(subprocess.run(["node",f"{ROOT}/scripts/build_picks.js"],check=True,capture_output=True,text=True).stdout)
assert tpl.count("/*@@PICKS@@*/{}")==1 and tpl.count("/*@@QTYPES@@*/{}")==1
tpl=tpl.replace("/*@@PICKS@@*/{}",json.dumps(pk["picks"],ensure_ascii=False).replace("</","<\\/"))
tpl=tpl.replace("/*@@QTYPES@@*/{}",json.dumps(pk["types"],ensure_ascii=False).replace("</","<\\/"))
assert tpl.count("/*@@PICKSPEC@@*/{}")==1
tpl=tpl.replace("/*@@PICKSPEC@@*/{}",json.dumps(pk["spec"],ensure_ascii=False).replace("</","<\\/"))
aosdef=subprocess.run(["node",f"{ROOT}/scripts/extract_aos.js"],check=True,capture_output=True,text=True).stdout
assert tpl.count("/*@@AOS@@*/[]")==1
tpl=tpl.replace("/*@@AOS@@*/[]",aosdef.replace("</","<\\/"))
readings=subprocess.run(["node",f"{ROOT}/scripts/extract_readings.js"],check=True,capture_output=True,text=True).stdout
assert len(json.loads(readings))>100
assert tpl.count("/*@@READINGS@@*/{}")==1
# 声を しらべる 計算（newapps/voice_analysis.js。「声を 出す 練習」と 同じ もの）
va=open(f"{ROOT}/newapps/voice_analysis.js",encoding="utf-8").read()
assert "</script" not in va.lower() and tpl.count("/*@@VOICE_ANALYSIS@@*/")==1
tpl=tpl.replace("/*@@VOICE_ANALYSIS@@*/",va)
tpl=tpl.replace("/*@@READINGS@@*/{}",readings.replace("</","<\\/"))
# 録音を まとめて 保存するときに 入れる Praat の スクリプト（newapps/praat/kotoba_praat.praat。テストで Praat を 動かして 確かめる）
praat=open(f"{ROOT}/newapps/praat/kotoba_praat.praat",encoding="utf-8").read()
assert tpl.count("/*@@PRAAT@@*/\"\"")==1
tpl=tpl.replace("/*@@PRAAT@@*/\"\"",json.dumps(praat,ensure_ascii=False).replace("</","<\\/"))
# 版：組み立てた日時（日本時間）。アプリと成績一覧で同じにする（KR_VERSION があればそれを使う）
import datetime as _dt
VERSION = _os.environ.get("KR_VERSION") or _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")
assert tpl.count("@@VERSION@@")==1
out=tpl.replace("@@VERSION@@",VERSION).replace("@@LOGO@@",logo).replace("@@QRLIB@@",qr).replace("@@GAS_CODE@@",html.escape(gas, quote=False))
os.makedirs(f"{W}/deliver/netlify",exist_ok=True)
open(f"{W}/deliver/netlify/seiseki.html","w",encoding="utf-8").write(out)
import shutil; shutil.copy(f"{W}/グリーン・グリーン_ことばの練習.html", f"{W}/deliver/netlify/index.html")
print(len(out.encode()))
# 挨拶語トレーニングの絵（index.html と同じ場所の images フォルダ。hana_e1 は使わない）
os.makedirs(f"{W}/deliver/netlify/images", exist_ok=True)
for f in sorted(os.listdir(f"{ROOT}/src/aisatsu_images")):
    if f.endswith(".webp") and f != "hana_e1.webp":
        shutil.copy(f"{ROOT}/src/aisatsu_images/{f}", f"{W}/deliver/netlify/images/{f}")
# 絵の ことば（146語）の 絵（tools/pw_images。同じ images フォルダ。名前は pw_番号.webp）
if os.path.isdir(f"{ROOT}/src/pw_images"):
    for f in sorted(os.listdir(f"{ROOT}/src/pw_images")):
        if f.endswith(".webp"): shutil.copy(f"{ROOT}/src/pw_images/{f}", f"{W}/deliver/netlify/images/{f}")
print("images", len(os.listdir(f"{W}/deliver/netlify/images")))
