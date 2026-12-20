// Yacht fuel bunkering delivery checklist (bunkering-checklist/): "Print this page", and "Email me a copy",
// which sends the completed checklist to the visitor's own address through the submit-enquiry function
// (kind "checklist"; nothing is stored but a rate-limit row).
const ENDPOINT = 'https://rcmnlpnahbqfczudrftl.supabase.co/functions/v1/submit-enquiry';
const opened = Date.now();
document.querySelector('[data-print]')?.addEventListener('click', () => print());

const sheet = document.querySelector('.cl-sheet');
const txt = (el) => (el?.textContent || '').replace(/\s+/g, ' ').trim();
const val = (el) => (el?.value || '').trim();

function collect() {
  const sections = [];
  const details = [...sheet.querySelectorAll(':scope > .cl-fields .cl-field')]
    .map((l) => ({ label: txt(l.querySelector('span')), value: val(l.querySelector('input')) })).filter((f) => f.value);
  if (details.length) sections.push({ title: 'Details', fields: details });
  for (const sec of sheet.querySelectorAll('.cl-sec')) {
    const title = txt(sec.querySelector('h2')).replace(/^(\d)\s*/, '$1 ');
    const fields = [];
    const unit = sec.querySelector('.cl-unit input:checked');
    if (unit) fields.push({ label: 'Unit used in the table', value: unit.value });
    for (const table of sec.querySelectorAll('.cl-table')) {
      const heads = [...table.querySelectorAll('thead th')].map(txt);
      table.querySelectorAll('tbody tr').forEach((tr, i) => {
        const cells = [...tr.children];
        const rowHead = tr.querySelector('th[scope=row]');
        const parts = cells.map((c, j) => {
          const v = c.tagName === 'TH' ? '' : val(c.querySelector('input'));
          return v ? `${heads[j]}: ${v}` : '';
        }).filter(Boolean);
        if (parts.length) fields.push({ label: rowHead ? txt(rowHead) : `Row ${i + 1}`, value: parts.join(' | ') });
      });
    }
    for (const l of sec.querySelectorAll('.cl-field')) {
      const v = val(l.querySelector('input'));
      if (v) fields.push({ label: txt(l.querySelector('span')), value: v });
    }
    for (const box of sec.querySelectorAll('.cl-list input[type=checkbox]')) {
      const group = box.closest('.cl-group')?.querySelector('h3');
      fields.push({ label: (group ? txt(group) + ': ' : '') + txt(box.nextElementSibling), value: box.checked ? 'Done' : 'Not ticked' });
    }
    if (fields.length) sections.push({ title, fields });
  }
  return sections;
}

const form = document.querySelector('.cl-email-form');
const status = document.querySelector('.cl-email-status');
form?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const email = val(form.email);
  const say = (msg, ok) => { status.textContent = msg; status.className = 'cl-email-status ' + (ok ? 'ok' : 'err'); };
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { say('Please enter a valid email address.'); form.email.focus(); return; }
  const button = form.querySelector('button');
  button.disabled = true; say('Sending…', true);
  try {
    const yacht = val(sheet.querySelector('.cl-fields .cl-field input'));
    const res = await fetch(ENDPOINT, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ kind: 'checklist', email, yacht, sections: collect(), website: val(form.website), elapsedMs: Date.now() - opened }),
    });
    const out = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(out.error || 'The copy could not be sent. Please print the page instead.');
    say(`Sent to ${email}. It may take a minute to arrive; check your junk folder if it doesn't.`, true);
  } catch (err) {
    say(err.message || 'The copy could not be sent. Please print the page instead.');
  } finally { button.disabled = false; }
});
