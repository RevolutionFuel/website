// Yacht fuel bunkering delivery checklist (bunkering-checklist/): "Print this page", and "Save or share as PDF",
// which turns the completed checklist into a PDF on the visitor's own device (jsPDF, loaded on demand) and opens
// the device's share menu (phones and tablets) or downloads it (computers). Nothing is sent to us.
// ("Email me a copy" was removed on 20 Dec 2026: sending to any address the visitor types was a spam risk.)
document.querySelectorAll('[data-print]').forEach((b) => b.addEventListener('click', () => print()));

const sheet = document.querySelector('.cl-sheet');
const JSPDF = new URL('../vendor/jspdf-4.2.1/jspdf.umd.min.js', import.meta.url).href;
const txt = (el) => (el?.textContent || '').replace(/\s+/g, ' ').trim();
const val = (el) => (el?.value || '').trim();

// ---------- loading the PDF tool and the logo (started early so the share menu can open straight away) ----------
let ready;
function prepare() {
  ready ??= Promise.all([
    window.jspdf ? Promise.resolve() : new Promise((res, rej) => {
      const s = document.createElement('script');
      s.src = JSPDF; s.onload = res; s.onerror = () => { ready = undefined; rej(new Error('The PDF tool could not be loaded.')); };
      document.head.append(s);
    }),
    logoPng(),
  ]).then(([, logo]) => logo);
  return ready;
}
async function logoPng() {
  const img = sheet.querySelector('.cl-head img');
  if (!img) return null;
  try {
    const pic = new Image();
    pic.src = img.currentSrc || img.src;
    await pic.decode();
    const w = 708, h = Math.round(w * (pic.naturalHeight || 48) / (pic.naturalWidth || 177));
    const c = Object.assign(document.createElement('canvas'), { width: w, height: h });
    const g = c.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h);     // JPEG on white: a fraction of the size of a PNG in the PDF
    g.drawImage(pic, 0, 0, w, h);
    return { data: c.toDataURL('image/jpeg', 0.92), ratio: h / w };
  } catch { return null; }
}
['pointerdown', 'focusin', 'keydown'].forEach((t) => sheet?.addEventListener(t, () => prepare().catch(() => {}), { once: true, passive: true }));

// ---------- reading the page ----------
function read() {
  const details = [...sheet.querySelectorAll(':scope > .cl-fields .cl-field')]
    .map((l) => [txt(l.querySelector('span')), val(l.querySelector('input'))]);
  const sections = [...sheet.querySelectorAll('.cl-sec')].map((sec) => {
    const h = sec.querySelector('h2');
    const num = txt(h.querySelector('span'));
    const out = { num, title: num ? txt(h).slice(num.length).trim() : txt(h), parts: [] };
    for (const el of sec.children) {
      if (el.tagName === 'OL') out.parts.push({ notes: [...el.children].map(txt) });
      else if (el.matches('.cl-list')) out.parts.push({ list: items(el) });
      else if (el.matches('.cl-group')) out.parts.push({ group: txt(el.querySelector('h3')), list: items(el.querySelector('.cl-list')) });
      else if (el.matches('.cl-unit')) out.parts.push({ unit: [...el.querySelectorAll('label')].map((l) => [txt(l), l.querySelector('input').checked]) });
      else if (el.matches('.cl-table-wrap') || el.matches('.cl-table')) out.parts.push({ table: table(el.matches('table') ? el : el.querySelector('table')) });
      else if (el.matches('.cl-fields')) out.parts.push({ fields: [...el.querySelectorAll('.cl-field')].map((l) => [txt(l.querySelector('span')), val(l.querySelector('input'))]) });
      else if (el.matches('.cl-field')) out.parts.push({ fields: [[txt(el.querySelector('span')), val(el.querySelector('input'))]], wide: true });
    }
    return out;
  });
  return { title: txt(sheet.querySelector('.cl-head h2')), version: txt(sheet.querySelector('.cl-head p')), details, sections,
           foot: [...sheet.querySelectorAll('.cl-foot p')].map(txt) };
}
const items = (ul) => [...ul.querySelectorAll('li')].map((li) => [txt(li.querySelector('span')), li.querySelector('input').checked]);
function table(t) {
  return { head: [...t.querySelectorAll('thead th')].map(txt),
           rows: [...t.querySelectorAll('tbody tr')].map((tr) => [...tr.children].map((c) => c.tagName === 'TH' ? txt(c) : val(c.querySelector('input')))) };
}

