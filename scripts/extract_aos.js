/* 音ごとの発声（AOS）の 問題の 一覧を 成績一覧に 入れる（職員が お手本を 録音する ため）。
   [{ key, name, items:[[段階, 画面の 文字, 読み（お手本の 名前）]] }] */
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = process.env.KR_ROOT || path.resolve(__dirname, '..');
const src = fs.readFileSync(path.join(ROOT, 'newapps', 'apps', 'aos.js'), 'utf8');
const part = src.slice(src.indexOf('const AOS_DATA'), src.indexOf('const AOS_ALL'));
const ctx = {}; vm.createContext(ctx);
vm.runInContext(part + '\n;globalThis.__o = AOS_DATA.map(s => ({ key: s.key, name: aosPlain(s.name), items: AOS_STAGES.flatMap(([st]) => aosItems(st, s).map(it => [st, it.plain, it.say])) }));', ctx);
process.stdout.write(JSON.stringify(ctx.__o));
