// Yacht fuel bunkering delivery checklist (bunkering-checklist/): the "Print this page" button.
// ("Email me a copy" was removed on 20 Dec 2026: sending to any address the visitor types was a spam risk.)
document.querySelector('[data-print]')?.addEventListener('click', () => print());
