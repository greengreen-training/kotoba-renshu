/* 絵の名前を言おう（呼称）：絵を 見て、その 名前を 声に 出して 言う。
   言えない ときは ヒントを 1つずつ：① どんな もの か（意味）→ ② はじめの 音 → ③ お手本（聞いて まねする）。
   〇＝ヒントなしで 言えた、△＝ヒント①か②で 言えた、×＝お手本を 聞いてから 言えた・言えなかった。
   記録には どこまで ヒントを 使ったかが 残る（「意味ヒントで」「語頭音ヒントで」「復唱で 言えた」）。
   簡単＝よく 使う ことば、普通＝ときどき 使う ことば、難しい＝あまり 使わない ことば。お題（仲間）で しぼれる。
   録った 声は いつも メニューに 渡す（職員へ 送るかは メニューが「声も送る」で 決める） */
/*@@REC@@*/
/*@@SAYWORD@@*/
/*@@PICWORDS@@*/
const KS_BTN = ['ヒント①　どんな もの？', 'ヒント②　はじめの 音[おと]', 'ヒント③　お手本[てほん]を 聞[き]く', 'もう一度[いちど] お手本[てほん]を 聞[き]く'];
const KS_NOTE_OK = ['ヒントなし', '意味ヒントで', '語頭音ヒントで', '復唱で 言えた'];
const KS_NOTE_NG = ['言えなかった', '意味ヒントの あと 言えなかった', '語頭音ヒントの あと 言えなかった', '復唱も むずかしかった'];
function ksShowWord(q) { const h = $('ksHint'); if (h) h.innerHTML = `<p class="ks-word" lang="ja">${R(q.w)}</p>`; }
const APP = {
  id: 'gg.koshou',
  noReview: true,
  levelDesc(lv) { return { easy:'よく 使[つか]う ことば（犬[いぬ]・傘[かさ] など）', normal:'ときどき 使[つか]う ことば（はさみ・救急車[きゅうきゅうしゃ] など）', hard:'あまり 使[つか]わない ことば（顕微鏡[けんびきょう]・クジャク など）' }[lv]; },
  make(lv) {
    const pool = topicPool(PW, w => w.cat) || PW.filter(w => w.band === PW_LV[lv]);
    return fillTo(pool, SET_SIZE).map(w => Object.assign({}, w));
  },
  instr() { return '絵[え]の 名前[なまえ]を 声[こえ]に 出[だ]して 言[い]いましょう'; },
  render(q, lv, api) {
    dropTake(); stopAll();
    let step = 0;
    q._step = 0;
    $('stage').innerHTML = `<div class="ks-wrap"><div class="ks-pic"><span class="emo" role="img" aria-label="絵">${pwPic(q.emo)}</span></div><div class="ks-hint" id="ksHint" aria-live="polite"></div></div>`;
    const box = $('choices');
    box.className = 'choices say';
    box.innerHTML = `
      ${REC.can ? `<div class="say-row">
        <button class="rec-btn" id="recBtn" type="button"><span class="ic" aria-hidden="true">●</span><span class="lb" id="recLb">${R('録音[ろくおん]する')}</span></button>
        <button class="play-btn" id="playBtn" type="button" hidden><span class="ic" aria-hidden="true">▶</span><span class="lb">${R('自分[じぶん]の 声[こえ]を 聞[き]く')}</span></button>
      </div>
      <p class="rec-state" id="recState" aria-live="polite">${R('押[お]してから 言[い]って、言[い]い おわったら もう一度[いちど] 押[お]します')}</p>`
      : `<p class="rec-state">${R('声[こえ]に 出[だ]して 言[い]って みましょう（この 端末[たんまつ]では 録音[ろくおん]できません）')}</p>`}
      <div class="say-row cue">
        <button class="cue-btn ks-hb" id="hintKs" type="button"><span class="emo" aria-hidden="true">💡</span><span class="lb" id="hintLb">${R(KS_BTN[0])}</span></button>
        <button class="cue-btn" id="doneBtn" type="button"><span class="lb">${R('言[い]えたか つける')}</span></button>
      </div>
      <div class="judge" id="judge" hidden>
        <p class="j-q">${R('言[い]えましたか？')}<small id="jNote">${R('ヒントなしで 言[い]えたら 〇、ヒントで 言[い]えたら △ に なります')}</small></p>
        <div class="say-row">
          <button class="j-btn ok" id="jOk" type="button"><b>〇</b><span class="lb">${R('言[い]えた')}</span></button>
          <button class="j-btn ng" id="jNg" type="button"><b>×</b><span class="lb">${R('言[い]えなかった')}</span></button>
        </div>
      </div>`;
    const hint = $('ksHint');
    $('hintKs').addEventListener('click', () => {
      if (api.locked) return;
      if (REC.busy()) REC.stop();
      if (step < 3) step++;
      q._step = step;
      if (step === 1) { hint.innerHTML = `<p class="ks-h1">${R(q.hint)}</p>`; speakJa(P(q.hint), 0.85); }
      else if (step === 2) { const h = pwHead(q.yomi); hint.innerHTML = `<p class="ks-h1">${R(q.hint)}</p><p class="ks-h2">「<b>${h}</b>」${R('で はじまる ことばです')}</p>`; speakJa(pwKata2Hira(h), 0.7); }
      else { ksShowWord(q); playModel(q.yomi, q.yomi, 0.8); }
      $('hintLb').innerHTML = R(KS_BTN[Math.min(step, 3)]);
      $('jNote').innerHTML = R(step === 0 ? 'ヒントなしで 言[い]えたら 〇、ヒントで 言[い]えたら △ に なります' : step < 3 ? 'ヒントで 言[い]えたら △ に なります' : 'お手本[てほん]を 聞[き]いて まねして 言[い]えたら、記録[きろく]に「復唱[ふくしょう]で 言[い]えた」と 残[のこ]ります');
    });
    if (REC.can) {
      const recBtn = $('recBtn'), playBtn = $('playBtn'), st = $('recState');
      const idle = () => { recBtn.classList.remove('on'); $('recLb').innerHTML = take ? R('録[と]り直[なお]す') : R('録音[ろくおん]する'); document.body.dataset.rec = ''; };
      recBtn.addEventListener('click', async () => {
        if (api.locked) return;
        if (REC.busy()) { REC.stop(); return; }
        stopAll();
        recBtn.classList.add('on'); $('recLb').innerHTML = R('とめる'); document.body.dataset.rec = '1';
        const ok = await REC.start({
          max: 15,
          onTick: s => { st.innerHTML = R('録音中[ろくおんちゅう]') + `… <b>${s}</b>` + R('秒[びょう]') + '　' + R('言[い]い おわったら「とめる」'); },
          onDone: t => {
            idle();
            if (!t) { st.innerHTML = R('音[おと]が 録[と]れませんでした。もう一度[いちど] どうぞ'); return; }
            dropTake(); take = t; idle();
            sendVoice(t, q.plain);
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
    $('doneBtn').addEventListener('click', () => { if (REC.busy()) REC.stop(); $('judge').hidden = false; $('doneBtn').hidden = true; try { $('judge').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {} });
    $('jOk').addEventListener('click', () => { S.qnote = KS_NOTE_OK[step]; q._ok = true; api.score(step === 0 ? 1 : step < 3 ? 0.5 : 0); });
    $('jNg').addEventListener('click', () => { S.qnote = KS_NOTE_NG[step]; q._ok = false; api.score(0); });
  },
  onEnd(q) {
    $('judge').hidden = true;
    ksShowWord(q);
    ['recBtn', 'doneBtn'].forEach(id => { const b = $(id); if (b) b.hidden = true; });
    const pb = $('playBtn'); if (pb) pb.disabled = false;
    const hb = $('hintKs'); if (hb) { hb.disabled = false; $('hintLb').innerHTML = R('お手本[てほん]を 聞[き]く'); hb.onclick = e => { e.stopImmediatePropagation(); playModel(q.yomi, q.yomi, 0.8); }; }
    const st = $('recState'); if (st && REC.can) st.innerHTML = take ? R('お手本[てほん]と くらべて みましょう') : '';
  },
  reveal() {},
  fbText(q, pt) {
    if (pt === 1) return '〇 言[い]えました！';
    if (pt === 0.5) return '△ ヒントで 言[い]えました';
    return q._ok ? 'お手本[てほん]を まねして 言[い]えました。つぎは ヒントで 言[い]って みましょう' : 'こたえを 聞[き]いて、もう一度[いちど] 言[い]って みましょう';
  },
  answerText(q) { return 'こたえは 「' + q.plain + '」 です'; },
  legend: '〇 = ヒントなしで 言[い]えた（1点[てん]）　△ = ヒントで 言[い]えた（0.5点[てん]）　× = お手本[てほん]を 聞[き]いてから・言[い]えなかった（0点[てん]）',
  itemLabel: q => q.plain,
  onFinish() { stopAll(); REC.release(); dropTake(); document.body.dataset.rec = ''; },
  onQuit() { stopAll(); REC.release(); dropTake(); document.body.dataset.rec = ''; },
};
