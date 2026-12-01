// Glossary search. The terms are already in the page (written from the database by
// scripts/build_data_pages.py); this only filters them as the reader types.
const list = document.getElementById('glossary');
const search = document.getElementById('search');
const status = document.getElementById('status');

const groups = [...list.querySelectorAll('section.group')].map(section => ({
  section,
  terms: [...section.querySelectorAll('dt')].map(dt => {
    const dd = dt.nextElementSibling;
    return { dt, dd, text: (dt.textContent + ' ' + (dd ? dd.textContent : '')).toLowerCase() };
  }),
}));
const total = groups.reduce((n, g) => n + g.terms.length, 0);

function render() {
  const q = search.value.trim().toLowerCase();
  let shown = 0;
  for (const g of groups) {
    let any = false;
    for (const t of g.terms) {
      const hit = !q || t.text.includes(q);
      t.dt.hidden = !hit;
      if (t.dd) t.dd.hidden = !hit;
      if (hit) { any = true; shown++; }
    }
    g.section.hidden = !any;
  }
  status.textContent = q ? `${shown} of ${total} terms` : `${total} terms`;
}

search.addEventListener('input', render);
render();
