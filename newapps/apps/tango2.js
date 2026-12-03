/* 2モーラのことば：よく 使う 2音の ことばを 見て 声に 出して 言う。
   ことばの きまり：小さい 字（ゃ・っ など）・ん・のばす 音 を ふくまない 2音で、2つの 母音が 同じでない ことば（例：いぬ・ねこ。×：かさ・もも）。
   簡単：ひらがな／普通：漢字と ふりがな／難しい：漢字だけ（ひらがなで 書く ことばは ひらがな） */
/*@@REC@@*/
/*@@SAYWORD@@*/
const T2_CATS = [
  { key:'body', name:'からだ', w:'指[ゆび] 足[あし] 口[くち] 骨[ほね] 顔[かお] 胸[むね] 首[くび] 腰[こし] 膝[ひざ] 汗[あせ] 声[こえ]' },
  { key:'nature', name:'しぜん・きせつ', w:'海[うみ] 空[そら] 雲[くも] 雨[あめ] 雪[ゆき] 風[かぜ] 水[みず] 池[いけ] 森[もり] 昼[ひる] 夜[よる] 夏[なつ] 春[はる] 秋[あき] 月[つき] 星[ほし] 枝[えだ]' },
  { key:'food', name:'たべもの', w:'肉[にく] 米[こめ] 梨[なし] 芋[いも] 豆[まめ] そば のり ねぎ えび たこ いか' },
  { key:'animal', name:'いきもの', w:'犬[いぬ] 猫[ねこ] 牛[うし] 馬[うま] 鳥[とり] 猿[さる] 熊[くま] 亀[かめ] 虫[むし] 羽[はね] あり' },
  { key:'life', name:'くらし', w:'家[いえ] 箸[はし] 船[ふね] 窓[まど] 紙[かみ] 駅[えき] 店[みせ] 町[まち] 村[むら] 糸[いと] 針[はり] 鍋[なべ] 鍵[かぎ] 寺[てら] 箱[はこ] 壁[かべ] 床[ゆか] 庭[にわ] 地図[ちず] 金[かね] 風呂[ふろ] 歌[うた] 夢[ゆめ] 熱[ねつ]' },
  { key:'other', name:'色・場所・人', w:'色[いろ] 青[あお] 白[しろ] 黒[くろ] 北[きた] 上[うえ] 下[した] 前[まえ] 人[ひと] 兄[あに] 姉[あね] 今[いま]' },
];
const T2_ALL = T2_CATS.flatMap(c => c.w.split(' ').map(s => {
  const m = s.match(/^([一-鿿々]+)\[([ぁ-ゖ]+)\]$/);
  return m ? { kanji: m[1], kana: m[2], cat: c.key } : { kanji: '', kana: s, cat: c.key };
}));
const T2_EASY = ['body', 'nature', 'food', 'animal'];
const t2Show = (w, lv) => !w.kanji || lv === 'easy' ? w.kana : lv === 'normal' ? `<ruby>${w.kanji}<rt>${w.kana}</rt></ruby>` : w.kanji;
const TSAY = {
  stage: (q, lv) => `<div class="sw-wrap"><div class="sw-big word" lang="ja">${t2Show(q, lv)}</div></div>`,
  say: q => q.kana,
  key: q => q.kana,
  rate: 0.75,
  max: 10,
};
const APP = Object.assign({}, SAYWORD_COMMON, {
  id: 'gg.tango2',
  levelDesc(lv) { return { easy:'ひらがなで 出[で]ます', normal:'漢字[かんじ]と ふりがなで 出[で]ます', hard:'漢字[かんじ]だけで 出[で]ます' }[lv]; },
  make(lv) {
    const pool = topicPool(T2_ALL, w => w.cat) || (lv === 'easy' ? T2_ALL.filter(w => T2_EASY.includes(w.cat)) : T2_ALL);
    return fillTo(pool, SET_SIZE).map(w => Object.assign({}, w));
  },
  instr() { return 'ことばを 声[こえ]に 出[だ]して 言[い]いましょう'; },
  render(q, lv, api) { sayWordRender(TSAY, q, lv, api); },
  itemLabel: q => (q.kanji ? q.kanji + '（' + q.kana + '）' : q.kana),
});
