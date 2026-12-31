// Pembantu belajar dari video YouTube: menampilkan banyak momen dalam satu layar, tanpa mengunduh videonya.
// Jalankan di halaman youtube.com/watch lewat javascript_tool browser bawaan (viewport 1600x900), lalu ambil screenshot.
//   await S('ID_VIDEO', [12, 45, 78, 120])            satu video, 4 momen (detik)
//   await G([[30, [0, 0, .5, .5]], 60], {cols: 2})     momen dengan potongan gambar (kiri, atas, kanan, bawah; 0 sampai 1)
// Teks videonya: buka panel transkrip, lalu baca elemen transcript-segment-view-model.
const Z = ms => new Promise(r => setTimeout(r, ms)); await Z(1800);
window.G = async (ts, o = {}) => {
  const p = document.getElementById('movie_player'), v = document.querySelector('video'); v.muted = true; v.loop = true; v.pause();
  try { p.setPlaybackQualityRange('hd1080', 'hd1080') } catch (e) {}
  const cols = o.cols || 2, rows = Math.ceil(ts.length / cols), W = innerWidth, H = innerHeight, cw = Math.floor(W / cols), ch = Math.floor(H / rows);
  let c = document.getElementById('__g');
  if (!c) { c = document.createElement('canvas'); c.id = '__g'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;background:#111'; document.documentElement.appendChild(c) }
  c.width = W; c.height = H; const x = c.getContext('2d'); x.fillStyle = '#111'; x.fillRect(0, 0, W, H);
  for (let i = 0; i < ts.length; i++) {
    let t = ts[i], r = o.crop; if (Array.isArray(t)) { r = t[1]; t = t[0] }
    v.currentTime = t; await new Promise(res => { let d = 0; const f = () => { if (!d) { d = 1; res() } }; v.addEventListener('seeked', f, { once: true }); setTimeout(f, 4000) }); await Z(180);
    const vw = v.videoWidth, vh = v.videoHeight, [a, b, e, g] = r || [0, 0, 1, 1]; const sw = (e - a) * vw, sh = (g - b) * vh, s = Math.min(cw / sw, ch / sh), dw = sw * s, dh = sh * s;
    const dx = (i % cols) * cw + (cw - dw) / 2, dy = Math.floor(i / cols) * ch + (ch - dh) / 2;
    x.drawImage(v, a * vw, b * vh, sw, sh, dx, dy, dw, dh); x.fillStyle = '#000c'; x.fillRect(dx, dy, 74, 20); x.fillStyle = '#ff0'; x.font = 'bold 15px Arial';
    x.fillText(Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0'), dx + 6, dy + 15)
  }
  return [v.videoWidth, v.videoHeight]
};
window.S = async (id, ts, o = {}) => {
  const p = document.getElementById('movie_player'); const v0 = document.querySelector('video'); v0.muted = true; p.mute && p.mute(); p.loadVideoById(id); let ok = 0;
  for (let i = 0; i < 40; i++) {
    await Z(250); const v = document.querySelector('video'); const d = p.getVideoData();
    if (d && d.video_id === id && v.readyState >= 2 && v.duration > 20) { ok = 1; v.muted = true; v.pause(); try { p.setPlaybackQualityRange('hd1080', 'hd1080') } catch (e) {} if (v.videoWidth >= 1280) break }
  }
  const v = document.querySelector('video'); if (v.videoWidth < 1280) { v.currentTime = 2; await Z(1500) }
  const r = await G(ts, o); return [id, ok, v.duration, ...r]
};
