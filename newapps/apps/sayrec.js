/* ===== 文を 声に 出して 言う 練習の 共通の しくみ（名詞の練習（録音）・動詞の練習（録音）） =====
   空欄の ある 文を 見て、空欄に 合う ことばを 入れた 文 ぜんぶを 声に 出して 言う。
   録音 → 自分の 声を 聞く → こたえ（お手本の 読み上げ）→ 自分で 〇× を つける。
   ヒント（簡単：選択肢を 見る／普通・難しい：はじめの 1字）を 使って 言えたときは △（0.5点）。
   録った 声は いつも メニューに 渡す（職員へ 送るかは メニューが「声も送る」で 決める）。 */
function speakJa(text) {
  try {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text); u.lang = 'ja-JP'; u.rate = 0.85;
    window.speechSynthesis.speak(u);
  } catch (e) {}
}
const sayYomi = s => String(s).replace(/<rt>(.*?)<\/rt>/g, '[$1]').replace(/<[^>]+>/g, '').replace(/([一-鿿々〆ヶ]+)\[([ぁ-ゖー]+)\]/g, '$2');
function sayFirstMora(s) { const a = [...sayYomi(s)]; return a[0] + (/[ゃゅょぁぃぅぇぉ]/.test(a[1] || '') ? a[1] : ''); }
function sendVoice(t, label) { if (!t || !t.blob) return; try { window.parent.postMessage({ gg: 'audio', blob: t.blob, mime: t.mime, dur: t.dur, label }, '*'); } catch (e) {} }
let take = null, player = null;
function dropTake() { if (take && take.url) { try { URL.revokeObjectURL(take.url); } catch (e) {} } take = null; }
function stopPlay() { if (player) { try { player.pause(); } catch (e) {} player = null; } }
function stopAll() { stopPlay(); try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (e) {} }

/* D：{ stage(q)：問題の 画面（空欄は id="blank"）, ansHTML(q)：空欄に 入る ことば（ふりがな付き HTML）,
        full(q)：読み上げる 文 ぜんぶ（ふりがな なしの 文字）, opts(q)：選択肢（HTML の 一覧）, label(q)：記録の 名前 } */
