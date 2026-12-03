/* 名詞の練習（録音）：名詞の練習と 同じ 問題（「＿＿を 飲む」）で、選ばずに 文 ぜんぶを 声に 出して 言う */
/*@@MEISHI_DATA@@*/
/*@@REC@@*/
/*@@SAYREC@@*/
const sentenceHTML = s => R(s).replace(/ /g, '<span class="sp"></span>').replace('＠', '<span class="blank" id="blank"></span>') + '。';
const MSAY = {
  stage: q => `<p class="sentence">${sentenceHTML(q.s)}</p>`,
  ansHTML: q => R(q.a),
  full: q => P(q.s).replace('＠', P(q.a)).replace(/ /g, '') + '。',
  opts: q => q.opts.map(o => R(o)),
  label: q => P(q.s).replace('＠', '［' + P(q.a) + '］').replace(/ /g, ''),
};
const APP = Object.assign({}, SAY_COMMON, {
  id: 'gg.meishirec',
  levelDesc(lv) { return { easy:'よく 使[つか]う ことば・ヒント：えらぶ ことばを 見[み]る', normal:'同[おな]じ 場面[ばめん]の ことば・ヒント：はじめの 1字[じ]', hard:'あまり 使[つか]わない ことば・ヒント：はじめの 1字[じ]' }[lv]; },
  make(lv) { return sample(MS[lv], SET_SIZE).map(q => Object.assign({}, q, { opts: shuffle([q.a].concat(sample(q.d, Math.min(q.d.length, lv === 'easy' ? 2 : 3)))) })); },
  render(q, lv, api) { sayRender(MSAY, q, lv, api); },
  fbText(q, pt) { return pt === 1 ? '〇 言[い]えました！' : pt === 0.5 ? '△ ヒントで 言[い]えました' : '× こたえ：「' + MSAY.full(q) + '」'; },
  answerText(q) { return `こたえ：「${R(q.s).replace('＠', R(q.a)).replace(/ /g, '')}。」`; },
  itemLabel: MSAY.label,
});
