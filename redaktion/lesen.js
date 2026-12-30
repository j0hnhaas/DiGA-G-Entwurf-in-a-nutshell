(() => {
  'use strict';
  const one = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const byID = id => document.getElementById(id);
  const make = (name, value) => {
    const node = document.createElement(name);
    if (value !== undefined) node.textContent = value;
    return node;
  };
  const makeLink = (id, value) => {
    const a = make('a',value);
    a.href = '#' + id;
    return a;
  };

  const mobile = byID('mobile'), menu = one('.menubtn');
  mobile.append(one('aside .contents').cloneNode(true),one('aside .support').cloneNode(true));
  for (const button of all('.tools button')) mobile.append(button.cloneNode(true));
  function setMenu(show) {
    mobile.hidden = !show;
    menu.setAttribute('aria-expanded', String(show));
    menu.textContent = show ? 'Schließen' : 'Inhalt';
  }
  menu.addEventListener('click', () => setMenu(mobile.hidden));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !mobile.hidden) {setMenu(false); menu.focus();}
  });
  document.addEventListener('focusin', e => {
    if (!mobile.hidden && !e.target.closest('header')) setMenu(false);
  });
  matchMedia('(max-width: 830px)').addEventListener('change', () => setMenu(false));

  for (const button of all('[data-toggle]')) {
    const parts = all('details', byID(button.dataset.toggle));
    const label = button.textContent;
    const everyOpen = () => parts.every(part => part.open);
    const refresh = () => {
      button.textContent = everyOpen() ? label.replace('öffnen','schließen') : label;
    };
    button.addEventListener('click', () => {
      const open = !everyOpen();
      for (const part of parts) part.open = open;
      refresh();
    });
    for (const part of parts) part.addEventListener('toggle', refresh);
  }
  for (const part of all('#entwurf details, #verfahren details')) {
    const a = makeLink(part.id, 'Direktlink');
    a.className = 'perma';
    one('div', part).append(a);
  }

  let selected = 'Alle';
  function filter(kind) {
    selected = kind;
    for (const b of all('[data-kind]')) b.setAttribute('aria-pressed',String(b.dataset.kind === kind));
    for (const row of all('.law')) row.hidden = kind !== 'Alle' && row.dataset.type !== kind;
    for (const group of all('.lawgroup')) group.hidden = !one('.law:not([hidden])',group);
    const n = all('.law:not([hidden])').length;
    byID('treffer').textContent = n + (n === 1 ? ' Bezug' : ' Bezüge');
  }
  for (const b of all('[data-kind]')) b.addEventListener('click', () => filter(b.dataset.kind));

  const dialog = one('dialog'), panel = byID('panel');
  const normal = s => s.toLocaleLowerCase('de-AT').normalize('NFD').replace(/\p{M}/gu,'')
    .replace(/\u00ad/g,'').replace(/ß/g,'ss').replace(/§\s*/g,'§').trim().replace(/\s+/g,' ');
  const articles = all('#kurz,.part,article details[id],.law,.legal[data-page]').map(node => {
    const label = one('h2,summary,h3,th a',node).textContent.trim();
    const chapter = node.closest('.chapter');
    const section = node.closest('.group,.lawgroup');
    const group = section ? one('h3',section).textContent : '';
    const prefix = chapter && chapter.id !== node.id ? one('h2',chapter).textContent.slice(0,2)+' · ' : '';
    const body = node.cloneNode(true);
    for (const el of all('sup,.perma',body)) el.remove();
    return {id:node.id,page:node.dataset.page,label:prefix+label,content:normal(group+' '+body.textContent)};
  });
  function search() {
    const input = make('input'), list = make('ul'), info = make('p');
    input.type = 'search';
    input.setAttribute('aria-label','In der Lesefassung suchen');
    input.placeholder = 'Suchbegriff oder Paragraph';
    input.autocomplete = 'off';
    info.className = 'note';
    info.setAttribute('role','status');
    function update() {
      const query = normal(input.value);
      list.replaceChildren();
      if (!query) {
        info.textContent = 'Auch geschlossene Abschnitte werden durchsucht. Mögliche Suchbegriffe sind „Kosten“, „Psychologie“ oder „§ 5“.';
        return;
      }
      const words = query.split(' ');
      const hits = articles.filter(a => words.every(w => a.content.includes(w)));
      info.textContent = hits.length === 0 ? 'Keine Treffer. Versuche einen kürzeren Suchbegriff.' : hits.length + ' Treffer';
      for (const hit of hits) {
        const li = make('li');
        const link = makeLink(hit.id,hit.label);
        if (hit.page) link.href = hit.page;
        li.append(link);
        list.append(li);
      }
    }
    input.addEventListener('input',update);
    update();
    panel.append(input,info,list);
  }
  function show(title, source) {
    panel.replaceChildren();
    byID('modal-heading').textContent = title;
    if (source) {
      for (const block of all(':scope > :not(.back)',source)) panel.append(block.cloneNode(true));
      const info = make('div');
      info.className = 'info';
      info.append(makeLink(source.id,'Zur Fußnote im Verzeichnis'));
      panel.append(info);
    } else if (title === 'Suche') search();
    else if (title === 'Arbeitsbereich') panel.append(make('p','Der Arbeitsbereich ist noch nicht freigeschaltet.'));
    else panel.append(one(title === 'Glossar' ? '#glossar > div' : '#quellen > div').cloneNode(true));
    dialog.showModal();
    dialog.scrollTop = 0;
    one('input',panel)?.focus();
  }
  dialog.addEventListener('click', e => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {if (!dialog.open) panel.replaceChildren();});

  const nav = all('.contents a'), sections = all('.chapter,.utility,.notes');
  let active;
  function highlight() {
    const current = sections.filter(s => s.getBoundingClientRect().top <= 148).pop() || sections[0];
    if (current === active) return;
    active = current;
    for (const a of nav) {
      if (a.hash === '#'+current.id) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
  }
  function reveal(hash) {
    const target = byID(hash.slice(1));
    if (!target) return;
    if (target.closest('.law[hidden]')) filter('Alle');
    const details = target.closest('details');
    if (details) details.open = true;
    requestAnimationFrame(() => {
      target.scrollIntoView({block:'start'});
      if (!target.matches('a,button,input,summary')) target.setAttribute('tabindex','-1');
      target.focus({preventScroll:true});
      highlight();
    });
  }
  document.addEventListener('click', e => {
    if (e.target === menu) return;
    if (!mobile.hidden) {
      setMenu(false);
      if (mobile.contains(e.target)) menu.focus({preventScroll:true});
    }
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.defaultPrevented) return;
    const tool = e.target.closest('[data-dialog]');
    if (tool) {show(tool.dataset.dialog); return;}
    const link = e.target.closest('a[href^="#"]');
    if (!link) return;
    if (link.dataset.note && dialog.showModal) {
      e.preventDefault();
      show('Fußnote '+link.dataset.note, byID('fn-'+link.dataset.note));
      return;
    }
    if (dialog.open) {e.preventDefault();dialog.close();location.hash = link.hash;}
    if (location.hash === link.hash) reveal(link.hash);
  });
  window.addEventListener('hashchange', () => reveal(location.hash));
  window.addEventListener('scroll',highlight,{passive:true});
  window.addEventListener('resize',highlight);
  if (location.hash) reveal(location.hash);
  highlight();
  let restore;
  window.addEventListener('beforeprint', () => {
    if (restore) return;
    const closed = all('article details:not([open])'), kind = selected;
    for (const part of closed) part.open = true;
    filter('Alle');
    restore = () => {for (const part of closed) part.open = false;filter(kind);};
  });
  window.addEventListener('afterprint', () => {restore?.();restore = undefined;});
})();
