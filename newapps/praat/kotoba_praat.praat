# ============================================================
#  ことばの練習：録音を まとめて しらべる Praat スクリプト
#  （Praat 6.1 以降。グリーン・グリーンの 成績一覧から 保存した 録音用）
#
#  使い方
#   1. この ファイルと 同じ フォルダに、しらべたい .wav が あることを 確かめる
#   2. Praat を 開き、メニューの「Praat」→「Open Praat script...」で この ファイルを 開く
#   3. 出てきた 窓の「Run」→「Run」を 押す
#   4. 同じ フォルダに「praat_results.csv」が できる（Excel で 開けます）
#
#  出す 値（1行が 1つの 録音）
#   file            ファイル名（一覧の list.csv の「ファイル名」と 同じ）
#   dur_s           録音の 長さ（秒）
#   onset_s         言い始めまで（秒。録音の はじめから 最初の 声まで）
#   speech_s        話している 時間の 合計（秒）
#   pauses          ポーズの 数（話している 間の だまっている 所。min_pause 秒 以上）
#   pause_total_s   ポーズの 合計（秒）
#   pause_mean_s    ポーズの 平均（秒）
#   pause_max_s     いちばん 長い ポーズ（秒）
#   longest_s       いちばん 長く 続いた 声（秒。のばす 声では 最長発声持続時間の 目安）
#   f0_mean_hz / f0_sd_hz / f0_min_hz / f0_max_hz   声の 高さ（基本周波数）の 平均・ばらつき・最小・最大
#   int_mean_db     声の 大きさの 平均（dB。マイクで かわるので、同じ 端末どうしで くらべる）
#   jitter_pct      ジッター（局所、%）
#   shimmer_pct     シマー（局所、%）
#   shimmer_db      シマー（局所、dB）
#   hnr_db          調波対雑音比（HNR、dB）
#   ※ ジッター・シマー・HNR は、のばす 声（「あー」）で 見るのが ふつうです。文や ことばの 録音では 参考に。
#
#  設定（かえるときは = の 右の 数字だけ）
pitch_floor = 75
pitch_ceiling = 600
silence_db = -25
min_pause = 0.25
min_sound = 0.08
# ============================================================

folder$ = defaultDirectory$
list = Create Strings as file list: "list", folder$ + "/*.wav"
n = Get number of strings
out$ = folder$ + "/praat_results.csv"
writeFileLine: out$, "file,dur_s,onset_s,speech_s,pauses,pause_total_s,pause_mean_s,pause_max_s,longest_s,f0_mean_hz,f0_sd_hz,f0_min_hz,f0_max_hz,int_mean_db,jitter_pct,shimmer_pct,shimmer_db,hnr_db"
for i to n
  selectObject: list
  name$ = Get string: i
  snd = Read from file: folder$ + "/" + name$
  dur = Get total duration
  # 話している 所と だまっている 所
  tg = To TextGrid (silences): 100, 0, silence_db, min_pause, min_sound, "silent", "sounding"
  nint = Get number of intervals: 1
  found = 0
  onset = undefined
  speech = 0
  npause = 0
  ptotal = 0
  pmax = 0
  longest = 0
  for k to nint
    lab$ = Get label of interval: 1, k
    t1 = Get start time of interval: 1, k
    t2 = Get end time of interval: 1, k
    if lab$ = "sounding"
      if found = 0
        onset = t1
        found = 1
      endif
      speech = speech + (t2 - t1)
      if t2 - t1 > longest
        longest = t2 - t1
      endif
    elsif k > 1 and k < nint
      npause = npause + 1
      ptotal = ptotal + (t2 - t1)
      if t2 - t1 > pmax
        pmax = t2 - t1
      endif
    endif
  endfor
  pmean = undefined
  if npause > 0
    pmean = ptotal / npause
  else
    pmax = undefined
  endif
  # 声の 高さ
  selectObject: snd
  pitch = To Pitch: 0, pitch_floor, pitch_ceiling
  f0mean = Get mean: 0, 0, "Hertz"
  f0sd = Get standard deviation: 0, 0, "Hertz"
  f0min = Get minimum: 0, 0, "Hertz", "Parabolic"
  f0max = Get maximum: 0, 0, "Hertz", "Parabolic"
  # 声の 大きさ
  selectObject: snd
  intens = To Intensity: pitch_floor, 0, "yes"
  imean = Get mean: 0, 0, "energy"
  # ジッター・シマー
  selectObject: snd
  pp = To PointProcess (periodic, cc): pitch_floor, pitch_ceiling
  jit = Get jitter (local): 0, 0, 0.0001, 0.02, 1.3
  selectObject: snd, pp
  shim = Get shimmer (local): 0, 0, 0.0001, 0.02, 1.3, 1.6
  shimdb = Get shimmer (local_dB): 0, 0, 0.0001, 0.02, 1.3, 1.6
  # 調波対雑音比
  selectObject: snd
  harm = To Harmonicity (cc): 0.01, pitch_floor, 0.1, 1.0
  hnr = Get mean: 0, 0
  @num: dur, 3
  a$ = num.s$
  @num: onset, 3
  b$ = num.s$
  @num: speech, 3
  c$ = num.s$
  @num: ptotal, 3
  d$ = num.s$
  @num: pmean, 3
  e$ = num.s$
  @num: pmax, 3
  f$ = num.s$
  @num: longest, 3
  g$ = num.s$
  @num: f0mean, 1
  h$ = num.s$
  @num: f0sd, 1
  j$ = num.s$
  @num: f0min, 1
  k$ = num.s$
  @num: f0max, 1
  l$ = num.s$
  @num: imean, 1
  m$ = num.s$
  @num: jit * 100, 3
  o$ = num.s$
  @num: shim * 100, 3
  p$ = num.s$
  @num: shimdb, 3
  q$ = num.s$
  @num: hnr, 2
  r$ = num.s$
  appendFileLine: out$, name$, ",", a$, ",", b$, ",", c$, ",", string$(npause), ",", d$, ",", e$, ",", f$, ",", g$, ",", h$, ",", j$, ",", k$, ",", l$, ",", m$, ",", o$, ",", p$, ",", q$, ",", r$
  removeObject: snd, tg, pitch, intens, pp, harm
endfor
removeObject: list
writeInfoLine: "できました：", out$, "（", n, " 個の 録音）"

procedure num: .x, .d
  if .x = undefined
    .s$ = ""
  else
    .s$ = fixed$(.x, .d)
  endif
endproc
