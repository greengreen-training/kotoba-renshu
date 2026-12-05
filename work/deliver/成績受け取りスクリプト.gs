/**
 * グリーン・グリーン ことばの練習：成績・録音の受け取りと、個人別メニュー（Google Apps Script）
 *
 * ・利用者のスマホから届いた成績を、このスプレッドシートの「記録」シートに1行ずつ書きます。
 * ・同じ記録が2回届いても、1行しか書きません（記録IDで見分けます）。
 * ・成績一覧ページは、下のパスワードを付けて読みに来たときだけ、記録を返します。
 * ・個人別メニュー：成績一覧ページで決めた「その人がやる練習と難しさ」を「メニュー」シートに書き、
 *   利用者のアプリが開いたときに読みに来ます（決めるのはパスワードが必要、読むのは利用者番号だけ）。
 * ・このスクリプトは、この先 アプリや成績一覧ページに新しい設定が増えても、貼り直さなくて よいように 作ってあります
 *   （知らない設定も、決まった形のものなら そのまま保存して返します）。
 * ・宿題：個人別メニューには、お題・回数・期限も付けられます。毎週くり返す人（その他の設定 repeat）は、週の はじまりから 数え直します。利用者のアプリが読みに来たとき、
 *   メニューを決めた日から何回やったかも「記録」シートから数えて返します。
 * ・録音：成績一覧ページで「声も送る」にした人だけ、録音の練習の声が届きます。
 *   この Google アカウントのドライブの「ことばの練習 録音」フォルダ（利用者番号ごと）に保存し、「録音」シートに1行ずつ書きます。
 * ・お手本（v7）：成績一覧ページで 職員（ST）が 録音した お手本の 声を、同じ フォルダの「お手本」フォルダと「お手本」シートに 保存します。
 *   利用者の アプリ（音ごとの発声 など）は、お手本を 聞くとき ここから 読みます（職員の 声だけ。利用者の 声や 成績は 返しません）。
 *
 * ★ 最初に下の STAFF_PASSWORD を、職員だけが知っている言葉に変えてください。
 *   （成績一覧ページの「設定」で同じものを入れます）
 */
const STAFF_PASSWORD = 'ここを職員用のパスワードに変える';

const SHEET_NAME = '記録';
const HEAD = ['受信日時', '練習した日時', '利用者番号', '練習', 'しゅるい', '難しさ', '点数', '満点', '〇△×', '問題ごと', 'かかった秒数', '記録ID', '練習ID', 'その他（アプリが使います）'];
const MENU_SHEET = 'メニュー';
const MENU_HEAD = ['利用者番号', '練習メニュー（成績一覧ページで変えます）', '変えた日時', '声を送る（成績一覧ページで変えます）', '宿題の期限（成績一覧ページで変えます）', 'その他の設定（成績一覧ページで変えます）'];
const LVJP = { easy: '簡単', normal: '普通', hard: '難しい' };
const AUDIO_SHEET = '録音';
const AUDIO_HEAD = ['受信日時', '録音した日時', '利用者番号', '練習', '内容', '秒数', 'ファイル名', 'ファイルID', '記録ID', '文字起こし（成績一覧ページで直します）', '評価（〇△×）', '職員からの ひとこと', '評価した日時'];
const AUDIO_FOLDER = 'ことばの練習 録音';
const MAX_AUDIO = 15 * 1024 * 1024;
const MODEL_SHEET = 'お手本';
const MODEL_HEAD = ['お手本の名前', 'ファイルID', '秒数', '録音した日時', '形式'];
const MODEL_FOLDER = 'お手本';
const MAX_MODEL = 3 * 1024 * 1024;

function headed_(name, head) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(name);
  if (!sh) sh = ss.insertSheet(name);
  if (sh.getLastRow() === 0) {
    sh.appendRow(head);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, head.length).setFontWeight('bold').setBackground('#e5f0dc');
  }
  return sh;
}
/* 前のスクリプトで作ったシートには、あとから足した列の見出しを足す */
function addHeads_(sh, head) {
  const now = sh.getRange(1, 1, 1, head.length).getValues()[0];
  now.forEach((v, c) => {
    if (v === '') sh.getRange(1, c + 1).setValue(head[c]).setFontWeight('bold').setBackground('#e5f0dc');
  });
  return sh;
}
function sheet_() { return addHeads_(headed_(SHEET_NAME, HEAD), HEAD); }
function audioSheet_() { return addHeads_(headed_(AUDIO_SHEET, AUDIO_HEAD), AUDIO_HEAD); }
function modelSheet_() { return addHeads_(headed_(MODEL_SHEET, MODEL_HEAD), MODEL_HEAD); }
function menuSheet_() {
  const sh = headed_(MENU_SHEET, MENU_HEAD);
  sh.getRange('A:A').setNumberFormat('@');
  sh.getRange('E:E').setNumberFormat('@');
  return addHeads_(sh, MENU_HEAD);
}

