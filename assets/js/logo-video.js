// The front page's animated logo as a pre-made video (made by tools/logo-video/record.js from the live
// animation in logo-intro.js), so phones play it smoothly instead of drawing it live (John, 18 Dec 2026).
//
// The video is the logo on black. It is laid over the page with mix-blend-mode: screen, so the black drops out
// and the white and gold logo sits over the globe as it fades in. A plain <video> element is played by the
// browser's video hardware and composited without the page's script, so it stays smooth even while the page is
// busy (Mapbox starting up, say): the way Bombardier's opening works. It lives outside the logo's own layer
// (whose stacking context would stop the blend reaching the globe) and is kept over the logo box by sync().
// home-intro.js runs it: the logo's clock follows the video while it plays, and when it ends the live logo
// takes over at the same moment, already finished (only the propeller still turns, on the graphics card).
//
// The capture area, in logo units, must match record.js.
const X0 = -30, Y0 = -26, W = 696, H = 224;
const SRC = new URL('../video/logo-intro.mp4?v=2', import.meta.url).href;

export function createLogoVideo(box) {
  const video = document.createElement('video');
  video.className = 'hi-logo-video';
  video.muted = true; video.playsInline = true; video.preload = 'auto'; video.disablePictureInPicture = true;
  video.setAttribute('muted', ''); video.setAttribute('playsinline', ''); video.setAttribute('aria-hidden', 'true');
  video.setAttribute('tabindex', '-1');
  video.src = SRC;
  // just before the logo layer, so it is painted under anything above the logo
  const layer = box.closest('.hi-logo');
  layer.parentNode.insertBefore(video, layer);

  let ready = false, failed = false, active = false, last = '';
  const whenReady = new Promise(res => {
    const ok = () => { if (!ready) { ready = true; res(true); } };
    video.addEventListener('canplaythrough', ok, { once: true });
    video.addEventListener('error', () => { failed = true; res(false); }, { once: true });
    if (video.readyState >= 4) ok();
  });
  video.load();

  // put the video exactly over the logo box (the box moves only when the page scrolls or resizes)
  function sync() {
    const r = box.getBoundingClientRect();
    const k = r.width / 636;
    const s = `${(r.left + X0 * k).toFixed(2)},${(r.top + Y0 * k).toFixed(2)},${(W * k).toFixed(2)},${(H * k).toFixed(2)},${getComputedStyle(layer).opacity}`;
    if (s === last) return;
    last = s;
    const [x, y, w, h, o] = s.split(',');
    Object.assign(video.style, { transform: `translate(${x}px, ${y}px)`, width: w + 'px', height: h + 'px', opacity: o });
  }

  return {
    get ready() { return ready; },
    get failed() { return failed; },
    whenReady,
    time: () => video.currentTime,
    ended: () => video.ended,
    // start playing; resolves false if the browser refuses to play it (then the live logo is used)
    start() {
      active = true; sync();
      return video.play().then(() => { video.classList.add('on'); return true; }, () => { active = false; return false; });
    },
    sync,
    stop() { active = false; video.pause(); video.remove(); video.removeAttribute('src'); video.load(); }
  };
}
