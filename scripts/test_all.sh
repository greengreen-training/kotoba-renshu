#!/usr/bin/env bash
# 組み立てたものを全部テストする（Playwright と Chrome または Chromium が必要）
cd "$(dirname "$0")"
bash ./serve.sh
fail=0
for t in validate.py test_apps.py test_suite.py test_hw_apps.py test_plan.py test_voice.py test_send.py test_cal.py test_homework.py test_review.py test_hassei.py test_voicemon.py test_sayrec.py test_sayword.py test_aos.py test_recs.py test_pick.py test_pick2.py test_kiku.py test_shoji.py test_game.py test_field.py test_aisatsu.py test_fb_compare.py test_rec_zip.py test_pw_images.py test_rec_phone.py test_bykind.py; do
  echo "=== $t"
  out=$(timeout 900 python3 "$t" 2>&1); echo "$out" | tail -4
  if echo "$out" | grep -qE "Traceback|^NG|BAD \[.+\]|BAD [1-9]"; then fail=1; echo "!!! $t に失敗があります"; fi
done
[ $fail = 0 ] && echo "全部 通りました" || { echo "失敗があります"; exit 1; }
