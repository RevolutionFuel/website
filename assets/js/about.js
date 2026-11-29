// Keep the combined-experience figure current without a rebuild:
// years since each founder entered yacht fuel, rounded down to the nearest 5.
const el = document.querySelector('[data-experience]');
if (el) {
  const year = new Date().getFullYear();
  const total = el.dataset.experience.split(',').reduce((sum, y) => sum + (year - Number(y)), 0);
  el.textContent = `${Math.floor(total / 5) * 5}+`;
}
