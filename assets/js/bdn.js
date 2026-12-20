// Yacht bunker delivery note to fill in on screen (yacht-bunker-delivery-note/, 20 Dec 2026): a signature pad,
// "Print", "Clear the form", and "Save or share as PDF", which draws the note as one unbranded A4 page on the
// visitor's own device (jsPDF, loaded on demand) and opens the share menu (phones and tablets) or downloads it.
// Nothing is sent to us.
const form = document.querySelector('.bdn-sheet');
const JSPDF = new URL('../vendor/jspdf-4.2.1/jspdf.umd.min.js', import.meta.url).href;
form?.addEventListener('submit', (e) => e.preventDefault());
document.querySelectorAll('[data-print]').forEach((b) => b.addEventListener('click', () => print()));

// ---------- signature pad ----------
const pad = form?.querySelector('.bdn-pad');
let signed = false;
if (pad) {
  const g = pad.getContext('2d');
  const fit = () => {                       // keep the drawing sharp at the size it is shown
    const r = pad.getBoundingClientRect(), k = devicePixelRatio || 1;
    if (!r.width) return;
    const old = signed ? pad.toDataURL() : null;
    pad.width = Math.round(r.width * k); pad.height = Math.round(r.height * k);
    g.setTransform(k, 0, 0, k, 0, 0); g.lineWidth = 2; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#111';
    if (old) { const i = new Image(); i.onload = () => g.drawImage(i, 0, 0, r.width, r.height); i.src = old; }
  };
  fit(); addEventListener('resize', fit);
  let last = null;
  const at = (e) => { const r = pad.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  pad.addEventListener('pointerdown', (e) => { pad.setPointerCapture(e.pointerId); last = at(e); });
  pad.addEventListener('pointermove', (e) => {
    if (!last) return;
    const p = at(e); g.beginPath(); g.moveTo(...last); g.lineTo(...p); g.stroke(); last = p; signed = true;
  });
  ['pointerup', 'pointercancel'].forEach((t) => pad.addEventListener(t, () => { last = null; }));
  form.querySelector('.bdn-clear')?.addEventListener('click', () => { g.clearRect(0, 0, pad.width, pad.height); signed = false; });
}
document.querySelector('[data-bdn-reset]')?.addEventListener('click', () => {
  if (!confirm('Clear everything typed into the form?')) return;
  form.reset(); form.querySelector('.bdn-clear')?.click();
});

// ---------- the PDF ----------
let loading;
const load = () => (loading ??= window.jspdf ? Promise.resolve() : new Promise((res, rej) => {
  const s = document.createElement('script');
  s.src = JSPDF; s.onload = res; s.onerror = () => { loading = undefined; rej(new Error('The PDF tool could not be loaded.')); };
  document.head.append(s);
}));
['pointerdown', 'focusin'].forEach((t) => form?.addEventListener(t, () => load().catch(() => {}), { once: true, passive: true }));

const safe = (s) => String(s ?? '').replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"').replace(/\u2265/g, '>=')
  .replace(/[\u2013\u2014]/g, '-').replace(/\u00B3/g, '3').replace(/[^\x20-\x7E\xA0-\xFF\n\u20AC]/g, '?');
const v = (name) => (form.elements[name]?.value || '').trim();
const on = (name) => !!form.elements[name]?.checked;

const rgbOf = (name, fallback) => {          // a colour variable as [r, g, b] for jsPDF (the ?colours preview changes them)
  const m = /^#([0-9a-f]{6})$/i.exec(getComputedStyle(document.documentElement).getPropertyValue(name).trim());
  return m ? [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16)) : fallback;
};
function build() {
  // Drawn to match the page's printed look (the checklist's style, unbranded): purple headings, gold rules,
  // numbered badges, light grid lines. Helvetica stands in for Inter.
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF({ unit: 'mm', format: 'a4' });
  const L = 13, R = 197, W = R - L;
  const PURPLE = rgbOf('--rf-purple-900', [31, 6, 79]), GOLD = rgbOf('--rf-gold-300', [247, 191, 74]), TINT = rgbOf('--rf-purple-50', [246, 244, 255]), LINE = [223, 222, 231],
        RULE = [164, 163, 172], BOX = [199, 198, 207], GREY = [98, 98, 110], INK = [24, 23, 33];
  const font = (size, style = 'normal', c = INK) => { doc.setFont('helvetica', style); doc.setFontSize(size); doc.setTextColor(...c); };
  const wrap = (s, w) => doc.splitTextToSize(safe(s), w);
  const stroke = (c, w) => { doc.setDrawColor(...c); doc.setLineWidth(w); };
  const badge = (n, x, y, r = 2.2) => {          // x, y: the badge's centre
    doc.setFillColor(...PURPLE); doc.circle(x, y, r, 'F');
    font(r > 2.4 ? 7.4 : 6.6, 'bold', GOLD); doc.text(String(n), x, y + (r > 2.4 ? 0.95 : 0.85), { align: 'center' });
  };
  const heading = (t, n) => {
    let x = L;
    if (n) { badge(n, L + 2.7, y - 1.3, 2.7); x = L + 7.5; }
    font(11, 'bold', PURPLE); doc.text(safe(t), x, y);
    y += 1.8; stroke(PURPLE, 0.5); doc.line(L, y, R, y); y += 4.5;
  };
  const label = (n, t, x, yy) => {
    let tx = x;
    if (n) { badge(n, x + 2.2, yy - 1); tx = x + 6; }
    font(7.8, 'bold', PURPLE); doc.text(safe(t), tx, yy);
  };
  const field = (n, t, value, x, w, yy) => {       // label, then the value on an underline
    label(n, t, x, yy);
    font(9.5); doc.text(wrap(value, w - 1)[0] || '', x + 0.4, yy + 5.6);
    stroke(RULE, 0.25); doc.line(x, yy + 7.2, x + w, yy + 7.2);
  };

  let y = 17;
  // heading
  font(18, 'bold', PURPLE); doc.text('Yacht bunker delivery note', L, y);
  font(7.6, 'bold', PURPLE); doc.text('MARPOL Annex VI, regulation 18.5 and appendix V', R, y - 4, { align: 'right' });
  font(7.6, 'normal', GREY); doc.text('As amended, including flash point from 1 May 2024', R, y - 0.6, { align: 'right' });
  y += 3; stroke(GOLD, 0.8); doc.line(L, y, R, y);
  y += 4.2; font(7.8, 'normal', GREY); doc.text("To be completed and signed by the fuel oil supplier's representative.", L, y);

  // 1 to 4
  y += 8.5; heading('Ship, port and supplier');
  const G = 5, C = (W - 2 * G) / 3;
  field(1, 'Name and IMO number of receiving ship', v('ship'), L, 2 * C + G, y);
  field(2, 'Port', v('port'), L + 2 * (C + G), C, y);
  y += 11.5;
  field(3, 'Date of commencement of bunkering', v('date'), L, C, y);
  const sx = L + C + G, sw = 2 * C + G;
  label(4, 'Name, address and telephone number of marine fuel oil supplier', sx, y);
  stroke(BOX, 0.25); doc.roundedRect(sx, y + 1.6, sw, 17.6, 2, 2);
  font(9); doc.text(wrap(v('supplier'), sw - 4).slice(0, 4), sx + 2, y + 5.6, { lineHeightFactor: 1.3 });
  y += 19.2;

  // 5 to 9
  y += 8; heading('Fuel delivered');
  const cw = [0.31, 0.1725, 0.1725, 0.1725, 0.1725].map((f) => f * W);
  const xs = cw.reduce((a, w, i) => (a.push(a[i] + w), a), [L]);
  const heads = [[5, 'Product name(s)', ''], [6, 'Quantity', ''], [7, 'Density at 15 °C (kg/m3)', 'Tested to ISO 3675 or ISO 12185'],
                 [8, 'Sulphur content (% m/m)', 'Tested to ISO 8754'], [9, 'Flash point (°C)', 'Or state ">= 70 °C"\nTested to ISO 2719']];
  const hh = 19;
  doc.setFillColor(...TINT); doc.rect(L, y, W, hh, 'F');
  heads.forEach(([n, t, sub], i) => {
    badge(n, xs[i] + 3.8, y + 3.6);
    font(8.2, 'bold', PURPLE); const tl = wrap(t, cw[i] - 3.6); doc.text(tl, xs[i] + 1.6, y + 9.6);
    const yb = y + 9.6 + tl.length * 3.4;
    if (i === 1) {
      font(7.2, 'normal', GREY); doc.text('Unit:', xs[i] + 1.6, yb + 0.6);
      doc.setFillColor(255, 255, 255); doc.rect(xs[i] + 8.5, yb - 2.8, cw[i] - 10.5, 4.4, 'F');
      stroke(RULE, 0.25); doc.line(xs[i] + 8.5, yb + 1.6, xs[i + 1] - 2, yb + 1.6);
      font(8.6); doc.text(wrap(v('unit'), cw[i] - 11)[0] || '', xs[i] + 9.2, yb + 0.6);
    } else if (sub) { font(6.8, 'normal', GREY); doc.text(sub.split('\n').flatMap((t) => wrap(t, cw[i] - 3.4)), xs[i] + 1.6, yb - 0.6); }
  });
  stroke(LINE, 0.25); doc.rect(L, y, W, hh); xs.slice(1, -1).forEach((x) => doc.line(x, y, x, y + hh));
  y += hh;
  const body = [...form.querySelectorAll('.bdn-table tbody tr')].map((tr) => [...tr.querySelectorAll('input')].map((i) => i.value.trim()));
  for (const r of body) {
    font(9); const cells = r.map((c, i) => wrap(c, cw[i] - 3.2));
    const h = Math.max(8.8, ...cells.map((c) => c.length * 3.9 + 3));
    stroke(LINE, 0.25); doc.rect(L, y, W, h); xs.slice(1, -1).forEach((x) => doc.line(x, y, x, y + h));
    cells.forEach((c, i) => doc.text(c, xs[i] + 1.6, y + 5.6));
    y += h;
  }

  // 10
  y += 9; heading("Declaration by the fuel oil supplier's representative", 10);
  font(8.4); const intro = wrap('I certify that the fuel oil supplied is in conformity with regulation 18.3 of MARPOL Annex VI and that its sulphur content does not exceed (mark the applicable box with a cross):', W);
  doc.text(intro, L, y); y += intro.length * 3.6 + 1.4;
  const ticks = [[false, 'd1', 'the limit value given by regulation 14.1 of MARPOL Annex VI;'],
                 [false, 'd2', 'the limit value given by regulation 14.4 of MARPOL Annex VI; or'],
                 [false, 'd3', `the purchaser's specified limit value of ${v('limit') || '__________'} (% m/m), completed by the supplier's representative on the basis of the purchaser's notification that the fuel oil is intended to be used:`],
                 [true, 'd3a', 'in combination with an equivalent means of compliance in accordance with regulation 4 of MARPOL Annex VI; or'],
                 [true, 'd3b', 'under a relevant exemption for a ship to conduct trials for sulphur oxides emission reduction and control technology research in accordance with regulation 3.2 of MARPOL Annex VI.']];
  font(8.4);
  const tl = ticks.map(([sub, , t]) => wrap(t, W - (sub ? 18 : 10)));
  const th = tl.map((l) => l.length * 3.5 + 2.6);
  const top = y, total = th.reduce((a, b) => a + b, 0);
  ticks.forEach(([sub, name], i) => {
    const x = L + (sub ? 9.5 : 2.4), yy = y + 4.1;
    if (i) { stroke(LINE, 0.25); doc.line(L, y, R, y); }
    stroke(PURPLE, 0.3); doc.roundedRect(x, yy - 3, 3.4, 3.4, 0.5, 0.5);
    if (on(name)) { doc.setLineWidth(0.45); doc.line(x + 0.6, yy - 2.4, x + 2.8, yy - 0.2); doc.line(x + 2.8, yy - 2.4, x + 0.6, yy - 0.2); }
    font(8.4); doc.text(tl[i], x + 5.6, yy, { lineHeightFactor: 1.18 });
    y += th[i];
  });
  stroke(LINE, 0.25); doc.roundedRect(L, top, W, total, 2, 2);

  // name, date, signature and stamp
  y += 7;
  const SW = 62, lw = (W - SW - 2 * G - G) / 2;
  field(null, "Supplier's representative: name", v('rep'), L, lw, y);
  field(null, 'Date', v('signed'), L + lw + G, lw, y);
  label(null, "Supplier's stamp", R - SW, y);
  stroke(BOX, 0.3); doc.setLineDashPattern([1.2, 0.9], 0); doc.roundedRect(R - SW, y + 1.6, SW, 38, 2, 2); doc.setLineDashPattern([], 0);
  const py = y + 11.5, pw = 2 * lw + G;
  label(null, 'Signature', L, py);
  stroke(BOX, 0.25); doc.roundedRect(L, py + 1.6, pw, 22, 2, 2);
  if (signed && pad) {
    const ratio = pad.height / pad.width, sh = Math.min(21, pw * ratio), sw2 = sh / ratio;
    doc.addImage(pad.toDataURL('image/png'), 'PNG', L + 0.5, py + 2.1, sw2, sh);
  }
  y += 41.5;

  // footer
  y += 3; stroke(GOLD, 0.8); doc.line(L, y, R, y); y += 4;
  font(7.2, 'bold', PURPLE); doc.text('Regulation 18:', L, y);
  const lead = doc.getTextWidth('Regulation 18: ');
  font(7.2, 'normal', GREY);
  const ft = wrap("keep this note on board for three years after delivery. Keep the MARPOL delivered sample, sealed and signed by the supplier's representative and the officer in charge of bunkering, until the fuel is substantially consumed, and for at least 12 months.", W - lead);
  doc.text(ft[0], L + lead, y);
  if (ft.length > 1) doc.text(wrap(ft.slice(1).join(' '), W), L, y + 3.2);
  return doc.output('blob');
}

