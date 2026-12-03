/* 動詞の練習（録音）：動詞の練習と 同じ 問題（「時計を ＿＿」）で、選ばずに 文 ぜんぶを 声に 出して 言う。
   反対の ことばは 2問 つづけて 出す（もとの 練習と 同じ） */
/*@@DOUSHI_DATA@@*/
/*@@REC@@*/
/*@@SAYREC@@*/
const DSAY = {
  stage: q => (q.prev ? `<p class="pair-label"><ruby>反対<rt>はんたい</rt></ruby>の <ruby>言葉<rt>ことば</rt></ruby></p><p class="pair-prev">${q.prev}<span class="arrow">⇔</span></p>` : '')
    + `<p class="sentence">${q.stemHtml}<span class="sp"></span><span class="blank" id="blank"></span>。</p>`,
  ansHTML: q => VERBS[q.answer].rubyHtml,
  full: q => q.stemHtml.replace(/<rt>.*?<\/rt>/g, '').replace(/<[^>]+>/g, '') + q.answer + '。',
  opts: q => q.opts.map(v => VERBS[v].rubyHtml),
  label: q => q.stemHtml.replace(/<rt>.*?<\/rt>/g, '').replace(/<[^>]+>/g, '') + '［' + q.answer + '］',
};
const APP = Object.assign({}, SAY_COMMON, {
  id: 'gg.doushirec',
  levelDesc(lv) { return { easy:'よく 使[つか]う ことば・ヒント：えらぶ ことばを 見[み]る', normal:'ヒント：はじめの 1字[じ]', hard:'にた 意味[いみ]の ことばも・ヒント：はじめの 1字[じ]' }[lv]; },
  make(lv) {
    const ds = DATASETS[lv];
    return buildQuestionOrder(ds).map(q => {
      let prev = null;
      if (q.pairId && q.pairOrder === 2) {
        const first = ds.find(x => x.pairId === q.pairId && x.pairOrder === 1);
        if (first) prev = first.stemHtml + ' ' + VERBS[first.answer].rubyHtml;
      }
      return Object.assign({}, q, { prev, opts: shuffle([q.answer].concat(q.distractors.slice(0, lv === 'easy' ? 2 : 3))) });
    });
  },
  instr(q) { return q.prev ? '上[うえ]の 文[ぶん]と 反対[はんたい]の ことばを 入[い]れて、文[ぶん]を ぜんぶ 声[こえ]に 出[だ]して 言[い]いましょう' : SAY_COMMON.instr(); },
  render(q, lv, api) { sayRender(DSAY, q, lv, api); },
  fbText(q, pt) { return pt === 1 ? '〇 言[い]えました！' : pt === 0.5 ? '△ ヒントで 言[い]えました' : '× こたえ：「' + DSAY.full(q) + '」'; },
  answerText(q) { return 'こたえ：「' + q.stemHtml + VERBS[q.answer].rubyHtml + '。」'; },
  itemLabel: DSAY.label,
});
