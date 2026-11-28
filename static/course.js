'use strict';
(() => {
  const page = document.querySelector('[data-course-id]');
  if (!page) return;
  const key = 'empowered.course.v1.' + page.dataset.device + '.' + page.dataset.courseId;
  const progress = page.querySelector('[data-course-progress]');
  const nodes = [...page.querySelectorAll('[data-node]')];
  const completed = () => {
    try { return JSON.parse(localStorage.getItem(key) || '[]'); } catch (_) { return []; }
  };
  const render = () => {
    const done = completed();
    nodes.forEach(node => {
      const isDone = done.includes(node.dataset.node);
      node.classList.toggle('is-complete', isDone);
      node.querySelector('.node-dot').textContent = isDone ? '✓' : String(nodes.indexOf(node)+1);
    });
    if (progress) progress.textContent = done.length + ' / ' + nodes.length + ' concepts explored';
  };
  window.addEventListener('storage', render);
  render();
})();
