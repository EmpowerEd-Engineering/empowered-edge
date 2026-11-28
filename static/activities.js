'use strict';
document.querySelectorAll('.activity-app').forEach(app => {
  const activity = JSON.parse(app.dataset.activity);
  const find = selector => app.querySelector(selector);
  const tabs = [...app.querySelectorAll('[data-panel]')];
  const sections = ['explore', 'practice', 'read'];
  const showPanel = name => {
    sections.forEach(section => { find('#panel-' + section).hidden = section !== name; });
    tabs.forEach(tab => {
      const active = tab.dataset.panel === name;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
    });
  };
  find('.learning-tabs').hidden = false;
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => showPanel(tab.dataset.panel));
    tab.addEventListener('keydown', event => {
      if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
      tabs[next].focus();
      showPanel(tabs[next].dataset.panel);
    });
  });
  showPanel('explore');
  find('[data-start-practice]').hidden = false;
  find('[data-start-practice]').addEventListener('click', () => { showPanel('practice'); find('[data-question-heading]').focus(); });

  if (activity.kind === 'water') {
    let state = 1;
    const phases = ['solid', 'liquid', 'gas'];
    const labels = ['Solid ice', 'Liquid water', 'Water vapor'];
    const descriptions = ['In ice, water molecules are arranged in an ordered structure. They vibrate around fixed positions.', 'In a liquid, particles stay close together but can move past one another.', 'In a gas, water molecules are far apart and move freely. Water vapor itself is invisible.'];
    const transitions = {'0-1':'Melting: adding enough heat changes ice into liquid water.', '1-2':'Evaporation: liquid water becomes water vapor as it gains energy.', '2-1':'Condensation: cooling water vapor changes it into liquid droplets.', '1-0':'Freezing: removing enough heat changes liquid water into ice.'};
    app.querySelectorAll('[data-heat]').forEach(button => button.addEventListener('click', () => {
      const next = Math.max(0, Math.min(2, state + (button.dataset.heat === 'warm' ? 1 : -1)));
      find('[data-transition]').textContent = next === state ? (state === 2 ? 'It is already a gas. Try removing heat to cause condensation.' : 'It is already solid ice. Try adding heat to cause melting.') : transitions[state + '-' + next];
      state = next;
      const diagram = find('.particle-display');
      diagram.dataset.state = phases[state];
      diagram.setAttribute('aria-label', 'Conceptual particle arrangement: ' + labels[state]);
      find('[data-state-label]').textContent = labels[state];
      find('[data-state-description]').textContent = descriptions[state];
      app.querySelectorAll('[data-phase]').forEach(phase => phase.classList.toggle('current', phase.dataset.phase === phases[state]));
    }));
  }

  if (activity.kind === 'fractions') {
    let shaded = new Set();
    const gcd = (a, b) => b ? gcd(b, a % b) : a;
    const draw = () => {
      const denominator = Number(find('[data-denominator]').value);
      const container = find('[data-fraction-parts]');
      container.replaceChildren();
      container.dataset.parts = String(denominator);
      for (let i = 0; i < denominator; i++) {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = String(i + 1);
        button.setAttribute('aria-label', 'Part ' + (i + 1) + ' of ' + denominator);
        button.setAttribute('aria-pressed', String(shaded.has(i)));
        button.addEventListener('click', () => { shaded.has(i) ? shaded.delete(i) : shaded.add(i); draw(); container.children[i].focus(); });
        container.append(button);
      }
      const numerator = shaded.size;
      find('[data-fraction-label]').textContent = numerator + '/' + denominator;
      const divisor = gcd(numerator, denominator);
      find('[data-fraction-description]').textContent = numerator === 0 ? 'No parts shaded yet.' : numerator === denominator ? 'One whole is shaded.' : numerator * 2 === denominator ? 'Exactly one half! ' + numerator + '/' + denominator + ' = 1/2.' : numerator + ' of ' + denominator + ' equal parts are shaded.' + (divisor > 1 ? ' This is also ' + numerator / divisor + '/' + denominator / divisor + '.' : '');
    };
    find('[data-denominator]').addEventListener('change', () => { shaded = new Set(); draw(); });
    find('[data-clear-fraction]').addEventListener('click', () => { shaded.clear(); draw(); });
    draw();
  }

  if (activity.kind === 'map') {
    const names = {door:'Doorway', garden:'Garden', bridge:'Bridge', reading:'Reading area'};
    const descriptions = {
      door: 'The doorway is the starting point. A map symbol lets us refer to it without drawing every detail of the building.',
      garden: 'The garden is north of the doorway. The north arrow gives the map a shared direction.',
      bridge: 'The bridge crosses the stream. A line or symbol can show a feature that changes how we travel.',
      reading: 'The star marks the reading area. The key explains what that star means.'
    };
    const places = [...app.querySelectorAll('[data-map-point]')];
    const selectPlace = name => {
      places.forEach(place => place.classList.toggle('selected', place.dataset.mapPoint === name));
      app.querySelectorAll('[data-map-point-button]').forEach(button => { const active = button.dataset.mapPointButton === name; button.classList.toggle('active', active); button.setAttribute('aria-pressed', String(active)); });
      find('[data-map-heading]').textContent = names[name];
      find('[data-map-description]').textContent = descriptions[name];
    };
    places.forEach(place => { place.addEventListener('click', () => selectPlace(place.dataset.mapPoint)); place.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); selectPlace(place.dataset.mapPoint); } }); });
    app.querySelectorAll('[data-map-point-button]').forEach(button => button.addEventListener('click', () => selectPlace(button.dataset.mapPointButton)));
    app.querySelectorAll('[data-map-layer]').forEach(button => button.addEventListener('click', () => {
      const layer = button.dataset.mapLayer; const enabled = button.getAttribute('aria-pressed') !== 'true'; button.setAttribute('aria-pressed', String(enabled)); button.classList.toggle('active', enabled);
      if (layer === 'grid') find('[data-map-grid]').classList.toggle('visible', enabled);
      if (layer === 'route') find('[data-map-route]').classList.toggle('visible', enabled);
      if (layer === 'grid') find('[data-map-legend]').hidden = !enabled;
      find('[data-map-feedback]').textContent = layer === 'route' ? (enabled ? 'The highlighted route follows the road from the doorway to the reading area.' : 'Route hidden. Try tracing it again.') : (enabled ? 'The grid gives a rough way to compare positions. It is not a scale.' : 'Grid hidden.');
    }));
    find('[data-map-answer]').addEventListener('change', event => { find('[data-map-feedback]').textContent = event.target.value === '3' ? 'Exactly. The example route crosses three grid intervals. A real scale would tell you how far those intervals are in metres.' : event.target.value ? 'Look at the route and count the grid intervals from the doorway to the reading area. Try again.' : ''; });
    selectPlace('reading');
  }

  let index = 0;
  let answered = false;
  let firstTry = 0;
  let attempts = 0;
  const form = find('[data-quiz-form]');
  const renderQuestion = () => {
    answered = false;
    attempts = 0;
    const q = activity.questions[index];
    find('[data-question-count]').textContent = 'Question ' + (index + 1) + ' of ' + activity.questions.length;
    find('[data-question-heading]').textContent = q.prompt;
    find('[data-quiz-choices]').replaceChildren();
    q.choices.forEach((text, choiceIndex) => {
      const label = document.createElement('label'); label.className = 'quiz-choice';
      const radio = document.createElement('input'); radio.type = 'radio'; radio.name = 'answer'; radio.value = String(choiceIndex); radio.required = true;
      const caption = document.createElement('span'); caption.textContent = text;
      label.append(radio, caption); find('[data-quiz-choices]').append(label);
    });
    ['[data-answer-feedback]', '[data-hint-box]', '[data-next-question]', '[data-complete]'].forEach(selector => { find(selector).hidden = true; });
    find('[data-check-answer]').disabled = false;
    find('[data-check-answer]').textContent = 'Check my answer';
    find('[data-hint]').disabled = false;
    form.hidden = false;
    find('[data-question-heading]').hidden = false;
    find('.question-counter').hidden = false;
  };
  form.addEventListener('submit', event => {
    event.preventDefault();
    const selected = form.querySelector('input[name="answer"]:checked');
    if (!selected || answered) return;
    const q = activity.questions[index];
    attempts++;
    const correct = Number(selected.value) === q.answer;
    const feedback = find('[data-answer-feedback]');
    feedback.hidden = false;
    feedback.classList.toggle('is-correct', correct);
    feedback.textContent = correct ? 'You’ve got it. ' + q.explanation : 'Not quite yet. ' + q.hint + ' Choose another answer and try again.';
    if (correct) {
      answered = true;
      if (attempts === 1) firstTry++;
      find('[data-progress]').textContent = (index + 1) + '/' + activity.questions.length;
      form.querySelectorAll('input').forEach(input => { input.disabled = true; });
      find('[data-check-answer]').disabled = true;
      find('[data-hint]').disabled = true;
      find('[data-next-question]').hidden = false;
      find('[data-next-question]').textContent = index === activity.questions.length - 1 ? 'Review my practice →' : 'Next question →';
    } else { find('[data-check-answer]').textContent = 'Try this answer'; }
    find('[data-check-answer]').removeAttribute('aria-busy');
  });
  find('[data-hint]').addEventListener('click', () => { find('[data-hint-box]').hidden = false; find('[data-hint-box]').textContent = activity.questions[index].hint; });
  find('[data-next-question]').addEventListener('click', () => {
    if (!answered) return;
    if (index < activity.questions.length - 1) { index++; renderQuestion(); find('[data-question-heading]').focus(); return; }
    form.hidden = true;
    ['[data-next-question]', '[data-answer-feedback]', '[data-hint-box]', '[data-question-heading]', '.question-counter'].forEach(selector => { find(selector).hidden = true; });
    find('[data-complete]').hidden = false;
    find('[data-review-summary]').textContent = firstTry + ' of ' + activity.questions.length + ' answered correctly on the first try. You reached every correct answer, including any retries.';
  });
  find('[data-restart]').addEventListener('click', () => { index = 0; firstTry = 0; find('[data-progress]').textContent = '0/' + activity.questions.length; renderQuestion(); find('[data-question-heading]').focus(); });
  renderQuestion();
});
