/* ===== 録音のしくみ（端末のマイクで録って、その場で聞き返す） =====
   ・マイクの許可は最初の1回だけ（同じ練習の中では使い回す）。
   ・録音はこの端末の中だけで扱い、どこにも送らない。 */
/* 録音の 練習：スマホで 1画面に おさめる 見た目（common.css の html.has-rec）を 使う */
try { document.documentElement.classList.add('has-rec'); if (window.self !== window.top) document.documentElement.classList.add('in-shell'); } catch (e) { document.documentElement.classList.add('in-shell'); }
/* スマホでは はじめの 説明を 3行に たたむ。押すと ぜんぶ 出る */
document.addEventListener('click', e => { const t = e.target.closest && e.target.closest('.t-lead'); if (t) t.classList.toggle('open'); });
const REC = (() => {
  const can = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder);
  /* iPhone・iPad：マイクを 開いた ままだと、聞き返す 声が 小さい 受話口から 出て 聞こえない（2026-12-05 松本さんの 報告）。
     そこで 録音を とめたら すぐ マイクを 閉じる。形式も iPhone で 再生できる mp4 を 先に えらぶ */
  const IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let stream = null, streamRaw = false, mr = null, chunks = [], t0 = 0, stopTimer = 0, tick = 0;
  const pickMime = () => {
    const c = IOS ? ['audio/mp4', 'audio/aac', 'audio/webm;codecs=opus', 'audio/webm'] : ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/aac'];
    try { for (const m of c) if (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(m)) return m; } catch (e) {}
    return '';
  };
  /* raw：声の 大きさ・高さを 測るときは、マイクの「雑音を消す」「大きさを 自動で そろえる」を 切って 録る */
  async function getStream(raw) {
    if (stream && stream.active && streamRaw === !!raw) return stream;
    if (stream) { try { stream.getTracks().forEach(t => t.stop()); } catch (e) {} }
    stream = await navigator.mediaDevices.getUserMedia({ audio: raw ? { echoCancellation: false, noiseSuppression: false, autoGainControl: false } : { echoCancellation: true, noiseSuppression: true } });
    streamRaw = !!raw;
    return stream;
  }
  /* 録音を始める。onTick(秒) は1秒ごと、onDone({blob,url,dur,mime}) は止めたとき */
  async function start({ max = 30, onTick, onDone, onError, raw = false } = {}) {
    if (!can) { if (onError) onError('unsupported'); return false; }
    if (mr && mr.state !== 'inactive') return false;
    try { await getStream(raw); }
    catch (e) { if (onError) onError(e && e.name === 'NotAllowedError' ? 'denied' : 'nomic'); return false; }
    const mime = pickMime();
    try { mr = mime ? new MediaRecorder(stream, { mimeType: mime }) : new MediaRecorder(stream); }
    catch (e) { try { mr = new MediaRecorder(stream); } catch (e2) { if (onError) onError('unsupported'); return false; } }
    chunks = [];
    const me = mr;
    me.ondataavailable = e => { if (e.data && e.data.size) chunks.push(e.data); };
    me.onstop = () => {
      clearTimeout(stopTimer); clearInterval(tick);
      const type = (me.mimeType || mime || 'audio/webm').split(';')[0];
      const blob = new Blob(chunks, { type });
      const dur = Math.max(0, (Date.now() - t0) / 1000);
      if (IOS && stream) { try { stream.getTracks().forEach(t => t.stop()); } catch (e) {} stream = null; }
      if (onDone) onDone(blob.size ? { blob, url: URL.createObjectURL(blob), dur, mime: type } : null);
    };
    t0 = Date.now();
    me.start();
    if (onTick) { onTick(0); tick = setInterval(() => onTick(Math.floor((Date.now() - t0) / 1000)), 250); }
    stopTimer = setTimeout(stop, max * 1000);
    return true;
  }
  function stop() { clearTimeout(stopTimer); if (mr && mr.state !== 'inactive') { try { mr.stop(); } catch (e) {} } }
  function release() { stop(); if (stream) { try { stream.getTracks().forEach(t => t.stop()); } catch (e) {} stream = null; } }
  const busy = () => !!(mr && mr.state === 'recording');
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
  return { can, start, stop, release, busy, stream: () => stream, ios: IOS };
})();
const REC_ERR = {
  denied: 'マイクが 使えません。ブラウザの 設定で マイクを「許可」に して ください。',
  nomic: 'マイクが 見つかりません。',
  unsupported: 'この 端末[たんまつ]では 録音[ろくおん]できません。',
};
