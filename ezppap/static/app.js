document.getElementById('copy')?.addEventListener('click', () => {
  const selected = Array.from(document.querySelectorAll('.candidate:checked'), c => JSON.parse(c.dataset.mapping));
  document.getElementById('mapping').value = JSON.stringify(selected, null, 2);
});