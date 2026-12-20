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

function build() {
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF({ unit: 'mm', format: 'a4' });
  const L = 13, R = 197, W = R - L, LINE = 0.4;
  const font = (size, style = 'normal', c = 17) => { doc.setFont('helvetica', style); doc.setFontSize(size); doc.setTextColor(c, c, c); };
  const wrap = (s, w) => doc.splitTextToSize(safe(s), w);
  doc.setDrawColor(34, 34, 34); doc.setLineWidth(LINE);
  let y = 17;
  font(19, 'bold'); doc.text('Yacht bunker delivery note', L, y); y += 6;
  font(8.5, 'normal', 51);
  const lead = wrap('Information required by MARPOL Annex VI, regulation 18.5 and appendix V (as amended, including flash point from 1 May 2024). To be completed and signed by the fuel oil supplier\'s representative.', W);
  doc.text(lead, L, y); y += lead.length * 3.6 + 2;

  // items 1 to 4
  const LW = 56;
  const rows = [['1', 'Name and IMO number of receiving ship', v('ship'), 9], ['2', 'Port', v('port'), 9],
                ['3', 'Date of commencement of bunkering', v('date'), 9], ['4', 'Name, address and telephone number of marine fuel oil supplier', v('supplier'), 20]];
  for (const [n, label, value, h0] of rows) {
    font(9.5); const vl = wrap(value, W - LW - 4);
    font(9, 'bold'); const ll = wrap(label, LW - 9);
    const h = Math.max(h0, ll.length * 3.8 + 3, vl.length * 4.2 + 3);
    doc.setFillColor(241, 241, 241); doc.rect(L, y, LW, h, 'F');
    doc.rect(L, y, W, h); doc.line(L + LW, y, L + LW, y + h);
    font(9, 'bold', 85); doc.text(n, L + 2, y + 4.4);
    font(9, 'bold'); doc.text(ll, L + 7, y + 4.4);
    font(9.5); doc.text(vl, L + LW + 2, y + 4.6);
    y += h;
  }
  y += 3;

  // items 5 to 9
  const cw = [0.33, 0.17, 0.17, 0.16, 0.17].map((f) => f * W);
  const xs = cw.reduce((a, w, i) => (a.push(a[i] + w), a), [L]);
  const heads = [['5', 'Product name(s)', ''], ['6', 'Quantity', `Unit: ${v('unit')}`], ['7', 'Density at 15 °C (kg/m3)', 'Tested to ISO 3675 or ISO 12185'],
                 ['8', 'Sulphur content (% m/m)', 'Tested to ISO 8754'], ['9', 'Flash point (°C)', 'Or state ">= 70 °C". ISO 2719']];
  const hh = 17;
  doc.setFillColor(241, 241, 241); doc.rect(L, y, W, hh, 'F'); doc.rect(L, y, W, hh);
  heads.forEach(([n, t, sub], i) => {
    if (i) doc.line(xs[i], y, xs[i], y + hh);
    font(8.3, 'bold', 85); doc.text(n, xs[i] + 1.5, y + 4.2);
    font(8.3, 'bold'); const tl = wrap(t, cw[i] - 7); doc.text(tl, xs[i] + 6, y + 4.2);
    if (sub) { font(7.2, i === 1 ? 'normal' : 'normal', i === 1 ? 17 : 68); doc.text(wrap(sub, cw[i] - 3), xs[i] + 1.5, y + 4.2 + tl.length * 3.4 + 1); }
  });
  y += hh;
  const body = [...form.querySelectorAll('.bdn-table tbody tr')].map((tr) => [...tr.querySelectorAll('input')].map((i) => i.value.trim()));
  for (const r of body) {
    font(9); const cells = r.map((c, i) => wrap(c, cw[i] - 3));
    const h = Math.max(9.5, ...cells.map((c) => c.length * 3.9 + 3));
    doc.rect(L, y, W, h); xs.slice(1, -1).forEach((x) => doc.line(x, y, x, y + h));
    cells.forEach((c, i) => doc.text(c, xs[i] + 1.5, y + 5));
    y += h;
  }

  // item 10
  y += 5; font(10.5, 'bold', 85); doc.text('10', L, y); font(10.5, 'bold'); doc.text("Declaration by the fuel oil supplier's representative", L + 7, y); y += 2;
  const ticks = [[false, 'd1', 'the limit value given by regulation 14.1 of MARPOL Annex VI;'],
                 [false, 'd2', 'the limit value given by regulation 14.4 of MARPOL Annex VI; or'],
                 [false, 'd3', `the purchaser's specified limit value of ${v('limit') || '________'} (% m/m), completed by the supplier's representative on the basis of the purchaser's notification that the fuel oil is intended to be used:`],
                 [true, 'd3a', 'in combination with an equivalent means of compliance in accordance with regulation 4 of MARPOL Annex VI; or'],
                 [true, 'd3b', 'under a relevant exemption for a ship to conduct trials for sulphur oxides emission reduction and control technology research in accordance with regulation 3.2 of MARPOL Annex VI.']];
  font(9); const intro = wrap('I certify that the fuel oil supplied is in conformity with regulation 18.3 of MARPOL Annex VI and that its sulphur content does not exceed (mark the applicable box with a cross):', W - 6);
  const tl = ticks.map(([sub, , t]) => wrap(t, W - (sub ? 22 : 13)));
  const dh = 4 + intro.length * 3.9 + tl.reduce((n, l) => n + l.length * 3.9 + 1.6, 0) + 2;
  doc.rect(L, y, W, dh);
  let yy = y + 5; doc.text(intro, L + 3, yy); yy += intro.length * 3.9 + 1;
  ticks.forEach(([sub, name], i) => {
    const x = L + (sub ? 12 : 4);
    doc.rect(x, yy - 2.9, 3.6, 3.6);
    if (on(name)) { doc.setLineWidth(0.5); doc.line(x + 0.6, yy - 2.3, x + 3, yy + 0.1); doc.line(x + 3, yy - 2.3, x + 0.6, yy + 0.1); doc.setLineWidth(LINE); }
    doc.text(tl[i], x + 6, yy); yy += tl[i].length * 3.9 + 1.6;
  });
  y += dh + 3;

  // name, signature, date and stamp
  const SW = 72, rowsH = [12, 18, 11], sh = rowsH.reduce((a, b) => a + b, 0);
  doc.rect(L, y, W, sh); doc.line(R - SW, y, R - SW, y + sh);
  doc.line(L, y + rowsH[0], R - SW, y + rowsH[0]); doc.line(L, y + rowsH[0] + rowsH[1], R - SW, y + rowsH[0] + rowsH[1]);
  font(8, 'bold');
  doc.text("Supplier's representative: name", L + 2, y + 3.8); doc.text('Signature', L + 2, y + rowsH[0] + 3.8);
  doc.text('Date', L + 2, y + rowsH[0] + rowsH[1] + 3.8); doc.text("Supplier's stamp", R - SW + 2, y + 3.8);
  font(9.5); doc.text(wrap(v('rep'), W - SW - 6)[0] || '', L + 2, y + 9);
  doc.text(wrap(v('signed'), W - SW - 6)[0] || '', L + 2, y + rowsH[0] + rowsH[1] + 8.5);
  if (signed && pad) {
    const ratio = pad.height / pad.width, sw = Math.min(W - SW - 30, (rowsH[1] - 2) / ratio);
    doc.addImage(pad.toDataURL('image/png'), 'PNG', L + 22, y + rowsH[0] + 1, sw, sw * ratio);
  }
  y += sh + 4;

  font(7.3, 'normal', 68);
  doc.text(wrap("Regulation 18: keep this note on board for three years after delivery. Keep the MARPOL delivered sample, sealed and signed by the supplier's representative and the officer in charge of bunkering, until the fuel is substantially consumed, and for at least 12 months.", W), L, y);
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
