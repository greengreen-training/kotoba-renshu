/* 一文字を言おう：大きく 出た ひらがな 1字を 声に 出して 言う（例：「あ」）。
   簡単：あ・か・さ・た・な行／普通：清音 ぜんぶ（を・ん を のぞく）／難しい：濁音・半濁音・を・ん も 入る */
/*@@REC@@*/
/*@@SAYWORD@@*/
const OS_ROWS = [
  { key:'a',  name:'あ行', k:'あいうえお' }, { key:'ka', name:'か行', k:'かきくけこ' }, { key:'sa', name:'さ行', k:'さしすせそ' },
  { key:'ta', name:'た行', k:'たちつてと' }, { key:'na', name:'な行', k:'なにぬねの' }, { key:'ha', name:'は行', k:'はひふへほ' },
  { key:'ma', name:'ま行', k:'まみむめも' }, { key:'ya', name:'や行', k:'やゆよ' }, { key:'ra', name:'ら行', k:'らりるれろ' },
  { key:'wa', name:'わ行', k:'わ' },
  { key:'ga', name:'が行', k:'がぎぐげご', hard:true }, { key:'za', name:'ざ行', k:'ざじずぜぞ', hard:true }, { key:'da', name:'だ行', k:'だでど', hard:true },
  { key:'ba', name:'ば行', k:'ばびぶべぼ', hard:true }, { key:'pa', name:'ぱ行', k:'ぱぴぷぺぽ', hard:true }, { key:'wo', name:'を・ん', k:'をん', hard:true },
];
const OS_EASY = ['a', 'ka', 'sa', 'ta', 'na'];
const OS_ALL = OS_ROWS.flatMap(r => [...r.k].map(c => ({ c, row: r.key, hard: !!r.hard })));
const OS_SAY = { 'を': 'を', 'ん': 'ん' };
const OSAY = {
  stage: q => `<div class="sw-wrap"><div class="sw-big" lang="ja">${q.c}</div></div>`,
  say: q => OS_SAY[q.c] || q.c,
  key: q => q.c,
  rate: 0.7,
  max: 10,
};
const APP = Object.assign({}, SAYWORD_COMMON, {
  id: 'gg.onseki',
  levelDesc(lv) { return { easy:'あ・か・さ・た・な行[ぎょう]', normal:'ひらがな ぜんぶ（にごらない 音[おと]）', hard:'が・ざ・だ・ば・ぱ行[ぎょう]（にごる 音[おと]）も' }[lv]; },
  pool(lv) {
    const base = lv === 'easy' ? OS_ALL.filter(x => OS_EASY.includes(x.row)) : lv === 'normal' ? OS_ALL.filter(x => !x.hard) : OS_ALL;
    return topicPool(OS_ALL, x => x.row) || base;
  },
  make(lv) { return fillTo(this.pool(lv), SET_SIZE).map(x => ({ c: x.c, row: x.row })); },
  instr() { return '大[おお]きく 出[で]た 字[じ]を 声[こえ]に 出[だ]して 言[い]いましょう'; },
  render(q, lv, api) { sayWordRender(OSAY, q, lv, api); },
  itemLabel: q => q.c,
});