// ---------- drawing the PDF ----------
// Standard PDF fonts only cover Western European characters: anything else becomes "?".
const safe = (s) => String(s).replace(/\u00B3/g, '3').replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"').replace(/\u2265/g, '>=')
  .replace(/[\u2013\u2014]/g, '-').replace(/\u2026/g, '...').replace(/[^\x20-\x7E\xA0-\xFF\u20AC]/g, '?');
const rgbOf = (name, fallback) => {          // a colour variable as [r, g, b] for jsPDF (the ?colours preview changes them)
  const m = /^#([0-9a-f]{6})$/i.exec(getComputedStyle(document.documentElement).getPropertyValue(name).trim());
  return m ? [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16)) : fallback;
};
const PURPLE = rgbOf('--rf-purple-900', [31, 6, 79]), GOLD = rgbOf('--rf-gold-300', [247, 191, 74]), GOLD7 = [127, 86, 9], GREY = [98, 98, 110], LINE = [205, 203, 214], TINT = rgbOf('--rf-purple-50', [246, 244, 255]);

function build(data, logo) {
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF({ unit: 'mm', format: 'a4' });
  const L = 14, R = 196, W = R - L, TOP = 14, BOTTOM = 280;
  let y = TOP;
  const font = (size, style = 'normal', color = [24, 23, 33]) => { doc.setFont('helvetica', style); doc.setFontSize(size); doc.setTextColor(...color); };
  const room = (h) => { if (y + h > BOTTOM) { doc.addPage(); y = TOP; } };
  const lines = (s, w) => doc.splitTextToSize(safe(s), w);
  const lh = (size) => size * 0.42;

  // heading
  if (logo) doc.addImage(logo.data, 'JPEG', L, y, 46, 46 * logo.ratio);
  font(15, 'bold', PURPLE); doc.text(safe(data.title), R, y + 5, { align: 'right' });
  font(8, 'normal', GREY); doc.text(safe(data.version), R, y + 10, { align: 'right' });
  y += 15; doc.setDrawColor(...GOLD); doc.setLineWidth(0.8); doc.line(L, y, R, y); y += 5;

  const fieldGrid = (pairs, cols) => {
    const cw = (W - (cols - 1) * 5) / cols;
    for (let i = 0; i < pairs.length; i += cols) {
      const row = pairs.slice(i, i + cols);
      font(9.5);
      const hts = row.map(([, v]) => Math.max(1, lines(v || ' ', cw).length));
      const h = 4 + Math.max(...hts) * lh(9.5) + 2.5;
      room(h);
      row.forEach(([label, v], j) => {
        const x = L + j * (cw + 5);
        font(7.5, 'bold', PURPLE); doc.text(lines(label, cw)[0], x, y + 2.5);
        font(9.5); doc.text(lines(v || '', cw), x, y + 6.5);
        doc.setDrawColor(...LINE); doc.setLineWidth(0.2); doc.line(x, y + h - 1, x + cw, y + h - 1);
      });
      y += h + 1;
    }
  };
  fieldGrid(data.details, 3);

  const box = (x, yy, on) => {
    doc.setDrawColor(...PURPLE); doc.setLineWidth(0.3); doc.rect(x, yy, 3.4, 3.4);
    if (on) { doc.setLineWidth(0.6); doc.line(x + 0.7, yy + 1.8, x + 1.4, yy + 2.7); doc.line(x + 1.4, yy + 2.7, x + 2.8, yy + 0.7); }
  };
  const list = (rows) => {
    for (const [t, on] of rows) {
      font(9);
      const ls = lines(t, W - 9);
      const h = ls.length * lh(9) + 1.7;
      room(h);
      box(L + 1, y + 0.5, on);
      font(9); doc.text(ls, L + 7, y + 3.1);
      y += h;
      doc.setDrawColor(230, 228, 236); doc.setLineWidth(0.15); doc.line(L, y - 0.8, R, y - 0.8);
    }
  };

  for (const sec of data.sections) {
    room(14); y += 4;
    if (sec.num) {
      doc.setFillColor(...PURPLE); doc.circle(L + 3, y + 0.2, 3, 'F');
      font(8.5, 'bold', GOLD); doc.text(sec.num, L + 3, y + 1.3, { align: 'center' });
    }
    font(12, 'bold', PURPLE); doc.text(safe(sec.title), L + (sec.num ? 8 : 0), y + 1.6);
    y += 4; doc.setDrawColor(...PURPLE); doc.setLineWidth(0.5); doc.line(L, y, R, y); y += 3;
    for (const p of sec.parts) {
      if (p.notes) {
        font(8.8);
        const all = p.notes.map((n, i) => lines(`${i + 1}. ${n}`, W - 8));
        const h = all.reduce((n, ls) => n + ls.length * lh(8.8) + 1, 0) + 3;
        room(h);
        doc.setFillColor(255, 248, 232); doc.rect(L, y - 1, W, h, 'F');
        doc.setFillColor(...GOLD7); doc.rect(L, y - 1, 1, h, 'F');
        let yy = y + 2.6;
        for (const ls of all) { font(8.8); doc.text(ls, L + 4, yy); yy += ls.length * lh(8.8) + 1; }
        y += h + 1;
      } else if (p.list) {
        if (p.group) { room(10); y += 1.5; font(7.8, 'bold', GOLD7); doc.text(safe(p.group).toUpperCase(), L, y + 2); y += 4; }
        list(p.list);
      } else if (p.unit) {
        room(7); font(8.5, 'bold', PURPLE); doc.text('Unit used in the table:', L, y + 3);
        let x = L + 36;
        for (const [t, on] of p.unit) {
          doc.setDrawColor(...PURPLE); doc.setLineWidth(0.3); doc.circle(x + 1.5, y + 2, 1.5);
          if (on) { doc.setFillColor(...PURPLE); doc.circle(x + 1.5, y + 2, 0.8, 'F'); }
          font(8.5); doc.text(safe(t), x + 4.5, y + 3); x += 22;
        }
        y += 7;
      } else if (p.table) {
        const { head, rows } = p.table, n = head.length;
        const first = head.length === 4 && /role/i.test(head[0]) ? 0.18 : 1 / n;
        const cw = [W * first, ...Array(n - 1).fill((W - W * first) / (n - 1))];
        const xs = cw.reduce((a, w, i) => (a.push(a[i] + w), a), [L]);
        font(7.5, 'bold');
        const hh = Math.max(...head.map((h, i) => lines(h, cw[i] - 2).length)) * lh(7.5) + 3;
        const rowH = (r) => { font(8.5); return Math.max(6.5, ...r.map((v, i) => lines(v || ' ', cw[i] - 2).length * lh(8.5) + 3)); };
        room(hh + rowH(rows[0] || ['']));
        const drawHead = () => {
          doc.setFillColor(...TINT); doc.rect(L, y, W, hh, 'F');
          head.forEach((h, i) => { font(7.5, 'bold', PURPLE); doc.text(lines(h, cw[i] - 2), xs[i] + 1, y + 3); });
          doc.setDrawColor(...LINE); doc.setLineWidth(0.2); doc.rect(L, y, W, hh);
          xs.slice(1, -1).forEach((x) => doc.line(x, y, x, y + hh));
          y += hh;
        };
        drawHead();
        for (const r of rows) {
          const h = rowH(r);
          if (y + h > BOTTOM) { doc.addPage(); y = TOP; drawHead(); }
          r.forEach((v, i) => { font(8.5, i === 0 && /role/i.test(head[0]) ? 'bold' : 'normal', i === 0 && /role/i.test(head[0]) ? PURPLE : [24, 23, 33]); doc.text(lines(v, cw[i] - 2), xs[i] + 1, y + 4); });
          doc.setDrawColor(...LINE); doc.rect(L, y, W, h); xs.slice(1, -1).forEach((x) => doc.line(x, y, x, y + h));
          y += h;
        }
        y += 2;
      } else if (p.fields) {
        fieldGrid(p.fields, p.wide ? 1 : 3);
      }
    }
  }

  // closing lines, then every page's footer
  room(14); y += 3; doc.setDrawColor(...GOLD); doc.setLineWidth(0.6); doc.line(L, y, R, y); y += 4;
  for (const f of data.foot) { font(7.2, 'normal', GREY); const ls = lines(f, W); room(ls.length * 3.2); font(7.2, 'normal', GREY); doc.text(ls, L, y); y += ls.length * 3.2 + 0.8; }
  const made = new Date().toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  const pages = doc.getNumberOfPages();
  for (let i = 1; i <= pages; i++) {
    doc.setPage(i); font(7, 'normal', GREY);
    doc.text(safe(`Revolution Fuel · ${data.title} · completed ${made} · +44 20 7383 7072 · fuel@revolutionfuel.com`), L, 291);
    doc.text(`Page ${i} of ${pages}`, R, 291, { align: 'right' });
  }
  return doc.output('blob');
}

