// The front page's animated logo as a pre-made video (made by tools/logo-video/record.js from the live
// animation in logo-intro.js), so phones play it smoothly instead of drawing it live (John, 18 Dec 2026).
//
// The video is transparent, so the haze and the globe show around the logo exactly as with the live drawing:
//  - Chrome, Edge, Firefox and Android: a transparent WebM (VP9 with alpha) in an ordinary <video>, which the
//    browser plays and composites by itself, smooth however busy the page is;
//  - Safari and every iPhone or iPad browser (all WebKit), which can't play transparent WebM: "stacked alpha"
//    H.264, the colour picture on top and its transparency as grey below, put back together on a WebGL canvas
//    (one texture upload and one draw a frame, on the graphics chip).
// Phones get a smaller copy. home-intro.js runs it: the logo's clock follows the video while it plays, and when it
// ends the live logo takes over at the same moment, already finished (only the propeller still turns).
//
// The capture area, in logo units, must match record.js.
const X0 = -30, Y0 = -26, W = 696, H = 224;
const V = '?v=3';
const url = f => new URL(`../video/${f}${V}`, import.meta.url).href;

const webkit = /[?&]logo-stacked\b/.test(location.search)                  // (dev check: force the Safari version)
  || /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
  || (/Safari\//.test(navigator.userAgent) && !/Chrome|Chromium|CriOS|FxiOS|Edg|Android/.test(navigator.userAgent));

function place(el) {
  Object.assign(el.style, {
    position: 'absolute', left: (X0 / 636 * 100) + '%', top: (Y0 / 173 * 100) + '%',
    width: (W / 636 * 100) + '%', height: (H / 173 * 100) + '%', pointerEvents: 'none', visibility: 'hidden'
  });
}

const VS = `attribute vec2 p; varying vec2 uv;
void main(){ uv = vec2(p.x * 0.5 + 0.5, 0.5 - p.y * 0.5); gl_Position = vec4(p, 0.0, 1.0); }`;
const FS = `precision mediump float; varying vec2 uv; uniform sampler2D tex;
void main(){ vec3 c = texture2D(tex, vec2(uv.x, uv.y * 0.5)).rgb; float a = texture2D(tex, vec2(uv.x, 0.5 + uv.y * 0.5)).g;
  gl_FragColor = vec4(min(c, vec3(a)), a); }`;   // the colour half is stored premultiplied

function stackedCanvas(box, video) {
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false });
  if (!gl) return null;
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, 'p');
  gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
                        [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  gl.clearColor(0, 0, 0, 0);
  let lastT = -1;
  return {
    el: canvas,
    draw() {
      if (video.readyState < 2 || video.currentTime === lastT) return;
      lastT = video.currentTime;
      const cw = Math.max(2, video.videoWidth), ch = Math.max(2, video.videoHeight / 2);
      if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; gl.viewport(0, 0, cw, ch); }
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, video);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      canvas.style.visibility = 'visible';
    }
  };
}

export function createLogoVideo(box) {
  // a phone-sized copy when the logo covers fewer than about 1,000 screen pixels
  const small = box.getBoundingClientRect().width * (devicePixelRatio || 1) * W / 636 < 1100 ? '-sm' : '';
  const video = document.createElement('video');
  video.muted = true; video.playsInline = true; video.preload = 'auto'; video.disablePictureInPicture = true;
  video.setAttribute('muted', ''); video.setAttribute('playsinline', ''); video.setAttribute('aria-hidden', 'true');
  video.setAttribute('tabindex', '-1');

  let shown, stacked = null, src = null, blobUrl = null;
  if (webkit) {
    stacked = stackedCanvas(box, video);
    if (!stacked) return null;
    src = url(`logo-intro-stacked${small}.mp4`);
    shown = stacked.el;
  } else {
    if (!video.canPlayType('video/webm; codecs="vp9"')) return null;
    video.src = url(`logo-intro${small}.webm`);
    shown = video;
  }
  shown.className = 'hi-logo-video';
  place(shown);
  box.appendChild(shown);

  let ready = false, failed = false, fail = () => {};
  const whenReady = new Promise(res => {
    const ok = () => { if (!ready) { ready = true; res(true); } };
    fail = () => { failed = true; res(false); };
    video.addEventListener('canplaythrough', ok, { once: true });
    video.addEventListener('error', fail, { once: true });
    if (video.readyState >= 4) ok();
  });
  if (src) {
    // Safari asks for videos in pieces (range requests), which the live host (Cloudflare static files) answers
    // with the whole file, so Safari won't play them. Fetch the small file whole and play it from memory instead
    // (19 Dec 2026). Other browsers stream the WebM as before.
    fetch(src).then(r => r.ok ? r.blob() : Promise.reject(r.status)).then(b => {
      blobUrl = URL.createObjectURL(b.type ? b : new Blob([b], { type: 'video/mp4' }));
      video.src = blobUrl;
      video.load();
    }).catch(fail);
  } else {
    video.load();
  }

  return {
    get ready() { return ready; },
    get failed() { return failed; },
    whenReady,
    time: () => video.currentTime,
    ended: () => video.ended,
    // start playing; resolves false if the browser refuses to play it (then the live logo is used)
    start() {
      return video.play().then(() => { if (!stacked) video.style.visibility = 'visible'; return true; }, () => false);
    },
    // called every frame while it plays: the WebGL version draws the new video frame (the WebM needs nothing)
    sync() { if (stacked) stacked.draw(); },
    stop() {
      video.pause(); shown.remove(); video.removeAttribute('src'); video.load();
      if (blobUrl) { URL.revokeObjectURL(blobUrl); blobUrl = null; }
    }
  };
}
