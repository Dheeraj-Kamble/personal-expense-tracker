(() => {
  const dialog = document.getElementById('expense-dialog');
  const open = () => { if (dialog?.showModal) dialog.showModal(); };
  document.getElementById('open-modal')?.addEventListener('click', open);
  document.querySelector('[data-open-modal]')?.addEventListener('click', open);
  document.querySelector('.dialog-close')?.addEventListener('click', () => dialog.close());
  document.querySelector('.cancel-button')?.addEventListener('click', () => dialog.close());
  dialog?.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  document.querySelectorAll('.flash-close').forEach(button => button.addEventListener('click', () => button.parentElement.remove()));

  const money = cents => `₹${(cents / 100).toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
  const chart = document.querySelector('.bar-chart');
  if (chart) {
    const columns = [...chart.querySelectorAll('.chart-column')];
    const values = columns.map(column => Number(column.dataset.value));
    const max = Math.max(...values, 1);
    columns.forEach(column => {
      const value = Number(column.dataset.value);
      column.querySelector('.bar').style.height = `${Math.max(value / max * 88, 4)}%`;
      column.querySelector('.bar-tooltip').textContent = `${money(value)} · ${column.dataset.day}`;
    });
  }
  const donut = document.querySelector('.donut-chart');
  if (donut) {
    const categories = JSON.parse(donut.dataset.categories);
    const colors = ['#8874ed', '#53baa0', '#f2a76f', '#62a7db', '#e77d92', '#edcc68'];
    let cursor = 0;
    const segments = categories.map((category, i) => {
      const start = cursor;
      cursor += category.share;
      return `${colors[i % colors.length]} ${start}% ${cursor}%`;
    });
    if (segments.length) donut.style.background = `conic-gradient(${segments.join(', ')})`;
  }
})();