// ---------- the buttons ----------
const coarse = matchMedia('(pointer: coarse)').matches;
let pending = null;                       // a PDF made but not yet shared (the share menu needs a fresh tap)

function fileName(data) {
  const yacht = (data.details[0]?.[1] || '').replace(/[^\p{L}\p{N} ._-]+/gu, '').trim().slice(0, 40);
  const day = new Date().toISOString().slice(0, 10);
  return `Bunkering checklist${yacht ? ' - ' + yacht : ''} - ${day}.pdf`;
}
function download(file) {
  const url = URL.createObjectURL(file);
  const a = Object.assign(document.createElement('a'), { href: url, download: file.name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
}

for (const btn of document.querySelectorAll('[data-save-pdf]')) {
  const status = btn.closest('.cl-save')?.querySelector('.cl-save-status') ?? document.querySelector('.cl-save-status');
  const label = btn.textContent;
  const say = (m, err) => { if (status) { status.textContent = m; status.classList.toggle('err', !!err); } };
  btn.addEventListener('click', async () => {
    try {
      if (pending) { const f = pending; pending = null; btn.textContent = label; await navigator.share({ files: [f], title: f.name }); say('Shared.'); return; }
      btn.disabled = true; say('Making the PDF…');
      const logo = await prepare();
      const data = read();
      const file = new File([build(data, logo)], fileName(data), { type: 'application/pdf' });
      if (coarse && navigator.canShare?.({ files: [file] })) {
        try { await navigator.share({ files: [file], title: file.name }); say('Done.'); }
        catch (e) {
          if (e.name === 'NotAllowedError') { pending = file; btn.textContent = 'Tap again to share the PDF'; say('The PDF is ready.'); }
          else if (e.name !== 'AbortError') { download(file); say('The PDF has downloaded.'); }
          else say('');
        }
      } else { download(file); say('The PDF has downloaded. Attach it to an email to send it.'); }
    } catch (e) {
      say((e && e.message) || 'The PDF could not be made. Please use Print instead.', true);
    } finally { btn.disabled = false; }
  });
}
