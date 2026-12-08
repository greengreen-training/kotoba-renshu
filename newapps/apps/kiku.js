/* 聞いて えらぼう（聴覚的理解）：読み上げを 聞いて こたえる。文字は 見せない（こたえた あとに 出す）。
   種類：ことば（聞いて 絵を えらぶ）・はい／いいえ（質問に こたえる）・指示（色と 形を 押す）・おはなし（短い 話を 聞いて こたえる）。
   「もう一度 聞く」を 押した 回数は 記録に 残る（「聞き直し 2回」）。読み上げが 使えない 端末では 文字で 出す */
/*@@PICWORDS@@*/
const KK_RATE = 0.85;
let kkCan = false;
try { kkCan = 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined'; } catch (e) {}
/* 読み上げ：texts を 順に。押した 時（指の 操作の 中）に 呼ぶ（iPhone は そうでないと 鳴らない ことが ある） */
function kkSay(texts) {
  if (!kkCan) return false;
  try {
    window.speechSynthesis.cancel();
    texts.forEach(t => { const u = new SpeechSynthesisUtterance(P(t)); u.lang = 'ja-JP'; u.rate = KK_RATE; window.speechSynthesis.speak(u); });
    return true;
  } catch (e) { return false; }
}
function kkStop() { try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (e) {} }

/* ---------- はい／いいえ（普通：仲間・ふだんの こと、難しい：知って いる こと・考える こと） ---------- */
const KK_YN = {
  normal: [
    ['りんごは くだものですか？', 'はい'], ['にんじんは くだものですか？', 'いいえ'], ['犬[いぬ]は 動物[どうぶつ]ですか？', 'はい'],
    ['バスは 乗[の]り物[もの]ですか？', 'はい'], ['鉛筆[えんぴつ]は 食[た]べ物[もの]ですか？', 'いいえ'], ['バナナは 黄色[きいろ]いですか？', 'はい'],
    ['雪[ゆき]は 白[しろ]いですか？', 'はい'], ['火[ひ]は 冷[つめ]たいですか？', 'いいえ'], ['魚[さかな]は 空[そら]を 飛[と]びますか？', 'いいえ'],
    ['鳥[とり]は 空[そら]を 飛[と]びますか？', 'はい'], ['猫[ねこ]は「ワンワン」と 鳴[な]きますか？', 'いいえ'], ['傘[かさ]は 雨[あめ]の 日[ひ]に 使[つか]いますか？', 'はい'],
    ['靴[くつ]は 頭[あたま]に かぶりますか？', 'いいえ'], ['牛乳[ぎゅうにゅう]は 飲[の]み物[もの]ですか？', 'はい'], ['太陽[たいよう]は 夜[よる]に 出[で]ますか？', 'いいえ'],
    ['耳[みみ]で 音[おと]を 聞[き]きますか？', 'はい'], ['目[め]で においを かぎますか？', 'いいえ'], ['冬[ふゆ]は 暑[あつ]いですか？', 'いいえ'],
    ['夏[なつ]は 暑[あつ]いですか？', 'はい'], ['はさみで 紙[かみ]を 切[き]りますか？', 'はい'], ['電車[でんしゃ]は 線路[せんろ]の 上[うえ]を 走[はし]りますか？', 'はい'],
    ['船[ふね]は 道路[どうろ]を 走[はし]りますか？', 'いいえ'], ['トマトは 赤[あか]いですか？', 'はい'], ['氷[こおり]は 熱[あつ]いですか？', 'いいえ'],
    ['箸[はし]で ごはんを 食[た]べますか？', 'はい'], ['ゾウは 小[ちい]さい 動物[どうぶつ]ですか？', 'いいえ'], ['キリンは 首[くび]が 長[なが]いですか？', 'はい'],
    ['うさぎは 耳[みみ]が 短[みじか]いですか？', 'いいえ'], ['お茶[ちゃ]は 飲[の]み物[もの]ですか？', 'はい'], ['机[つくえ]は 食[た]べられますか？', 'いいえ'],
  ],
  hard: [
    ['1年[いちねん]は 12か月[じゅうにかげつ]ですか？', 'はい'], ['1週間[いっしゅうかん]は 8日[ようか]ですか？', 'いいえ'], ['日曜日[にちようび]の つぎは 月曜日[げつようび]ですか？', 'はい'],
    ['3月[さんがつ]の つぎは 5月[ごがつ]ですか？', 'いいえ'], ['10円[じゅうえん]は 100円[ひゃくえん]より 高[たか]いですか？', 'いいえ'], ['富士山[ふじさん]は 日本[にほん]で いちばん 高[たか]い 山[やま]ですか？', 'はい'],
    ['氷[こおり]を あたためると 水[みず]に なりますか？', 'はい'], ['石[いし]は 水[みず]に うきますか？', 'いいえ'], ['お正月[しょうがつ]は 12月[じゅうにがつ]ですか？', 'いいえ'],
    ['朝[あさ]ごはんは 夜[よる]に 食[た]べますか？', 'いいえ'], ['冷蔵庫[れいぞうこ]は 食[た]べ物[もの]を 冷[ひ]やしますか？', 'はい'], ['医者[いしゃ]は 病院[びょういん]で 働[はたら]きますか？', 'はい'],
    ['手紙[てがみ]を 出[だ]す ときは ポストに 入[い]れますか？', 'はい'], ['消防車[しょうぼうしゃ]は 青[あお]い 色[いろ]ですか？', 'いいえ'], ['救急車[きゅうきゅうしゃ]は けがを した 人[ひと]を 運[はこ]びますか？', 'はい'],
    ['卵[たまご]は 牛[うし]が 産[う]みますか？', 'いいえ'], ['秋[あき]の つぎは 冬[ふゆ]ですか？', 'はい'], ['春[はる]の 前[まえ]は 夏[なつ]ですか？', 'いいえ'],
    ['1時間[いちじかん]は 60分[ろくじっぷん]ですか？', 'はい'], ['ペンギンは 空[そら]を 飛[と]びますか？', 'いいえ'], ['砂糖[さとう]は 甘[あま]いですか？', 'はい'],
    ['レモンは 甘[あま]いですか？', 'いいえ'], ['赤信号[あかしんごう]で 道[みち]を わたりますか？', 'いいえ'], ['7は 5より 大[おお]きい 数[かず]ですか？', 'はい'],
    ['雨[あめ]の 日[ひ]に 傘[かさ]を ささないと ぬれますか？', 'はい'], ['夜[よる]に なると 空[そら]が 明[あか]るく なりますか？', 'いいえ'], ['きのうの つぎの 日[ひ]は きょうですか？', 'はい'],
    ['電話[でんわ]で 遠[とお]くの 人[ひと]と 話[はな]せますか？', 'はい'], ['夏[なつ]に ストーブを つけますか？', 'いいえ'], ['100円[ひゃくえん]玉[だま] 2つで 200円[にひゃくえん]ですか？', 'はい'],
  ],
};

/* ---------- 指示（色と 形）：トークンテストの ような 課題 ---------- */
const KK_COL = [{ k: 'red', n: '赤[あか]い', c: '#d7263d' }, { k: 'blue', n: '青[あお]い', c: '#1f5fbf' }, { k: 'yellow', n: '黄色[きいろ]い', c: '#f2c200' }, { k: 'green', n: '緑[みどり]の', c: '#1d8a4e' }];
const KK_SHP = [{ k: 'circle', n: '丸[まる]' }, { k: 'square', n: '四角[しかく]' }, { k: 'tri', n: '三角[さんかく]' }];
const KK_SZ = [{ k: 'big', n: '大[おお]きい' }, { k: 'small', n: '小[ちい]さい' }];
const kkTokName = (t, sz) => (sz ? KK_SZ.find(s => s.k === t.s).n + ' ' : '') + KK_COL.find(c => c.k === t.c).n + ' ' + KK_SHP.find(s => s.k === t.p).n;
const kkSame = (a, b, sz) => a.c === b.c && a.p === b.p && (!sz || a.s === b.s);
function kkTokSVG(t) {
  const col = KK_COL.find(c => c.k === t.c).c, r = t.s === 'small' ? 0.62 : 1, sz = 80 * r, o = (100 - sz) / 2;
  const shape = t.p === 'circle' ? `<circle cx="50" cy="50" r="${sz / 2}"/>` : t.p === 'square' ? `<rect x="${o}" y="${o}" width="${sz}" height="${sz}" rx="4"/>`
    : `<polygon points="50,${o} ${o + sz},${o + sz * 0.92} ${o},${o + sz * 0.92}"/>`;
  return `<svg viewBox="0 0 100 100" aria-hidden="true"><g fill="${col}" stroke="rgba(0,0,0,.35)" stroke-width="2">${shape}</g></svg>`;
}
const KK_CMD = { easy: { n: 4, k: 1, sz: false }, normal: { n: 6, k: 2, sz: false }, hard: { n: 8, k: 2, sz: true, order: true } };
function kkMakeCmd(lv) {
  const L = KK_CMD[lv], all = [];
  KK_COL.forEach(c => KK_SHP.forEach(p => (L.sz ? KK_SZ : [{ k: 'big' }]).forEach(s => all.push({ c: c.k, p: p.k, s: s.k }))));
  for (let g = 0; g < 200; g++) {
    const toks = sample(all, L.n), tg = sample(toks, L.k);
    /* まぎらわしさ：めあての 色か 形か 大きさが 同じで、ほかが ちがう ものを 入れる */
    const near = tg.every(t => toks.some(x => x !== t && (x.c === t.c || x.p === t.p)));
    if (!near) continue;
    const say = tg.map(t => kkTokName(t, L.sz) + 'を');
    const text = L.k === 1 ? say[0] + ' 押[お]して ください' : L.order ? say[0] + ' 押[お]してから、' + say[1] + ' 押[お]して ください' : say[0].replace(/を$/, 'と') + ' ' + say[1] + ' 押[お]して ください';
    return { t: 'cmd', toks, tg: tg.map(t => toks.indexOf(t)), order: !!L.order, sz: L.sz, text };
  }
  return null;
}

/* ---------- おはなし：短い 話を 聞いて、質問に こたえる ---------- */
const KK_ST = [
  { lv: 'easy', s: ['けさ、田中[たなか]さんは パンを 食[た]べました。', 'それから、牛乳[ぎゅうにゅう]を 飲[の]みました。'],
    q: [['田中[たなか]さんは 何[なに]を 食[た]べましたか？', 'パン', ['ごはん', 'りんご']], ['田中[たなか]さんは 何[なに]を 飲[の]みましたか？', '牛乳[ぎゅうにゅう]', ['お茶[ちゃ]', 'コーヒー']]] },
  { lv: 'easy', s: ['花子[はなこ]さんは 犬[いぬ]と 散歩[さんぽ]に 行[い]きました。', '公園[こうえん]で 友[とも]だちに 会[あ]いました。'],
    q: [['花子[はなこ]さんは 何[なに]と 散歩[さんぽ]に 行[い]きましたか？', '犬[いぬ]', ['猫[ねこ]', '孫[まご]']], ['花子[はなこ]さんは どこで 友[とも]だちに 会[あ]いましたか？', '公園[こうえん]', ['駅[えき]', '病院[びょういん]']]] },
  { lv: 'easy', s: ['お父[とう]さんは 車[くるま]で 会社[かいしゃ]へ 行[い]きました。', 'お母[かあ]さんは 自転車[じてんしゃ]で 買[か]い物[もの]に 行[い]きました。'],
    q: [['お父[とう]さんは 何[なに]で 会社[かいしゃ]へ 行[い]きましたか？', '車[くるま]', ['自転車[じてんしゃ]', '電車[でんしゃ]']], ['お母[かあ]さんは どこへ 行[い]きましたか？', '買[か]い物[もの]', ['会社[かいしゃ]', '病院[びょういん]']]] },
  { lv: 'normal', s: ['日曜日[にちようび]に、山田[やまだ]さんは 電車[でんしゃ]で 海[うみ]へ 行[い]きました。', '海[うみ]で 魚[さかな]を つりました。', '夕方[ゆうがた]に バスで 帰[かえ]りました。'],
    q: [['山田[やまだ]さんは 何[なに]で 海[うみ]へ 行[い]きましたか？', '電車[でんしゃ]', ['バス', '車[くるま]']], ['山田[やまだ]さんは 何[なに]で 帰[かえ]りましたか？', 'バス', ['電車[でんしゃ]', '船[ふね]']]] },
  { lv: 'normal', s: ['きのうは 雨[あめ]でした。', '佐藤[さとう]さんは 家[いえ]で テレビを 見[み]ました。', '夜[よる]は カレーを 作[つく]りました。'],
    q: [['きのうは どんな 天気[てんき]でしたか？', '雨[あめ]', ['晴[は]れ', '雪[ゆき]']], ['佐藤[さとう]さんは 夜[よる]に 何[なに]を 作[つく]りましたか？', 'カレー', ['ラーメン', 'すし']]] },
  { lv: 'normal', s: ['鈴木[すずき]さんは 午前中[ごぜんちゅう]に 病院[びょういん]へ 行[い]きました。', '薬[くすり]を もらってから、', 'スーパーで 野菜[やさい]を 買[か]いました。'],
    q: [['鈴木[すずき]さんは 午前中[ごぜんちゅう]に どこへ 行[い]きましたか？', '病院[びょういん]', ['銀行[ぎんこう]', '学校[がっこう]']], ['鈴木[すずき]さんは スーパーで 何[なに]を 買[か]いましたか？', '野菜[やさい]', ['魚[さかな]', '肉[にく]']]] },
  { lv: 'hard', s: ['来週[らいしゅう]の 火曜日[かようび]は、孫[まご]の 誕生日[たんじょうび]です。', 'おばあさんは ケーキを 2つ 買[か]いました。', 'ひとつは いちご、もうひとつは チョコレートです。', '誕生日[たんじょうび]の 会[かい]は 午後[ごご]3時[さんじ]からです。'],
    q: [['孫[まご]の 誕生日[たんじょうび]は 何曜日[なんようび]ですか？', '火曜日[かようび]', ['木曜日[もくようび]', '日曜日[にちようび]']], ['誕生日[たんじょうび]の 会[かい]は 何時[なんじ]からですか？', '3時[さんじ]', ['2時[にじ]', '5時[ごじ]']]] },
  { lv: 'hard', s: ['木村[きむら]さんは 毎朝[まいあさ] 6時[ろくじ]に 起[お]きます。', '顔[かお]を 洗[あら]ってから、犬[いぬ]に えさを あげます。', 'そのあと 30分[さんじっぷん] 散歩[さんぽ]を して、', '7時[しちじ]に 朝[あさ]ごはんを 食[た]べます。'],
    q: [['木村[きむら]さんは 何時[なんじ]に 起[お]きますか？', '6時[ろくじ]', ['7時[しちじ]', '8時[はちじ]']], ['木村[きむら]さんは 何分[なんぷん] 散歩[さんぽ]を しますか？', '30分[さんじっぷん]', ['10分[じっぷん]', '60分[ろくじっぷん]']]] },
  { lv: 'hard', s: ['駅前[えきまえ]の 本屋[ほんや]は、月曜日[げつようび]が 休[やす]みです。', '開[ひら]くのは 朝[あさ]10時[じゅうじ]で、閉[し]まるのは 夜[よる]8時[はちじ]です。', '高橋[たかはし]さんは 水曜日[すいようび]の 夕方[ゆうがた]に、料理[りょうり]の 本[ほん]を 買[か]いに 行[い]きました。'],
    q: [['本屋[ほんや]の 休[やす]みは 何曜日[なんようび]ですか？', '月曜日[げつようび]', ['水曜日[すいようび]', '土曜日[どようび]']], ['高橋[たかはし]さんは 何[なん]の 本[ほん]を 買[か]いに 行[い]きましたか？', '料理[りょうり]', ['旅行[りょこう]', '花[はな]']]] },
];
const KK_STQ = KK_ST.flatMap((st, si) => st.q.map(([q, a, d]) => ({ lv: st.lv, si, q, a, d })));

/* ---------- ことば：聞いて 絵を えらぶ ---------- */
const KK_WORD = { easy: { bands: [1], n: 3, same: 0, snd: 0 }, normal: { bands: [1, 2], n: 4, same: 2, snd: 0 }, hard: { bands: [2, 3], n: 6, same: 3, snd: 2 } };
const kkHira = s => pwKata2Hira(s);
/* 音が にて いる：はじめの 音が 同じか、同じ 長さで 2字 以上 同じ 場所に 同じ 字 */
const kkSndNear = (a, b) => { const x = [...kkHira(a.yomi)], y = [...kkHira(b.yomi)]; if (pwHead(kkHira(a.yomi)) === pwHead(kkHira(b.yomi))) return true; return x.length === y.length && x.filter((c, i) => c === y[i]).length >= 2; };
function kkMakeWord(w, lv) {
  const L = KK_WORD[lv], n = optN(L.n, 2, 8), used = new Set([w.plain]), out = [];
  const take = (list, k) => { for (const x of shuffle(list)) { if (out.length >= n - 1 || k <= 0) break; if (!used.has(x.plain) && pwHead(kkHira(x.yomi)) !== '' ) { used.add(x.plain); out.push(x); k--; } } };
  if (lv === 'easy') take(PW.filter(x => x.cat !== w.cat && x.band <= 2 && pwHead(kkHira(x.yomi)) !== pwHead(kkHira(w.yomi))), n - 1);
  else {
    take(PW.filter(x => x.cat === w.cat), L.same);
    take(PW.filter(x => x.cat !== w.cat && kkSndNear(x, w)), L.snd);
    take(PW.filter(x => x.cat !== w.cat), n - 1);
  }
  return { t: 'word', w: w.w, plain: w.plain, yomi: w.yomi, emo: w.emo, opts: shuffle([[w.emo, w.plain]].concat(out.map(x => [x.emo, x.plain]))) };
}

const APP = {
  id: 'gg.kiku',
  typeLabel: '聞[き]いて こたえる 練習[れんしゅう]の しゅるいを えらぶ',
  types: [{ key: 'word', name: 'ことば（絵[え]を えらぶ）' }, { key: 'yn', name: 'はい・いいえ' }, { key: 'cmd', name: '指示[しじ]（色[いろ]と 形[かたち]）' }, { key: 'story', name: 'おはなし' }],
  levelDesc(lv, type) {
    const D = {
      word: { easy: 'よく 使[つか]う ことば・3択[たく]（ちがう 仲間[なかま]）', normal: '4択[たく]・同[おな]じ 仲間[なかま]の 絵[え]も まざる', hard: '6択[たく]・同[おな]じ 仲間[なかま]と 音[おと]の にた ことばも' },
      yn: { easy: '絵[え]を 見[み]て「これは ○○ですか？」', normal: '「りんごは くだものですか？」の ような 質問[しつもん]', hard: '曜日[ようび]・数[かず]・季節[きせつ]など 考[かんが]える 質問[しつもん]' },
      cmd: { easy: '4つの 中[なか]から 1つ（赤[あか]い 丸[まる]を 押[お]して ください）', normal: '6つの 中[なか]から 2つ', hard: '8つ・大[おお]きさも・2つを 順番[じゅんばん]に' },
      story: { easy: '2つの 文[ぶん]の 話[はなし]', normal: '3つの 文[ぶん]の 話[はなし]', hard: '4つの 文[ぶん]の 話[はなし]（時間[じかん]・曜日[ようび]）' },
    };
    return (D[type] || D.word)[lv];
  },
  make(lv, type) {
    const ty = type || 'word';
    if (ty === 'word') {
      const L = KK_WORD[lv], pool = topicPool(PW, w => w.cat) || PW.filter(w => L.bands.includes(w.band));
      return fillTo(pool, SET_SIZE).map(w => kkMakeWord(w, lv));
    }
    if (ty === 'yn') {
      if (lv === 'easy') {
        const pool = PW.filter(w => w.band === 1);
        return fillTo(pool, SET_SIZE).map((w, k) => {
          const yes = Math.random() < 0.5, o = yes ? w : sample(pool.filter(x => x.cat !== w.cat), 1)[0];
          return { t: 'yn', emo: w.emo, q: 'これは ' + o.w + 'ですか？', a: yes ? 'はい' : 'いいえ', lab: w.plain + 'の 絵：' + o.plain + 'ですか' };
        });
      }
      return sample(KK_YN[lv], Math.min(SET_SIZE, KK_YN[lv].length)).map(([q, a]) => ({ t: 'yn', q, a }));
    }
    if (ty === 'cmd') { const out = []; for (let k = 0; k < SET_SIZE; k++) { const c = kkMakeCmd(lv); if (c) out.push(c); } return out; }
    const pool = KK_STQ.filter(x => x.lv === lv);
    return sample(pool, Math.min(SET_SIZE, pool.length)).map(x => ({ t: 'story', si: x.si, q: x.q, a: x.a, opts: shuffle([x.a].concat(x.d)) }));
  },
  instr(q) {
    return { word: '聞[き]こえた ことばの 絵[え]を えらんで ください', yn: '質問[しつもん]を 聞[き]いて、「はい」か「いいえ」で こたえて ください',
      cmd: '聞[き]こえた とおりに 押[お]して ください', story: 'おはなしと 質問[しつもん]を 聞[き]いて、こたえを えらんで ください' }[q.t];
  },
  render(q, lv, api) {
    kkStop();
    let again = 0;
    const said = q.t === 'word' ? [q.yomi] : q.t === 'story' ? KK_ST[q.si].s.concat([q.q]) : [q.t === 'yn' ? q.q : q.text];
    const play = () => kkSay(said);
    $('stage').innerHTML = `<div class="kk-wrap">
      ${q.t === 'yn' && q.emo ? `<div class="kk-pic"><span class="emo" role="img" aria-label="絵">${pwPic(q.emo)}</span></div>` : ''}
      ${q.t === 'story' ? `<div class="kk-story" aria-hidden="true">📖</div>` : ''}
      <button class="kk-listen" id="kkListen" type="button"><span class="emo" aria-hidden="true">🔊</span><span class="lb" id="kkLb">${R('もう一度[いちど] 聞[き]く')}</span></button>
      <div class="kk-text" id="kkText" ${kkCan ? 'hidden' : ''}>${kkCan ? '' : `<p class="kk-no">${R('この 端末[たんまつ]では 読[よ]み上[あ]げが 使[つか]えないので、文字[もじ]で 出[だ]して います')}</p>` + said.map(t => `<p>${R(t)}</p>`).join('')}</div>
    </div>`;
    $('kkListen').addEventListener('click', () => { if (api.locked) { play(); return; } again++; S.qnote = '聞き直し ' + again + '回'; play(); });
    if (!kkCan) $('kkListen').hidden = true;
    const box = $('choices');
    if (q.t === 'word') {
      choiceButtons(q.opts, o => `<span class="emo kk-emo" role="img" aria-label="${o[1]}">${pwPic(o[0])}</span>`, o => o[1] === q.plain);
      box.classList.add('kk-pics'); box.querySelectorAll('.ch').forEach(b => b.classList.add('card-pick'));
    } else if (q.t === 'yn') {
      choiceButtons(['はい', 'いいえ'], o => `<span class="kk-yn">${o}</span>`, o => o === q.a);
      box.classList.add('kk-yns');
    } else if (q.t === 'story') {
      choiceButtons(q.opts, o => R(o), o => o === q.a);
    } else {
      /* 指示：めあての ものを 押す（順番が ある ときは その 順に） */
      const left = q.tg.slice();
      box.dataset.n = q.toks.length; box.classList.add('kk-toks');
      q.toks.forEach((t, i) => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'ch kk-tok'; b.innerHTML = kkTokSVG(t); b._v = P(kkTokName(t, q.sz)); b._ok = left.includes(i); b.setAttribute('aria-label', b._v);
        b.addEventListener('click', () => {
          if (api.locked || b.disabled) return;
          const okAt = q.order ? (left[0] === i ? 0 : -1) : left.indexOf(i);
          if (okAt >= 0) {
            left.splice(okAt, 1); b.classList.add('ok'); b.disabled = true;
            if (!left.length) api.solve(); else api.note(R('あと ' + left.length + 'つ'));
          } else api.miss(b, b._v);
        });
        box.appendChild(b);
      });
      q._left = left;
    }
    play();
  },
  /* こたえた あとに、聞こえた 文を 文字で 出す */
  onEnd(q) {
    const t = $('kkText'); if (!t) return;
    const said = q.t === 'word' ? [q.w] : q.t === 'story' ? KK_ST[q.si].s.concat([q.q]) : [q.t === 'yn' ? q.q + '　→　' + q.a : q.text];
    t.hidden = false; t.innerHTML = said.map(s => `<p>${R(s)}</p>`).join('');
    const b = $('kkListen'); if (b) b.disabled = false;
  },
  reveal(q) {
    if (q.t === 'cmd') { document.querySelectorAll('#choices .kk-tok').forEach((b, i) => { if ((q._left || q.tg).includes(i)) b.classList.add('reveal'); }); return; }
    revealChoice(o => q.t === 'word' ? o[1] === q.plain : o === q.a);
  },
  answerText(q) { return q.t === 'word' ? 'こたえは 「' + q.w + '」 です' : q.t === 'cmd' ? '光[ひか]って いる ものが こたえです' : 'こたえは 「' + q.a + '」 です'; },
  optLabel(v, q) { return q && q.t === 'word' && Array.isArray(v) ? v[1] : null; },
  itemLabel(q) {
    if (q.t === 'word') return q.plain;
    if (q.t === 'yn') return q.lab || P(q.q);
    if (q.t === 'cmd') return P(q.text).replace(/ /g, '');
    return P(q.q);
  },
  qType(q) { return q.t; },
  onFinish() { kkStop(); },
  onQuit() { kkStop(); },
};
