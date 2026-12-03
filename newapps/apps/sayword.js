/* ===== 見て 声に 出して 言う 練習の 共通の しくみ（一文字を言おう・ことばを言おう（2モーラ）・音ごとの発声） =====
   大きく 出た 字・ことばを 声に 出して 言う。録音 → 自分の 声を 聞く → お手本 → 自分で 〇× を つける。
   お手本を 聞いてから 言えた（まねして 言えた）ときは △（0.5点）。
   お手本は 端末の 読み上げ。職員（ST）が 録音した お手本が あれば そちらを 使う（window.GG_MODELS：問題の名前 → 声の URL）。
   録った 声は いつも メニューに 渡す（職員へ 送るかは メニューが「声も送る」で 決める）。 */
function speakJa(text, rate) {
  try {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text); u.lang = 'ja-JP'; u.rate = rate || 0.8;
    window.speechSynthesis.speak(u);
  } catch (e) {}
}
function sendVoice(t, label) { if (!t || !t.blob) return; try { window.parent.postMessage({ gg: 'audio', blob: t.blob, mime: t.mime, dur: t.dur, label }, '*'); } catch (e) {} }
let take = null, player = null, modelPlayer = null;
function dropTake() { if (take && take.url) { try { URL.revokeObjectURL(take.url); } catch (e) {} } take = null; }
function stopPlay() { [player, modelPlayer].forEach(p => { if (p) { try { p.pause(); } catch (e) {} } }); player = modelPlayer = null; }
function stopAll() { stopPlay(); try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (e) {} }
/* お手本を 鳴らす：STの 録音が あれば それ、なければ 読み上げ。
   window.GG_MODELS：{ 名前: true（受け取り先に ある）| 声の URL }、window.GG_MODEL_SRC：受け取り先の「?model=」まで（メニューが 入れる） */
const modelCache = {};
function modelSrc(key) {
  const M = window.GG_MODELS && typeof window.GG_MODELS === 'object' ? window.GG_MODELS : null;
  if (!M || !M[key]) return Promise.resolve(null);
  if (typeof M[key] === 'string') return Promise.resolve(M[key]);
  if (modelCache[key]) return modelCache[key];
  if (typeof window.GG_MODEL_SRC !== 'string' || !window.GG_MODEL_SRC) return Promise.resolve(null);
  return (modelCache[key] = fetch(window.GG_MODEL_SRC + encodeURIComponent(key), { cache: 'force-cache' }).then(r => r.json())
    .then(j => (j && j.ok && j.data ? 'data:' + (j.mime || 'audio/webm') + ';base64,' + j.data : null)).catch(() => { delete modelCache[key]; return null; }));
}
const hasModel = key => !!(window.GG_MODELS && window.GG_MODELS[key]);
function playModel(key, text, rate) {
  stopAll();
  if (!hasModel(key)) { speakJa(text, rate); return 'tts'; }
  modelSrc(key).then(u => {
    if (!u) { speakJa(text, rate); return; }
    modelPlayer = new Audio(u); modelPlayer.play().catch(() => speakJa(text, rate));
  });
  return 'st';
}