function out_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
const okUser_ = u => /^[A-Za-z0-9_-]{1,20}$/.test(String(u || ''));
/* パスワードを書きかえ忘れたとき（「ここを…」のまま）は受け付けない。置きかえでこの行が変わらないよう、最初の3文字だけで見る */
const okKey_ = k => k === STAFF_PASSWORD && String(STAFF_PASSWORD).indexOf('ここを') !== 0;
const iso_ = v => (v instanceof Date ? v.toISOString() : v);

/* 文字の長さをそろえ、表計算の式として読まれないようにする */
function text_(v, n) {
  let s = String(v == null ? '' : v).slice(0, n);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

/* ---------- 個人別メニュー・宿題・声を送るか ---------- */
/* お題：練習の中の問題の名前（例「魚」「家で」）。回数：宿題として やる回数（0＝決めない） */
function cleanTopics_(a) {
  if (!Array.isArray(a)) return [];
  const out = [];
  a.slice(0, 60).forEach(t => {
    const s = String(t == null ? '' : t).replace(/[\u0000-\u001f<>"\\]/g, '').trim().slice(0, 40);
    if (s && out.indexOf(s) < 0) out.push(s);
  });
  return out;
}
/* ---------- この先 増える設定のための「その他」 ----------
   英字の名前（16文字まで）と、数・はい／いいえ・短い文字・短い一覧だけを そのまま通して保存する。
   アプリや成績一覧ページに新しい設定を足しても、このスクリプトを貼り直さなくて すむように するため。 */
const cleanStr_ = (v, n) => String(v).replace(/[\u0000-\u001f<>"\\]/g, '').slice(0, n);
function cleanVal_(v) {
  if (typeof v === 'number') return isFinite(v) ? v : undefined;
  if (typeof v === 'boolean') return v;
  if (typeof v === 'string') return cleanStr_(v, 80);
  if (Array.isArray(v)) return v.slice(0, 60).map(x => (typeof x === 'number' && isFinite(x)) ? x : typeof x === 'string' ? cleanStr_(x, 40) : null).filter(x => x !== null);
  return undefined;
}
function cleanExtra_(o) {
  const out = {};
  if (!o || typeof o !== 'object' || Array.isArray(o)) return out;
  Object.keys(o).slice(0, 30).forEach(k => {
    if (!/^[a-z][A-Za-z0-9]{0,15}$/.test(k)) return;
    const v = cleanVal_(o[k]);
    if (v !== undefined) out[k] = v;
  });
  return JSON.stringify(out).length <= 3000 ? out : {};
}
const parseExtra_ = v => { try { return cleanExtra_(JSON.parse(String(v || '{}'))); } catch (e) { return {}; } };
const ITEM_KEYS = ['app', 'lv', 'type', 'topics', 'times', 'n', 'opts'];
function cleanItems_(a) {
  if (!Array.isArray(a)) return [];
  return a.slice(0, 40).map(x => {
    /* 知っている設定は ここで くわしく確かめる。知らない設定は「その他」と同じ ルールで そのまま通す */
    const ex = cleanExtra_(x);
    ITEM_KEYS.forEach(k => { delete ex[k]; });
    const it = Object.assign({ app: String((x && x.app) || ''), lv: String((x && x.lv) || ''), type: String((x && x.type) || '') }, ex);
    it.app = String((x && x.app) || ''); it.lv = String((x && x.lv) || ''); it.type = String((x && x.type) || '');
    const topics = cleanTopics_(x && x.topics), times = Math.max(0, Math.min(30, Math.floor(Number(x && x.times) || 0)));
    if (topics.length) it.topics = topics;
    if (times) it.times = times;
    /* 人ごとの 問題数（1〜30）・選択肢の数（0〜12。並べ替えの「まぜる字」は0もある） */
    const n = Math.floor(Number(x && x.n)), o = x && x.opts !== '' && x.opts != null ? Math.floor(Number(x.opts)) : NaN;
    if (n >= 1 && n <= 30) it.n = n;
    if (o >= 0 && o <= 12) it.opts = o;
    return it;
  }).filter(x => /^[a-z0-9]{1,20}$/.test(x.app) && /^(easy|normal|hard|)$/.test(x.lv) && /^[A-Za-z0-9_-]{0,20}$/.test(x.type));
}
const cleanDue_ = v => {
  if (v instanceof Date) return Utilities.formatDate(v, Session.getScriptTimeZone(), 'yyyy-MM-dd');
  const s = String(v || '').trim();
  return /^\d{4}-\d{2}-\d{2}$/.test(s) ? s : '';
};
const yes_ = v => v === true || /^(はい|TRUE|1)$/i.test(String(v || ''));
function readMenus_() {
  const sh = menuSheet_(), last = sh.getLastRow(), out = {};
  if (last < 2) return out;
  sh.getRange(2, 1, last - 1, 6).getValues().forEach(r => {
    const id = String(r[0]);
    if (!okUser_(id)) return;
    let items = [];
    try { items = cleanItems_(JSON.parse(String(r[1] || '[]'))); } catch (e) {}
    out[id] = { items: items, at: r[2] instanceof Date ? r[2].toISOString() : String(r[2] || ''), voice: yes_(r[3]), due: cleanDue_(r[4]), extra: parseExtra_(r[5]) };
  });
  return out;
}
function menuRow_(sh, user) {
  const last = sh.getLastRow();
  const ids = last > 1 ? sh.getRange(2, 1, last - 1, 1).getValues().map(r => String(r[0])) : [];
  const i = ids.indexOf(user);
  if (i >= 0) return i + 2;
  sh.getRange(last + 1, 1, 1, 3).setValues([[user, '[]', new Date()]]);
  return last + 1;
}
function saveMenu_(user, items, due, extra) {
  const sh = menuSheet_(), row = menuRow_(sh, user);
  sh.getRange(row, 1, 1, 3).setValues([[user, JSON.stringify(items), new Date()]]);
  sh.getRange(row, 5).setValue(due || '');
  if (extra) sh.getRange(row, 6).setValue(Object.keys(extra).length ? JSON.stringify(extra) : '');
}
/* その人の「その他の設定」だけを変える（メニューを決めた日時は変えない） */
function saveExtra_(user, extra) {
  const sh = menuSheet_(), row = menuRow_(sh, user);
  sh.getRange(row, 6).setValue(Object.keys(extra).length ? JSON.stringify(extra) : '');
}
/* メニューを決めた日時から、その人が それぞれの練習を何回やったか（「記録」シートの 練習ID で数える）。
   同じ練習を ちがう難しさで2つ出しているときだけ、難しさも見る */
/* くり返し（毎週）：その他の設定の repeat が 'w1' なら 月曜はじまり（0＝日曜〜6＝土曜）。
   いまの 週の はじまり（日本時間の 0時）を返す。くり返さない人は 0 */
function periodStart_(m) {
  const r = /^w([0-6])$/.exec(String(((m && m.extra) || {}).repeat || ''));
  if (!r) return 0;
  const s = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd').split('-').map(Number);
  const dow = new Date(Date.UTC(s[0], s[1] - 1, s[2])).getUTCDay(), back = (dow - Number(r[1]) + 7) % 7;
  return Date.UTC(s[0], s[1] - 1, s[2] - back) - 9 * 3600e3;
}
function doneCounts_(user, m) {
  const items = m.items || [];
  if (!items.length) return [];
  /* メニューを 決めた 日時から 数える。毎週くり返す 人は、今週の はじまりからも（遅いほう） */
  const since = Math.max(new Date(m.at || 0).getTime() || 0, periodStart_(m));
  const sh = sheet_(), last = sh.getLastRow();
  const counts = items.map(() => 0);
  if (last < 2) return counts;
  const vals = sh.getRange(2, 1, last - 1, HEAD.length).getValues();
  const dup = {};
  items.forEach(it => { dup[it.app] = (dup[it.app] || 0) + 1; });
  vals.forEach(r => {
    if (String(r[2]) !== user) return;
    const when = r[1] instanceof Date ? r[1].getTime() : new Date(r[1]).getTime();
    if (!(when >= since)) return;
    const app = String(r[12] || ''), lvName = String(r[5] || '');
    items.forEach((it, i) => {
      if (it.app !== app) return;
      if (dup[app] > 1 && it.lv && lvName.indexOf(LVJP[it.lv]) < 0) return;
      counts[i]++;
    });
  });
  return counts;
}
function saveVoice_(user, voice) {
  const sh = menuSheet_(), row = menuRow_(sh, user);
  sh.getRange(row, 4).setValue(voice ? 'はい' : '');
}

/* ---------- 録音のフォルダ ---------- */
function folder_(create) {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('AUDIO_FOLDER_ID');
  if (id) { try { return DriveApp.getFolderById(id); } catch (e) {} }
  if (!create) return null;
  const f = DriveApp.createFolder(AUDIO_FOLDER);
  props.setProperty('AUDIO_FOLDER_ID', f.getId());
  return f;
}
function userFolder_(user) {
  const root = folder_(true), it = root.getFoldersByName(user);
  return it.hasNext() ? it.next() : root.createFolder(user);
}
const EXT = { 'audio/webm': 'webm', 'audio/ogg': 'ogg', 'audio/mp4': 'm4a', 'audio/aac': 'aac', 'audio/mpeg': 'mp3', 'audio/wav': 'wav', 'audio/x-m4a': 'm4a', 'audio/3gpp': '3gp', 'video/mp4': 'mp4', 'video/webm': 'webm' };
function saveAudio_(body) {
  const user = String(body.user || ''), uid = String(body.uid || '').slice(0, 40);
  if (!okUser_(user) || !uid) return { ok: false, error: 'user', uid: uid };
  const m = readMenus_()[user];
  if (!m || !m.voice) return { ok: false, error: 'novoice', uid: uid };          // 「声も送る」になっていない人の声は受け取らない
  const sh = audioSheet_(), last = sh.getLastRow();
  const known = last > 1 ? sh.getRange(2, 9, last - 1, 1).getValues().map(r => String(r[0])) : [];
  if (known.indexOf(uid) >= 0) return { ok: true, uid: uid, dup: true };            // もう受け取った録音
  const mime = EXT[String(body.mime || '')] ? String(body.mime) : 'audio/webm';
  let bytes;
  try { bytes = Utilities.base64Decode(String(body.data || '')); } catch (e) { return { ok: false, error: 'size', uid: uid }; }
  if (!bytes.length || bytes.length > MAX_AUDIO) return { ok: false, error: 'size', uid: uid };
  let when = new Date(body.ts);
  if (isNaN(when.getTime())) when = new Date();
  const label = String(body.label || '').replace(/[\\/:*?"<>|\r\n]/g, '').slice(0, 40);
  const name = user + '_' + Utilities.formatDate(when, Session.getScriptTimeZone(), 'yyyyMMdd-HHmmss') + '_' + text_(body.appName, 30).replace(/[\\/:*?"<>|]/g, '') + (label ? '_' + label : '') + '.' + EXT[mime];
  const file = userFolder_(user).createFile(Utilities.newBlob(bytes, mime, name));
  sh.appendRow([new Date(), when, user, text_(body.appName, 40), text_(body.label, 80), Number(body.dur) || 0, name, file.getId(), uid]);
  return { ok: true, uid: uid };
}

/* ---------- 職員（ST）の お手本の 声（v7） ----------
   名前（問題の 読み。例：ぱぱぱ・ぱんを たべる）ごとに 1つ。録り直すと 前の ファイルは ごみ箱へ */
const modelName_ = n => String(n || '').replace(/[\u0000-\u001f\\/:*?"<>|]/g, '').trim().slice(0, 40);
function modelRows_() { const sh = modelSheet_(), last = sh.getLastRow(); return last > 1 ? sh.getRange(2, 1, last - 1, MODEL_HEAD.length).getValues() : []; }
function modelKeys_() { return modelRows_().map(r => String(r[0])).filter(Boolean); }
function modelFolder_() {
  const root = folder_(true), it = root.getFoldersByName(MODEL_FOLDER);
  return it.hasNext() ? it.next() : root.createFolder(MODEL_FOLDER);
}
function saveModel_(body) {
  const name = modelName_(body.name);
  if (!name) return { ok: false, error: 'name' };
  const sh = modelSheet_(), rows = modelRows_(), i = rows.findIndex(r => String(r[0]) === name);
  if (i >= 0) { try { DriveApp.getFileById(String(rows[i][1])).setTrashed(true); } catch (e) {} }
  if (body.del) {
    if (i >= 0) sh.deleteRow(i + 2);
    return { ok: true, model: true, name: name, del: true };
  }
  const mime = EXT[String(body.mime || '')] ? String(body.mime) : 'audio/webm';
  let bytes;
  try { bytes = Utilities.base64Decode(String(body.data || '')); } catch (e) { return { ok: false, error: 'size' }; }
  if (!bytes.length || bytes.length > MAX_MODEL) return { ok: false, error: 'size' };
  const file = modelFolder_().createFile(Utilities.newBlob(bytes, mime, 'お手本_' + name + '.' + EXT[mime]));
  const row = [name, file.getId(), Math.round((Number(body.dur) || 0) * 10) / 10, new Date(), mime];
  if (i >= 0) sh.getRange(i + 2, 1, 1, MODEL_HEAD.length).setValues([row]); else sh.appendRow(row);
  return { ok: true, model: true, name: name, id: file.getId() };
}

/* ---------- LINE WORKS への 知らせ（Incoming Webhook） ----------
   知らせ先の アドレスと 送り方は、成績一覧ページの「設定」から パスワード付きで スクリプトの プロパティに 保存する
   （スプレッドシートにも アプリにも 出さない）。知らせには 利用者番号だけを 入れる（名前は 入れない）。
   mode：now＝すぐ／d30・d60＝まとめて（30分・1時間ごと。時間の トリガーが 送る）／off＝送らない
   items：audio＝録音が 届いた／rec＝成績が 届いた／hw＝宿題を ぜんぶ 終えた */
const NOTIFY_KEY = 'NOTIFY_CFG';
function notifyCfg_() { try { return JSON.parse(PropertiesService.getScriptProperties().getProperty(NOTIFY_KEY) || '{}') || {}; } catch (e) { return {}; } }
function notifySend_(text, cfg) {
  cfg = cfg || notifyCfg_();
  if (!/^https:\/\/webhook\.worksmobile\.com\//.test(cfg.url || '')) return { ok: false, error: 'nourl' };
  const body = { title: 'ことばの練習', body: { text: String(text).slice(0, 2000) } };
  if (/^https:\/\//.test(cfg.staff || '')) body.button = { label: '成績一覧を開く', url: cfg.staff };
  const res = UrlFetchApp.fetch(cfg.url, { method: 'post', contentType: 'application/json', payload: JSON.stringify(body), muteHttpExceptions: true });
  return { ok: res.getResponseCode() === 200, code: res.getResponseCode() };
}
/* 知らせる 中身：新しく 届いた 成績・録音を 利用者番号ごとに まとめる。宿題を ぜんぶ 終えた 人も（1回だけ） */
function notifyText_(since, cfg) {
  const items = cfg.items || ['audio', 'rec', 'hw'], by = {}, add = (u, k, v) => { const o = by[u] = by[u] || { rec: {}, audio: 0, hw: false }; if (k === 'rec') o.rec[v] = (o.rec[v] || 0) + 1; else if (k === 'audio') o.audio++; else o.hw = true; };
  const t = r => (r[0] instanceof Date ? r[0] : new Date(r[0])).getTime();
  if (items.indexOf('rec') >= 0 || items.indexOf('hw') >= 0) {
    const sh = sheet_(), last = sh.getLastRow();
    if (last > 1) sh.getRange(2, 1, last - 1, 4).getValues().forEach(r => { if (t(r) > since) { if (items.indexOf('rec') >= 0) add(String(r[2]), 'rec', String(r[3])); else by[String(r[2])] = by[String(r[2])] || { rec: {}, audio: 0, hw: false }; } });
  }
  if (items.indexOf('audio') >= 0) {
    const ash = audioSheet_(), alast = ash.getLastRow();
    if (alast > 1) ash.getRange(2, 1, alast - 1, 3).getValues().forEach(r => { if (t(r) > since) add(String(r[2]), 'audio'); });
  }
  if (items.indexOf('hw') >= 0) {
    const menus = readMenus_(), props = PropertiesService.getScriptProperties();
    Object.keys(by).forEach(u => { const m = menus[u]; if (!m || !m.items.some(it => it.times)) return;
      const c = doneCounts_(u, m), all = m.items.every((it, i) => !it.times || c[i] >= it.times), key = 'HWN_' + u, mark = String(Math.max(new Date(m.at || 0).getTime() || 0, periodStart_(m)));
      if (all && props.getProperty(key) !== mark) { props.setProperty(key, mark); add(u, 'hw'); } });
  }
  const lines = Object.keys(by).sort((a, b) => a.localeCompare(b, 'ja', { numeric: true })).map(u => { const o = by[u], parts = [];
    Object.keys(o.rec).forEach(a => parts.push(a + ' ' + o.rec[a] + '回'));
    if (o.audio) parts.push('録音 ' + o.audio + 'こ（評価を まって います）');
    if (o.hw) parts.push('★宿題を ぜんぶ 終えました');
    return parts.length ? '・' + u + '番：' + parts.join('・') : ''; }).filter(Boolean);
  return lines.length ? '新しく 届きました\n' + lines.join('\n') : '';
}
/* まとめて 送る（時間の トリガーから 呼ばれる）。前に 送った 時より あとに 届いたものを 1通に */
function notifyTick() {
  const cfg = notifyCfg_(); if (!/^d\d+$/.test(cfg.mode || '')) return;
  const props = PropertiesService.getScriptProperties(), since = Number(props.getProperty('NOTIFY_LAST') || Date.now()), now = Date.now();
  const text = notifyText_(since, cfg);
  if (text && notifySend_(text, cfg).ok === false) return;   // 送れなかった ときは 次に また 送る
  props.setProperty('NOTIFY_LAST', String(now));
}
/* まとめて 送る ための 時間の トリガーを、送り方に 合わせて 作り直す */
function notifyTrigger_(mode) {
  ScriptApp.getProjectTriggers().forEach(t => { if (t.getHandlerFunction() === 'notifyTick') ScriptApp.deleteTrigger(t); });
  const m = /^d(\d+)$/.exec(mode || ''); if (!m) return;
  const b = ScriptApp.newTrigger('notifyTick').timeBased();
  (Number(m[1]) >= 60 ? b.everyHours(1) : b.everyMinutes(30)).create();
}
/* すぐ 送る（成績・録音を 受け取った すぐ あと） */
function notifyNow_(kind) {
  const cfg = notifyCfg_(); if (cfg.mode !== 'now' || (cfg.items || []).indexOf(kind) < 0 && !(kind === 'rec' && (cfg.items || []).indexOf('hw') >= 0)) return;
  try { const props = PropertiesService.getScriptProperties(), since = Number(props.getProperty('NOTIFY_LAST') || (Date.now() - 60000));
    const text = notifyText_(since, cfg); props.setProperty('NOTIFY_LAST', String(Date.now())); if (text) notifySend_(text, cfg); } catch (e) {}
}
/* はじめに 1回だけ エディタで 実行して、外へ 知らせを 送る 許可と、時間の トリガーの 許可を 出す */
function kyokaTsuuchi() { UrlFetchApp.getRequest('https://webhook.worksmobile.com/'); ScriptApp.getProjectTriggers(); DriveApp.getRootFolder(); }

/* 利用者のスマホから成績・録音が届いたとき／成績一覧ページから個人別メニューが届いたとき */
function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(25000);
    const body = JSON.parse((e && e.postData && e.postData.contents) || '{}');

    if (body.action === 'audio') { const r = saveAudio_(body); lock.releaseLock(); if (r.ok && !r.dup) notifyNow_('audio'); return out_(r); }

    /* 録音の 評価（〇△×）と 職員からの ひとこと（パスワードが要る）。利用者の アプリに 出る */
    if (body.action === 'setfb') {
      if (!okKey_(body.key)) return out_({ ok: false, error: 'password' });
      const ash = audioSheet_(), alast = ash.getLastRow();
      const ids = alast > 1 ? ash.getRange(2, 8, alast - 1, 1).getValues().map(r => String(r[0])) : [];
      const i = ids.indexOf(String(body.id || ''));
      if (i < 0) return out_({ ok: false, error: 'notfound' });
      const mark = ['〇', '△', '×'].indexOf(String(body.mark || '')) >= 0 ? String(body.mark) : '';
      const c = text_(String(body.comment || '').replace(/[\u0000-\u0008\u000b-\u001f]/g, ''), 300), now = new Date();
      ash.getRange(i + 2, 11, 1, 3).setValues([[mark, c, mark || c ? now : '']]);
      return out_({ ok: true, fb: true, id: String(body.id), mark: mark, comment: c, at: mark || c ? now.toISOString() : '' });
    }

    /* 録音を 消す（まちがった 録音など。パスワードが要る。v8）：「録音」シートの 行を 消し、ドライブの ファイルは ごみ箱へ（30日は もどせる） */
    if (body.action === 'delaudio') {
      if (!okKey_(body.key)) return out_({ ok: false, error: 'password' });
      const ash = audioSheet_(), alast = ash.getLastRow();
      const ids = alast > 1 ? ash.getRange(2, 8, alast - 1, 1).getValues().map(r => String(r[0])) : [];
      const i = ids.indexOf(String(body.id || ''));
      if (i < 0) return out_({ ok: false, error: 'notfound' });
      try { DriveApp.getFileById(String(body.id)).setTrashed(true); } catch (e) {}
      ash.deleteRow(i + 2);
      return out_({ ok: true, del: true, id: String(body.id) });
    }

    /* お手本の 声を 保存・消す（パスワードが要る） */
    if (body.action === 'setmodel') {
      if (!okKey_(body.key)) return out_({ ok: false, error: 'password' });
      return out_(saveModel_(body));
    }

    /* LINE WORKS の 知らせの 設定（パスワードが要る）。アドレスは スクリプトの プロパティに だけ 保存 */
    if (body.action === 'setnotify') {
      if (!okKey_(body.key)) return out_({ ok: false, error: 'password' });
      const old = notifyCfg_(), cfg = {
        url: body.url === undefined ? (old.url || '') : String(body.url || '').trim(),
        mode: ['now', 'd30', 'd60', 'off'].indexOf(String(body.mode)) >= 0 ? String(body.mode) : 'off',
        items: (Array.isArray(body.items) ? body.items : []).map(String).filter(k => ['audio', 'rec', 'hw'].indexOf(k) >= 0),
        staff: /^https:\/\//.test(String(body.staff || '')) ? String(body.staff).slice(0, 300) : (old.staff || '') };
      if (cfg.url && !/^https:\/\/webhook\.worksmobile\.com\//.test(cfg.url)) return out_({ ok: false, error: 'url' });
      PropertiesService.getScriptProperties().setProperty(NOTIFY_KEY, JSON.stringify(cfg));
      PropertiesService.getScriptProperties().setProperty('NOTIFY_LAST', String(Date.now()));
      try { notifyTrigger_(cfg.mode); } catch (err) { return out_({ ok: false, error: 'trigger', detail: String(err) }); }
      let test = null;
      if (body.test) test = notifySend_('ことばの練習から ためしの 知らせです。この トークルームに 届いて いれば 設定は できて います。', cfg);
      return out_({ ok: true, notify: true, mode: cfg.mode, items: cfg.items, hasUrl: !!cfg.url, test: test });
    }

    /* 録音の文字起こし（成績一覧ページで 職員が 直したもの）を「録音」シートに書く（パスワードが要る） */
    if (body.action === 'settext') {
      if (!okKey_(body.key)) return out_({ ok: false, error: 'password' });
      const ash = audioSheet_(), alast = ash.getLastRow();
      const ids = alast > 1 ? ash.getRange(2, 8, alast - 1, 1).getValues().map(r => String(r[0])) : [];
      const i = ids.indexOf(String(body.id || ''));
      if (i < 0) return out_({ ok: false, error: 'notfound' });
      const t = text_(String(body.text || '').replace(/[\u0000-\u0008\u000b-\u001f]/g, ''), 2000);
      ash.getRange(i + 2, 10).setValue(t);
      return out_({ ok: true, text: true, id: String(body.id), saved: t });
    }

    if (body.action === 'setmenu' || body.action === 'setvoice' || body.action === 'setextra') {
      if (!okKey_(body.key)) return out_({ ok: false, error: 'password' });
      if (!okUser_(body.user)) return out_({ ok: false, error: 'user' });
      const user = String(body.user);
      if (body.action === 'setvoice') { saveVoice_(user, !!body.voice); return out_({ ok: true, user: user, voice: !!body.voice }); }
      if (body.action === 'setextra') { const ex = cleanExtra_(body.extra); saveExtra_(user, ex); return out_({ ok: true, user: user, extra: ex }); }
      const items = cleanItems_(body.items), due = items.length ? cleanDue_(body.due) : '';
      const extra = body.extra !== undefined ? cleanExtra_(body.extra) : null;
      saveMenu_(user, items, due, extra);
      return out_({ ok: true, user: user, items: items, due: due, homework: true, extra: extra || undefined });
    }

    const recs = Array.isArray(body.records) ? body.records.slice(0, 100) : [];
    const sh = sheet_();
    const last = sh.getLastRow();
    const known = new Set(last > 1 ? sh.getRange(2, 12, last - 1, 1).getValues().map(r => String(r[0])) : []);
    const rows = [], saved = [];
    recs.forEach(r => {
      const uid = String(r.uid || '').slice(0, 40);
      const user = String(r.user || '');
      if (!uid || !okUser_(user)) return;
      saved.push(uid);
      if (known.has(uid)) return;          // もう書いてある記録
      known.add(uid);
      let when = new Date(r.ts);
      if (isNaN(when.getTime())) when = new Date();
      rows.push([new Date(), when, user, text_(r.appName, 40), text_(r.typeName, 40), text_(r.levelName, 60),
        Number(r.score) || 0, Number(r.max) || 0, text_(r.marks, 60), text_(r.items, 2000), Number(r.sec) || 0, uid,
        /^[a-z0-9]{1,20}$/.test(String(r.app || '')) ? String(r.app) : '',
        (ex => Object.keys(ex).length ? JSON.stringify(ex) : '')(cleanExtra_(r.extra))]);
    });
    if (rows.length) sh.getRange(sh.getLastRow() + 1, 1, rows.length, HEAD.length).setValues(rows);
    if (rows.length) { lock.releaseLock(); notifyNow_('rec'); }
    return out_({ ok: true, saved: saved });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally {
    try { lock.releaseLock(); } catch (e2) {}
  }
}

/* 読みに来たとき
   ・…?menu=利用者番号        ：その人の個人別メニュー・宿題の期限・やった回数と「声を送るか」を返す
                                 （利用者のアプリが使う。パスワードはいらない。点数は返さない）
   ・…?key=パスワード          ：成績・録音の一覧・全員の個人別メニューを返す（成績一覧ページが使う）
   ・…?key=パスワード&audio=ID ：録音1つを返す（成績一覧ページで聞くとき） */
function doGet(e) {
  const p = (e && e.parameter) || {};
  /* ?model=名前：職員の お手本の 声を 1つ 返す（パスワードは いらない。利用者の 声は 返さない） */
  if (p.model != null) {
    const r = modelRows_().find(x => String(x[0]) === modelName_(p.model));
    if (!r) return out_({ ok: false, error: 'notfound' });
    const blob = DriveApp.getFileById(String(r[1])).getBlob();
    return out_({ ok: true, mime: blob.getContentType(), data: Utilities.base64Encode(blob.getBytes()) });
  }
  if (p.menu != null) {
    if (!okUser_(p.menu)) return out_({ ok: false, error: 'user' });
    const user = String(p.menu);
    const m = readMenus_()[user] || { items: [], at: '', voice: false, due: '', extra: {} };
    /* ?menu=番号&audio=ファイルID：その人 自身の 録音だけ 返す（職員の ひとこと と いっしょに 聞き直す ため） */
    if (p.audio != null) {
      const ash = audioSheet_(), alast = ash.getLastRow();
      const row = (alast > 1 ? ash.getRange(2, 1, alast - 1, AUDIO_HEAD.length).getValues() : []).find(r => String(r[7]) === String(p.audio) && String(r[2]) === user);
      if (!row) return out_({ ok: false, error: 'notfound' });
      const blob = DriveApp.getFileById(String(p.audio)).getBlob();
      return out_({ ok: true, mime: blob.getContentType(), data: Utilities.base64Encode(blob.getBytes()) });
    }
    const ps = periodStart_(m), hw = m.items.some(it => it.times) || !!m.due || !!ps;
    /* 職員からの ひとこと（評価した 録音の 新しい 20こ。点数の 一覧は 返さない） */
    const ash = audioSheet_(), alast = ash.getLastRow(), fb = [];
    (alast > 1 ? ash.getRange(2, 1, alast - 1, AUDIO_HEAD.length).getValues() : []).forEach(r => {
      if (String(r[2]) === user && (r[10] || r[11])) fb.push({ id: String(r[7]), at: iso_(r[1]), app: String(r[3]), label: String(r[4]), mark: String(r[10] || ''), comment: String(r[11] || ''), fat: iso_(r[12]) }); });
    fb.sort((a, b) => String(b.fat).localeCompare(String(a.fat)));
    return out_({ ok: true, menu: true, user: user, items: m.items, at: m.at, voice: m.voice, due: m.due || '', extra: m.extra || {},
      done: hw ? doneCounts_(user, m) : [], from: ps ? new Date(ps).toISOString() : '', fb: fb.slice(0, 20), models: modelKeys_(), v: 8 });
  }
  if (!okKey_(p.key)) return out_({ ok: false, error: 'password' });
  const ash = audioSheet_(), alast = ash.getLastRow();
  const arows = alast > 1 ? ash.getRange(2, 1, alast - 1, AUDIO_HEAD.length).getValues() : [];
  if (p.audio != null) {
    const row = arows.find(r => String(r[7]) === String(p.audio));          // 「録音」シートにあるファイルだけ
    if (!row) return out_({ ok: false, error: 'notfound' });
    const blob = DriveApp.getFileById(String(p.audio)).getBlob();
    return out_({ ok: true, mime: blob.getContentType(), data: Utilities.base64Encode(blob.getBytes()) });
  }
  const sh = sheet_(), last = sh.getLastRow();
  const rows = last > 1 ? sh.getRange(2, 1, last - 1, HEAD.length).getValues() : [];
  const f = folder_(false);
  const nc = notifyCfg_();
  return out_({ ok: true, head: HEAD, rows: rows.map(r => r.map(iso_)), menus: readMenus_(),
    audio: arows.map(r => r.map(iso_)), audioFolder: f ? f.getUrl() : '',
    models: modelRows_().map(r => ({ name: String(r[0]), id: String(r[1]), dur: Number(r[2]) || 0, at: iso_(r[3]) })),
    notify: { mode: nc.mode || 'off', items: nc.items || [], hasUrl: !!nc.url, staff: nc.staff || '' } });
}
