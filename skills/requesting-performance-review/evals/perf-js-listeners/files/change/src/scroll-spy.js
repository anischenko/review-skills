export function initScrollSpy(table) {
  window.addEventListener('scroll', () => {
    const marker = window.scrollY + 120;
    const rows = table.querySelectorAll('tbody tr');
    rows.forEach((row) => {
      const top = row.offsetTop;
      const active = top <= marker && top + row.offsetHeight > marker;
      row.classList.toggle('current', active);
      row.style.paddingLeft = active ? '8px' : '0';
    });
  });
}
