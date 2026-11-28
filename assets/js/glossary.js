import { supabase, esc } from './supabase.js?v=db21f6e7';

const list = document.getElementById('glossary');
const search = document.getElementById('search');
const status = document.getElementById('status');

let terms = [];

async function load() {
  const { data, error } = await supabase
    .from('glossary_terms')
    .select('id, term, definition, category, category_order, display_order')
    .order('category_order')
    .order('display_order');

  if (error) {
    status.textContent = 'Could not load the glossary. Please try again later.';
    console.error(error);
    return;
  }
  terms = data;
  render();
}

function render() {
  const q = search.value.trim().toLowerCase();
  const shown = q
    ? terms.filter(t => t.term.toLowerCase().includes(q) || (t.definition || '').toLowerCase().includes(q))
    : terms;

  status.textContent = `${shown.length} of ${terms.length} terms`;

  const groups = new Map();
  for (const t of shown) {
    if (!groups.has(t.category)) groups.set(t.category, []);
    groups.get(t.category).push(t);
  }

  list.innerHTML = [...groups].map(([category, items]) => `
    <section class="group">
      <h2>${esc(category)}</h2>
      <dl>
        ${items.map(t => `<dt>${esc(t.term)}</dt><dd>${esc(t.definition)}</dd>`).join('')}
      </dl>
    </section>`).join('');
}

search.addEventListener('input', render);
load();
