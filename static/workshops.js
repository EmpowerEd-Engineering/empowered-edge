'use strict';
(() => {
  const hub = document.querySelector('.learning-hub');
  const keyFor = (device, slug, lang) => 'empowered.workshop.v1.' + device + '.' + slug + '.' + lang;
  if (hub) {
    hub.querySelectorAll('[data-saved-workshop]').forEach(label => {
      try {
        if (['en', 'ar'].some(lang => localStorage.getItem(keyFor(hub.dataset.device, label.dataset.savedWorkshop, lang)))) label.textContent = 'Continue →';
      } catch (_) { /* Browsing still works when storage is unavailable. */ }
    });
  }
  const app = document.querySelector('[data-workshop]');
  if (!app) return;
  const w = JSON.parse(app.dataset.workshop);
  const ar = app.dataset.language === 'ar';
  const find = selector => app.querySelector(selector);
  const fields = [...app.querySelectorAll('[data-project-field]')];
  const storageKey = keyFor(app.dataset.device, w.slug, app.dataset.language);
  let commands = [];
  let answers = [];
  let running = 0;
  const feedback = message => { if (find('[data-tool-feedback]')) find('[data-tool-feedback]').textContent = message; };
  const saveFeedback = message => { find('[data-save-feedback]').textContent = message; };
  const snapshot = () => ({version:1, workshop:w.slug, language:app.dataset.language, fields:Object.fromEntries(fields.map(field => [field.dataset.projectField, field.value])), commands, answers});
  const valid = data => {
    if (!data || data.version !== 1 || data.workshop !== w.slug || data.language !== app.dataset.language || typeof data.fields !== 'object' || data.fields === null) return false;
    if (!fields.every(field => typeof data.fields[field.dataset.projectField] === 'string' && data.fields[field.dataset.projectField].length <= (w.kind === 'web' ? 15000 : 1200))) return false;
    if (!Array.isArray(data.commands) || data.commands.length > 40 || !data.commands.every(c => ['Up','Right','Down','Left'].includes(c))) return false;
    if (!Array.isArray(data.answers) || data.answers.length > (w.questions || []).length || !data.answers.every((a,i) => a === null || (Number.isInteger(a) && a >= 0 && a < w.questions[i].choices.length))) return false;
    return true;
  };
  const download = (body, filename, type) => {
    const url = URL.createObjectURL(new Blob([body], {type}));
    const a = document.createElement('a'); a.href = url; a.download = filename;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  // Build a small HTML teaching subset with DOM methods, never execute learner code.
  const renderWeb = () => {
    const preview = find('[data-web-preview]');
    preview.replaceChildren();
    const allowed = new Set(['h1','h2','h3','p','ul','ol','li','strong','em','br']);
    const stack = [preview];
    const parts = find('[data-project-field="code"]').value.match(/<[^>]*>|[^<]+|</g) || [];
    let unrecognized = 0;
    const decode = text => text.replace(/&(lt|gt|amp|quot|#39);/g, (_, name) => ({lt:'<',gt:'>',amp:'&',quot:'"', '#39':"'"}[name]));
    for (const part of parts) {
      const tag = part.match(/^<(\/?)([a-z][a-z0-9]*)\s*(\/?)>$/i);
      if (tag && allowed.has(tag[2].toLowerCase())) {
        const name = tag[2].toLowerCase();
        if (tag[1]) {
          if (stack.length > 1 && stack[stack.length - 1].tagName.toLowerCase() === name) stack.pop();
          else unrecognized++;
        } else {
          const node = document.createElement(name); stack[stack.length - 1].append(node);
          if (name !== 'br' && !tag[3]) stack.push(node);
        }
      } else {
        if (part.startsWith('<')) unrecognized++;
        stack[stack.length - 1].append(document.createTextNode(decode(part)));
      }
    }
    const complete = preview.querySelector('h1')?.textContent.trim() && preview.querySelector('p')?.textContent.trim() && [...preview.querySelectorAll('li')].filter(li => li.textContent.trim()).length >= 2;
    feedback((complete ? 'Structure check passed: a heading, a paragraph, and at least two list items. Read it aloud to check whether it teaches your idea clearly.' : 'Next: include a main heading, a paragraph, and at least two list items with your own text.') + (unrecognized || stack.length > 1 ? ' Check your opening and closing tags. Unsupported tags and attributes are not rendered.' : ''));
  };
  if (w.kind === 'web') {
    find('[data-render-web]').addEventListener('click', renderWeb);
    find('[data-export-web]').addEventListener('click', () => {
      renderWeb();
      download('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>My EmpowerEd project</title><body>' + find('[data-web-preview]').innerHTML + '</body></html>', 'EmpowerEd-my-webpage.html', 'text/html;charset=utf-8');
      saveFeedback('Webpage downloaded. Keep the project JSON too if you want to reopen your source in this studio.');
    });
  }
  const renderStory = () => {
    const preview = find('[data-story-preview]'); preview.replaceChildren();
    fields.forEach((field, index) => {
      const card = document.createElement('section');
      const heading = document.createElement('h3'); heading.textContent = w.fields[index];
      const body = document.createElement('p'); body.textContent = field.value.trim() || (ar ? 'أضف فكرتك هنا.' : 'Your idea goes here.');
      card.append(heading,body); preview.append(card);
    });
    feedback(fields.every(f => f.value.trim()) ? (ar ? 'خطتك جاهزة للمراجعة. اقرأها وجرّب الخطوة الأولى.' : 'Every section has a draft. Read it through and use the guide to review its clarity.') : (ar ? 'أكمل الأجزاء الفارغة ثم راجع خطتك.' : 'Fill each section, then preview again. A few clear sentences are enough to begin.'));
  };
  if (w.kind === 'story' || w.kind === 'plan') find('[data-preview-story]').addEventListener('click', renderStory);
  if (w.kind === 'story' || w.kind === 'plan') find('[data-export-story]').addEventListener('click', () => {
    renderStory();
    const doc = document.createElement('html'); doc.lang = ar ? 'ar' : 'en'; doc.dir = ar ? 'rtl' : 'ltr';
    const head = document.createElement('head');
    const meta = document.createElement('meta'); meta.setAttribute('charset','utf-8');
    const title = document.createElement('title'); title.textContent = w.title;
    const style = document.createElement('style'); style.textContent = 'body{max-width:800px;margin:40px auto;padding:24px;font-family:system-ui,sans-serif;line-height:1.7;color:#182740}h1,h3{color:#2c8bf6}section{border:1px solid #dce5f3;padding:20px;margin:20px 0;border-radius:12px;break-inside:avoid}p{white-space:pre-wrap;overflow-wrap:anywhere}';
    head.append(meta,title,style);
    const body = document.createElement('body'); const heading = document.createElement('h1'); heading.textContent = w.title;
    const credit = document.createElement('p'); credit.textContent = ar ? 'مشروعي — EmpowerEd Edge' : 'My project — EmpowerEd Edge';
    body.append(heading,credit,find('[data-story-preview]').cloneNode(true)); doc.append(head,body);
    download('<!doctype html>' + doc.outerHTML,'EmpowerEd-' + w.slug + '.html','text/html;charset=utf-8');
    saveFeedback(ar ? 'تم تنزيل نسخة للقراءة والطباعة.' : 'Readable copy downloaded. Open it in a browser to read or print it.');
  });

  const renderBudget = () => {
    if (!fields.every(f => f.value.trim() && f.checkValidity() && Number.isFinite(Number(f.value)))) {
      find('[data-budget-result]').textContent = 'Enter a valid amount from 0 to 10,000 in each box, using at most two decimal places.';
      feedback(''); return;
    }
    const values = fields.map(f => Math.round(Number(f.value) * 100));
    const remaining = values[0] - values[1] - values[2] - values[3];
    find('[data-budget-result]').textContent = (remaining < 0 ? 'Over budget by ' : 'Remaining: ') + (Math.abs(remaining) / 100).toFixed(2) + ' units';
    feedback(values[0] !== 2000 ? 'For the challenge, put the total back to 20. You can also experiment with a different budget.' : remaining >= 300 ? 'The plan fits, with at least 3 units remaining. Explain which choices made this possible.' : 'Try reducing one or more costs until at least 3 units remain.');
  };
  if (w.kind === 'budget') fields.forEach(f => f.addEventListener('input', renderBudget));

  const blocked = new Set(['1,1','3,1','2,3']);
  const drawGrid = (x=0,y=0) => {
    const grid = find('[data-route-grid]'); grid.replaceChildren();
    for (let row=0;row<5;row++) for (let column=0;column<5;column++) {
      const square = document.createElement('span');
      const position = column + ',' + row;
      square.className = blocked.has(position) ? 'blocked' : '';
      square.textContent = column === x && row === y ? '●' : blocked.has(position) ? '×' : column === 4 && row === 4 ? '★' : '';
      if (column === x && row === y) square.classList.add('explorer');
      square.setAttribute('aria-hidden','true'); grid.append(square);
    }
    grid.setAttribute('aria-label', 'Five by five grid. Explorer at row ' + (y+1) + ', column ' + (x+1) + '. Goal at row 5, column 5. Blocked squares: row 2 column 2, row 2 column 4, row 4 column 3.');
    find('[data-route-program]').textContent = commands.length ? commands.map((c,i) => (i+1) + '. ' + c).join(' → ') : 'No commands yet.';
  };
  const setRunning = value => app.querySelectorAll('[data-direction],[data-run-route],[data-undo-route],[data-reset-route]').forEach(b => { b.disabled = value; });
  if (w.kind === 'robot') {
    app.querySelectorAll('[data-direction]').forEach(button => button.addEventListener('click', () => {
      if (commands.length >= 40) { feedback('This challenge allows up to 40 moves. Undo a move to change your program.'); return; }
      commands.push(button.dataset.direction); drawGrid(); feedback('Added ' + button.dataset.direction + '. Run your program when you are ready.');
    }));
    find('[data-undo-route]').addEventListener('click', () => { commands.pop(); drawGrid(); feedback('Last command removed.'); });
    find('[data-reset-route]').addEventListener('click', () => { commands = []; drawGrid(); feedback('Ready for a new route.'); });
    find('[data-run-route]').addEventListener('click', () => {
      if (!commands.length) { feedback('Add a direction first.'); return; }
      const token = ++running; let x=0,y=0,step=0; setRunning(true); drawGrid();
      const tick = () => {
        if (token !== running) return;
        if (step === commands.length) {
          feedback(x === 4 && y === 4 ? 'You reached the goal in ' + step + ' moves! Review your sequence: which commands could be repeated in a loop?' : 'Program finished at row ' + (y+1) + ', column ' + (x+1) + '. Add or change commands to reach the star.');
          setRunning(false); return;
        }
        const direction = commands[step++];
        const change = {Up:[0,-1],Right:[1,0],Down:[0,1],Left:[-1,0]}[direction];
        const nx=x+change[0],ny=y+change[1];
        if (nx<0 || nx>4 || ny<0 || ny>4 || blocked.has(nx+','+ny)) {
          feedback('Step ' + step + ' (' + direction + ') hits ' + (nx<0 || nx>4 || ny<0 || ny>4 ? 'the edge' : 'a blocked square') + '. Use Undo or clear the sequence, then try a new route.');
          setRunning(false); return;
        }
        x=nx;y=ny;drawGrid(x,y); feedback('Step ' + step + ': ' + direction + '. Row ' + (y+1) + ', column ' + (x+1) + '.');
        setTimeout(tick,250);
      };
      tick();
    });
  }
  const renderDecisions = () => {
    const quiz = find('[data-decision-quiz]'); quiz.replaceChildren();
    w.questions.forEach((q,index) => {
      const section = document.createElement('fieldset'); section.className = 'decision-question';
      const legend = document.createElement('legend'); legend.textContent = (index+1) + '. ' + q.prompt; section.append(legend);
      q.choices.forEach((choice,c) => {
        const label = document.createElement('label'); const input = document.createElement('input');
        input.type='radio'; input.name='decision-' + index; input.value=String(c); input.checked=answers[index]===c; input.disabled=answers[index]===q.answer;
        input.addEventListener('change', () => {
          answers[index]=c; renderDecisions();
          const target = c === q.answer ? quiz.querySelector('input[name="decision-' + (index+1) + '"]:not(:disabled)') || find('[data-retry-decisions]') : quiz.querySelector('input[name="decision-' + index + '"][value="' + c + '"]');
          target?.focus();
        });
        const caption = document.createElement('span'); caption.textContent=choice; label.append(input,caption); section.append(label);
      });
      if (Number.isInteger(answers[index])) {
        const message=document.createElement('p'); message.className=answers[index]===q.answer ? 'decision-correct' : 'decision-retry'; message.setAttribute('role','status');
        message.textContent=(answers[index]===q.answer ? (ar ? 'أحسنت. ' : 'Good reasoning. ') : (ar ? 'فكّر مرة أخرى. ' : 'Think again. ')) + q.explanation;
        section.append(message);
      }
      quiz.append(section);
    });
    const count=w.questions.filter((q,i)=>answers[i]===q.answer).length;
    feedback(ar ? 'الإجابات الصحيحة: ' + count + ' / ' + w.questions.length : count + ' / ' + w.questions.length + ' decisions worked through.' + (count===w.questions.length ? ' Now explain one choice in your own words.' : ' You can try each decision again.'));
  };
  if (w.kind === 'decisions') find('[data-retry-decisions]').addEventListener('click',()=>{answers=[];renderDecisions();});

  const refresh = () => {
    if(w.kind==='web') renderWeb();
    if(w.kind==='story'||w.kind==='plan') renderStory();
    if(w.kind==='budget') renderBudget();
    if(w.kind==='robot') {running++;setRunning(false);drawGrid();}
    if(w.kind==='decisions') renderDecisions();
  };
  const restore = data => {
    fields.forEach(f => {f.value=data.fields[f.dataset.projectField];});
    commands=[...data.commands];answers=[...data.answers];refresh();
  };
  refresh();
  try {
    const saved=localStorage.getItem(storageKey);
    if(saved) {
      const data=JSON.parse(saved);
      if(valid(data)) {restore(data);saveFeedback(ar ? 'تم فتح عملك المحفوظ.' : 'Your saved work is open. Save again after making changes.');}
      else saveFeedback('This saved project could not be opened. You can start a new draft.');
    }
  } catch (_) { saveFeedback(ar ? 'الحفظ غير متاح. يمكنك تنزيل عملك.' : 'Browser saving is unavailable. You can still download your work.'); }
  find('[data-save-project]').addEventListener('click', () => {
    try {localStorage.setItem(storageKey,JSON.stringify(snapshot()));saveFeedback(ar ? 'تم الحفظ في هذا المتصفّح.' : 'Saved on this browser. You can close the page and come back.');}
    catch (_) {saveFeedback(ar ? 'تعذّر الحفظ. نزّل عملك بدلاً من ذلك.' : 'Could not save here. Download your work instead.');}
  });
  find('[data-export-project]').addEventListener('click', () => {
    download(JSON.stringify(snapshot(),null,2),'EmpowerEd-' + w.slug + '-' + app.dataset.language + '.json','application/json');
    saveFeedback(ar ? 'تم تنزيل ملف العمل.' : 'Project file downloaded. Use “Open a previous project file” in this workshop to continue on another browser.');
  });
  find('[data-clear-project]').addEventListener('click', () => {
    try {localStorage.removeItem(storageKey);saveFeedback(ar ? 'حُذفت النسخة المحفوظة. تبقى المسوّدة الحالية مفتوحة.' : 'Saved copy cleared. The current draft is still open; leave this page to end the session.');}
    catch (_) {saveFeedback('Could not access browser storage.');}
  });
  find('[data-import-project]').addEventListener('change', async event => {
    const file=event.target.files[0]; if(!file) return;
    try {
      if(file.size>100000) throw new Error();
      const data=JSON.parse(await file.text()); if(!valid(data)) throw new Error();
      restore(data);saveFeedback(ar ? 'تم فتح الملف. اضغط حفظ للاحتفاظ به هنا.' : 'Project opened. Save it if you want to keep it on this browser.');
    } catch (_) {saveFeedback(ar ? 'اختر ملف عمل صالحاً لهذا الدرس وهذه اللغة.' : 'Choose a valid EmpowerEd project file for this workshop and language (under 100 KB).');}
    event.target.value='';
  });
})();