const coarse = matchMedia('(pointer: coarse)').matches;
let pending = null;
const btn = document.querySelector('[data-bdn-pdf]');
const status = btn?.closest('.bdn-save')?.querySelector('.cl-save-status');
const say = (m, err) => { if (status) { status.textContent = m; status.classList.toggle('err', !!err); } };
function fileName() {
  const ship = v('ship').split(/[,(]| IMO/i)[0].replace(/[^\p{L}\p{N} ._-]+/gu, '').trim().slice(0, 40);
  return `Bunker delivery note${ship ? ' - ' + ship : ''} - ${new Date().toISOString().slice(0, 10)}.pdf`;
}
btn?.addEventListener('click', async () => {
  const label = btn.textContent;
  try {
    if (pending) { const f = pending; pending = null; btn.textContent = label; await navigator.share({ files: [f], title: f.name }); return; }
    btn.disabled = true; say('Making the PDF…');
    await load();
    const file = new File([build()], fileName(), { type: 'application/pdf' });
    if (coarse && navigator.canShare?.({ files: [file] })) {
      try { await navigator.share({ files: [file], title: file.name }); say('Done.'); }
      catch (e) {
        if (e.name === 'NotAllowedError') { pending = file; btn.textContent = 'Tap again to share the PDF'; say('The PDF is ready.'); }
        else if (e.name !== 'AbortError') { download(file); }
        else say('');
      }
    } else download(file);
  } catch (e) { say((e && e.message) || 'The PDF could not be made. Please use Print instead.', true); }
  finally { btn.disabled = false; }
});
function download(file) {
  const url = URL.createObjectURL(file);
  const a = Object.assign(document.createElement('a'), { href: url, download: file.name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
  say('The PDF has downloaded.');
}