/* D：{ stage(q)：問題の 画面, say(q)：読み上げる 文字, key(q)：記録・お手本の 名前, rate?：読み上げの 速さ, note?(q)：口の 形などの 説明（HTML） } */
function sayWordRender(D, q, lv, api) {
  dropTake(); stopAll();
  let modeled = false;
  if (hasModel(D.key(q))) modelSrc(D.key(q));   // 先に 読んでおく（押してから 待たない）
  $('stage').innerHTML = D.stage(q, lv);
  const box = $('choices');
  box.className = 'choices say';
  box.innerHTML = `
    ${D.note && D.note(q) ? `<p class="sw-note">${D.note(q)}</p>` : ''}
    ${REC.can ? `<div class="say-row">
      <button class="rec-btn" id="recBtn" type="button"><span class="ic" aria-hidden="true">●</span><span class="lb" id="recLb">${R('録音[ろくおん]する')}</span></button>
      <button class="play-btn" id="playBtn" type="button" hidden><span class="ic" aria-hidden="true">▶</span><span class="lb">${R('自分[じぶん]の 声[こえ]を 聞[き]く')}</span></button>
    </div>
    <p class="rec-state" id="recState" aria-live="polite">${R('押[お]してから 言[い]って、言[い]い おわったら もう一度[いちど] 押[お]します')}</p>`
    : `<p class="rec-state">${R('声[こえ]に 出[だ]して 言[い]って みましょう（この 端末[たんまつ]では 録音[ろくおん]できません）')}</p>`}
    <div class="say-row cue">
      <button class="cue-btn" id="modelBtn" type="button"><span class="emo" aria-hidden="true">🔊</span><span class="lb">${R('お手本[てほん]を 聞[き]く')}</span>${hasModel(D.key(q)) ? '<span class="sw-st">ST</span>' : ''}</button>
      <button class="cue-btn" id="doneBtn" type="button"><span class="lb">${R('言[い]えたか つける')}</span></button>
    </div>
    <div class="judge" id="judge" hidden>
      <p class="j-q">${R('言[い]えましたか？')}<small>${R('お手本[てほん]を 聞[き]いてから まねして 言[い]えたときは △ に なります')}</small></p>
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
        max: D.max || 20,
        onTick: s => { st.innerHTML = R('録音中[ろくおんちゅう]') + `… <b>${s}</b>` + R('秒[びょう]') + '　' + R('言[い]い おわったら「とめる」'); },
        onDone: t => {
          idle();
          if (!t) { st.innerHTML = R('音[おと]が 録[と]れませんでした。もう一度[いちど] どうぞ'); return; }
          dropTake(); take = t; idle();
          sendVoice(t, D.key(q));
          playBtn.hidden = false;
          st.innerHTML = R('録音[ろくおん]しました。「自分[じぶん]の 声[こえ]を 聞[き]く」で 聞[き]けます');
          $('judge').hidden = false; $('doneBtn').hidden = true;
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
  $('modelBtn').addEventListener('click', () => {
    if (REC.busy()) REC.stop();
    if (!take && !api.locked) modeled = true;   // 録音より 前に お手本を 聞いた（まねして 言う）
    playModel(D.key(q), D.say(q), D.rate);
  });
  $('doneBtn').addEventListener('click', () => { if (REC.busy()) REC.stop(); $('judge').hidden = false; $('doneBtn').hidden = true; try { $('judge').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {} });
  $('jOk').addEventListener('click', () => api.score(modeled ? 0.5 : 1));
  $('jNg').addEventListener('click', () => api.score(0));
}
function sayWordOnEnd() {
  $('judge').hidden = true;
  ['playBtn', 'modelBtn'].forEach(id => { const b = $(id); if (b) b.disabled = false; });
  ['recBtn', 'doneBtn'].forEach(id => { const b = $(id); if (b) b.hidden = true; });
  const st = $('recState'); if (st && REC.can) st.innerHTML = take ? R('お手本[てほん]と くらべて みましょう') : '';
}
const SAYWORD_COMMON = {
  noReview: true,
  onEnd: sayWordOnEnd,
  reveal() {},
  fbText(q, pt) { return pt === 1 ? '〇 言[い]えました！' : pt === 0.5 ? '△ お手本[てほん]を 聞[き]いて 言[い]えました' : '× お手本[てほん]を 聞[き]いて、もう一度[いちど] 言[い]って みましょう'; },
  answerText() { return 'お手本[てほん]を 聞[き]いて みましょう'; },
  legend: '〇 = 言[い]えた（1点[てん]）　△ = お手本[てほん]を 聞[き]いて まねして 言[い]えた（0.5点[てん]）　× = 言[い]えなかった（0点[てん]）',
  onFinish() { stopAll(); REC.release(); dropTake(); document.body.dataset.rec = ''; },
  onQuit() { stopAll(); REC.release(); dropTake(); document.body.dataset.rec = ''; },
};
