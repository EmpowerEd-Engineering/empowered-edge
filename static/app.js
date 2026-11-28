'use strict';
// Progressive enhancement: core forms and navigation also work without JavaScript.
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', () => {
    const button = form.querySelector('button[type="submit"], button:not([type])');
    if (button) button.setAttribute('aria-busy', 'true');
  });
});
