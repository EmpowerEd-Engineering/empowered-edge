'use strict';
(() => {
  const app = document.querySelector('[data-lesson-id]');
  if (!app) return;
  const lesson = JSON.parse(app.dataset.lesson);
  const scenes = [...app.querySelectorAll('[data-scene]')];
  const find = selector => app.querySelector(selector);
  const safeKey = 'empowered.course.v1.' + app.dataset.device + '.' + app.dataset.courseId;
  let scene = 0;
  let prediction = '';
  let explored = false;
  let transfer = '';
  const gates = [false, false, true, false, false, false];
  const show = index => {
    scene = Math.max(0, Math.min(scenes.length - 1, index));
    scenes.forEach((item, i) => item.classList.toggle('is-current', i === scene));
    find('[data-scene-count]').textContent = String(scene + 1).padStart(2,'0');
    find('[data-nav-index]').textContent = String(scene + 1);
    find('[data-prev]').disabled = scene === 0;
    find('[data-next]').disabled = !gates[scene] || scene === scenes.length - 1;
    if (scene === scenes.length - 1) find('[data-next]').textContent = 'Finish →';
    window.scrollTo({top: app.offsetTop - 24, behavior:'smooth'});
  };
  const mark = index => { gates[index] = true; find('[data-next]').disabled = false; };
  find('[data-prev]').addEventListener('click', () => show(scene - 1));
  find('[data-next]').addEventListener('click', () => { if (gates[scene]) show(scene + 1); });
  app.querySelectorAll('[data-prediction-choice]').forEach(button => button.addEventListener('click', () => {
    prediction = button.dataset.predictionChoice;
    app.querySelectorAll('[data-prediction-choice]').forEach(choice => choice.classList.toggle('selected', choice === button));
    const feedback = find('[data-prediction-feedback]');
    feedback.textContent = prediction === 'same' ? 'That is the key idea. Let’s test it by measuring the voltage between the feet.' : prediction === 'height' ? 'Height above the ground is not the important comparison. Let’s measure the voltage across the bird.' : 'Feathers are not the condition we are testing. Let’s compare the electrical potential at each foot.';
    feedback.className = 'scene-feedback ' + (prediction === 'same' ? 'is-correct' : 'is-guidance');
    mark(0);
  }));
  const setVoltage = value => {
    const number = Number(value);
    find('[data-voltage]').textContent = String(number);
    find('[data-slider-value]').textContent = number + ' V';
    find('[data-probe-b]').setAttribute('cx', String(565 - Math.min(number, 12) * 5));
    find('[data-voltage-status]').textContent = number === 0 ? 'same potential · safe in this model' : 'different potential · a push exists across the bird';
    find('[data-explore-feedback]').textContent = number === 0 ? 'At 0 V, this model shows no push across the bird.' : 'Now there is a ' + number + ' V difference between the points. A potential difference can drive current through the bird’s body.';
    find('[data-explore-feedback]').className = 'scene-feedback ' + (number === 0 ? 'is-guidance' : 'is-correct');
    explored = true; mark(1);
  };
  find('[data-voltage-slider]').addEventListener('input', event => setVoltage(event.target.value));
  app.querySelectorAll('[data-bird-position]').forEach(button => button.addEventListener('click', () => {
    app.querySelectorAll('[data-bird-position]').forEach(item => item.classList.toggle('active', item === button));
    const value = button.dataset.birdPosition === 'same' ? 0 : 6;
    find('[data-voltage-slider]').value = String(value); setVoltage(value);
  }));
  find('[data-concept-check]').addEventListener('click', () => {
    find('[data-concept-check]').textContent = 'You have the model →';
    find('[data-concept-check]').classList.add('active');
    mark(3);
  });
  app.querySelectorAll('[data-transfer]').forEach(button => button.addEventListener('click', () => {
    transfer = button.dataset.transfer;
    app.querySelectorAll('[data-transfer]').forEach(item => item.classList.toggle('selected', item === button));
    const feedback = find('[data-transfer-feedback]');
    feedback.textContent = transfer === 'gap' ? 'Yes. Two different potentials create a voltage difference across the squirrel in this model.' : 'A squirrel on one conductor has little voltage across its body in this model. Compare two different potentials.';
    feedback.className = 'scene-feedback ' + (transfer === 'gap' ? 'is-correct' : 'is-guidance');
    if (transfer === 'gap') mark(4);
  }));
  find('[data-finish]').addEventListener('click', () => {
    const text = find('[data-reflection]').value.trim().toLowerCase();
    const hasDifference = text.includes('difference') || text.includes('voltage');
    const hasBody = text.includes('body') || text.includes('feet');
    const feedback = find('[data-reflection-feedback]');
    if (text.length < 20 || !hasDifference || !hasBody) {
      feedback.textContent = 'Add one sentence explaining the difference across the bird’s body and try again. Use the words “voltage difference,” “feet,” or “body” if they help.';
      feedback.className = 'reflection-feedback is-guidance'; return;
    }
    feedback.textContent = 'That explanation connects the observation to the concept.';
    feedback.className = 'reflection-feedback is-correct';
    try {
      const done = JSON.parse(localStorage.getItem(safeKey) || '[]');
      if (!done.includes('voltage')) { done.push('voltage'); localStorage.setItem(safeKey, JSON.stringify(done)); }
    } catch (_) { /* Completion still works when storage is unavailable. */ }
    find('[data-complete-message]').textContent = 'You used a prediction, a measurement, and a transfer example to explain potential difference. The next concept is current: what flows when a path is closed?';
    find('[data-complete]').hidden = false;
    app.querySelector('.lesson-nav').hidden = true;
    scenes.forEach(item => item.classList.remove('is-current'));
  });
  show(0);
})();