function sayRender(D, q, lv, api) {
  dropTake(); stopAll();
  let hinted = false, shown = false;
  const hintKind = lv === 'easy' ? 'opts' : 'mora';
  $('stage').innerHTML = D.stage(q);
  const box = $('choices');
  box.className = 'choices say';
  box.innerHTML = `
    ${REC.can ? `<div class="say-row">
      <button class="rec-btn" id="recBtn" type="button"><span class="ic" aria-hidden="true">●</span><span class="lb" id="recLb">${R('録音[ろくおん]する')}</span></button>
      <button class="play-btn" id="playBtn" type="button" hidden><span class="ic" aria-hidden="true">▶</span><span class="lb">${R('自分[じぶん]の 声[こえ]を 聞[き]く')}</span></button>
    </div>
    <p class="rec-state" id="recState" aria-live="polite">${R('押[お]してから 文[ぶん]を ぜんぶ 言[い]って、言[い]い おわったら もう一度[いちど] 押[お]します')}</p>`
    : `<p class="rec-state">${R('声[こえ]に 出[だ]して 言[い]って みましょう（この 端末[たんまつ]では 録音[ろくおん]できません）')}</p>`}
    <div class="say-row cue">
      <button class="cue-btn" id="sayHintBtn" type="button"><span class="emo" aria-hidden="true">💡</span><span class="lb">${hintKind === 'opts' ? R('ヒント（えらぶ ことば）') : 'ヒント'}</span></button>
      <button class="cue-btn" id="ansBtn" type="button"><span class="lb">${R('こたえを 見[み]る')}</span></button>
    </div>
    <div class="say-hint" id="sayHint" hidden></div>
    <div class="judge" id="judge" hidden>
      <p class="j-q">${R('言[い]えましたか？')}<small>${R('文[ぶん]を ぜんぶ 言[い]えたら「言[い]えた」です')}</small></p>
      <div class="say-row">
        <button class="j-btn ok" id="jOk" type="button"><b>〇</b><span class="lb">${R('言[い]えた')}</span></button>
        <button class="j-btn ng" id="jNg" type="button"><b>×</b><span class="lb">${R('言[い]えなかった')}</span></button>
      </div>
    </div>`;
  if (REC.can) {
    const recBtn = $('recBtn'), playBtn = $('playBtn'), st = $('recState');
    const idle = () => { recBtn.classList.remove('on'); $('recLb').innerHTML = take ? R('録[と]り直[なお]す') : R('録音[ろくおん]する'); document.body.dataset.rec = ''; };
    recBtn.addEventListener('click', async () => {
      if (api.locked) return;
      if (REC.busy()) { REC.stop(); return; }
      stopAll();
      recBtn.classList.add('on'); $('recLb').innerHTML = R('とめる'); document.body.dataset.rec = '1';
      const ok = await REC.start({
        max: 30,
        onTick: s => { st.innerHTML = R('録音中[ろくおんちゅう]') + `… <b>${s}</b>` + R('秒[びょう]') + '　' + R('言[い]い おわったら「とめる」'); },
        onDone: t => {
          idle();
          if (!t) { st.innerHTML = R('音[おと]が 録[と]れませんでした。もう一度[いちど] どうぞ'); return; }
          dropTake(); take = t; idle();
          sendVoice(t, D.label(q));
          playBtn.hidden = false;
          st.innerHTML = R('録音[ろくおん]しました。「自分[じぶん]の 声[こえ]を 聞[き]く」で 聞[き]けます');
        },
        onError: code => { idle(); st.innerHTML = R(REC_ERR[code] || REC_ERR.unsupported); },
      });
      if (!ok) idle();
    });
    playBtn.addEventListener('click', () => {
      if (!take || REC.busy()) return;
      stopAll();
      player = new Audio(take.url);
      player.play().catch(() => { st.innerHTML = R('再生[さいせい]できませんでした'); });
    });
  }
  $('sayHintBtn').addEventListener('click', () => {
    if (shown || api.locked) return;
    hinted = true;
    const h = $('sayHint');
    h.innerHTML = hintKind === 'opts'
      ? `<span class="sh-t">${R('この 中[なか]の どれかが 入[はい]ります')}</span><span class="sh-opts">${D.opts(q).map(o => `<span class="sh-o">${o}</span>`).join('')}</span>`
      : `<span class="sh-t">${R('はじめの 字[じ]')}</span><span class="sh-opts"><span class="sh-o">${sayFirstMora(D.ansHTML(q))}…</span></span>`;
    h.hidden = false;
    $('sayHintBtn').disabled = true;
  });
  $('ansBtn').addEventListener('click', () => {
    if (!shown && api.locked) return;
    if (REC.busy()) REC.stop();
    stopPlay();
    if (!shown) {
      shown = true;
      const b = $('blank'); if (b) { b.innerHTML = D.ansHTML(q); b.classList.add('filled', 'reveal'); }
      $('sayHint').hidden = true; $('sayHintBtn').disabled = true;
      $('ansBtn').innerHTML = '<span class="emo" aria-hidden="true">🔊</span><span class="lb">' + R('お手本[てほん]を 聞[き]く') + '</span>';
      $('judge').hidden = false;
      try { $('judge').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {}
    }
    speakJa(D.full(q));
  });
  $('jOk').addEventListener('click', () => api.score(hinted ? 0.5 : 1));
  $('jNg').addEventListener('click', () => api.score(0));
}
/* 〇×を つけた あとも、自分の 声と お手本は 聞き返せる */
function sayOnEnd() {
  $('judge').hidden = true;
  ['playBtn', 'ansBtn'].forEach(id => { const b = $(id); if (b) b.disabled = false; });
  const r = $('recBtn'); if (r) r.hidden = true;
  const h = $('sayHintBtn'); if (h) h.hidden = true;
  const st = $('recState'); if (st && REC.can) st.innerHTML = take ? R('もう一度[いちど] 聞[き]いて くらべて みましょう') : '';
}
const SAY_COMMON = {
  noReview: true,   // 声で こたえる 練習なので、まちがえた 問題の 復習は 付けない
  instr() { return '空[あ]いている ところに 合[あ]う ことばを 入[い]れて、文[ぶん]を ぜんぶ 声[こえ]に 出[だ]して 言[い]いましょう'; },
  onEnd: sayOnEnd,
  reveal() {},
  legend: '〇 = 言[い]えた（1点[てん]）　△ = ヒントを 見[み]て 言[い]えた（0.5点[てん]）　× = 言[い]えなかった（0点[てん]）',
  onFinish() { stopAll(); REC.release(); dropTake(); document.body.dataset.rec = ''; },
  onQuit() { stopAll(); REC.release(); dropTake(); document.body.dataset.rec = ''; },
};
