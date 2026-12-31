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

  const mobile = byID('mobile'), menu = one('.menubtn'), where = one('.where');
  const page = one('link[rel=canonical]').href, title = one('h1').textContent;
  const chapters = all('.chapter');
  for (const chapter of chapters) {
    const parts = all('.part,.group,.lawgroup,.disclose details[id]:not(.qa),.route details',chapter);
    if (parts.length < 2) continue;
    const list = make('div');
    list.className = 'sub';
    list.id = chapter.id + '-unterpunkte';
    list.hidden = true;
    list.append(...parts.map(part => makeLink(part.id,(one('h3',part) || one('summary b',part) || one('summary',part)).textContent)));
    one('.contents a[href="#'+chapter.id+'"]').after(list);
  }
  mobile.append(one('aside .contents').cloneNode(true),one('aside .support').cloneNode(true));
  for (const list of all('.sub',mobile)) list.removeAttribute('id');
  for (const button of all('.tools button:not([data-dialog=Suche])')) mobile.append(button.cloneNode(true));
  function setMenu(show) {
    mobile.hidden = !show;
    for (const button of [menu,where]) button.setAttribute('aria-expanded', String(show));
    menu.textContent = show ? 'Schließen' : 'Menü';
  }
  for (const button of [menu,where]) button.addEventListener('click', () => setMenu(mobile.hidden));

  // Resttage nach österreichischem Datum
  const today = new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Vienna',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
  const days = Math.round((Date.parse('2027-01-18') - Date.parse(today)) / 864e5);
  one('#rest strong').textContent = days < 0 ? 'Frist beendet' : days === 0 ? 'letzter Tag' : days === 1 ? 'noch 1 Tag' : 'noch '+days+' Tage';
  byID('rest').hidden = false;
  for (const block of all('[data-frist]')) block.hidden = (block.dataset.frist === 'beendet') !== (days < 0);

  // Einfache Links ohne Skripte der Netzwerke. LinkedIn und Facebook verwerfen
  // Sprungmarken, deshalb fehlen sie beim Teilen einzelner Fragen.
  function shareList(url, text, single) {
    const list = make('ul'), encoded = encodeURIComponent(url);
    list.className = 'share';
    const add = node => {const li = make('li'); li.append(node); list.append(li); return node;};
    const copy = add(make('button','Link kopieren'));
    copy.type = 'button';
    copy.setAttribute('aria-live','polite');
    copy.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(url);
        copy.textContent = 'Link kopiert';
        setTimeout(() => {copy.textContent = 'Link kopieren';},2500);
      } catch {
        const field = make('input');
        field.value = url;
        field.readOnly = true;
        field.setAttribute('aria-label','Link zum Kopieren');
        copy.replaceWith(field);
        field.select();
      }
    });
    if (navigator.share && matchMedia('(pointer:coarse)').matches) {
      const native = add(make('button','Mit einer App teilen'));
      native.type = 'button';
      native.addEventListener('click', () => navigator.share({title:text,url}).catch(() => {}));
    }
    const targets = [['WhatsApp','https://wa.me/?text='+encodeURIComponent(text+' '+url)]];
    if (!single) targets.unshift(['LinkedIn','https://www.linkedin.com/sharing/share-offsite/?url='+encoded]);
    if (!single) targets.push(['Facebook','https://www.facebook.com/sharer/sharer.php?u='+encoded]);
    for (const [name,href] of targets) {
      const a = add(make('a',name));
      a.href = href;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
    }
    add(make('a','E-Mail')).href = 'mailto:?subject='+encodeURIComponent(text)+'&body='+encodeURIComponent(url);
    return list;
  }
  const pop = byID('teilen'), shareButton = one('.tools [data-dialog=Teilen]');
  pop.append(shareList(page,title));
  function setShare(show) {
    pop.hidden = !show;
    shareButton.setAttribute('aria-expanded',String(show));
    if (show) one('button',pop)?.focus({preventScroll:true});
  }
  for (const question of all('.qa')) {
    const button = make('button','Frage teilen');
    button.type = 'button';
    button.className = 'perma';
    button.dataset.share = question.id;
    one('.perma',question).after(button);
  }
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') one('.tipp').hidden = true;
    if (e.key === 'Escape' && !pop.hidden) {setShare(false); shareButton.focus();}
    if (e.key === 'Escape' && !mobile.hidden) {setMenu(false); menu.focus();}
  });
  document.addEventListener('focusin', e => {
    if (!mobile.hidden && !e.target.closest('header')) setMenu(false);
    if (!pop.hidden && !pop.contains(e.target) && e.target !== shareButton) setShare(false);
  });
  matchMedia('(max-width: 830px)').addEventListener('change', () => {setMenu(false);setShare(false);});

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

  // Diagramm der Rechtsbezüge: Kategorie filtern, vollen Namen und Fundstelle einblenden
  for (const a of all('[data-filter]')) a.addEventListener('click', () => filter(a.dataset.filter));
  const chart = one('.bezuege'), tip = one('.tipp');
  for (const a of all('[data-voll]',chart)) {
    const describe = () => {
      if (!a.matches(':hover') && !a.matches(':focus-visible')) return;
      tip.replaceChildren(make('b',a.dataset.voll),make('span',a.dataset.stelle));
      tip.hidden = false;
      const box = chart.getBoundingClientRect(), r = a.getBoundingClientRect();
      tip.style.left = Math.max(0,Math.min(r.left - box.left,box.width - tip.offsetWidth)) + 'px';
      tip.style.top = r.bottom - box.top + 6 + 'px';
    };
    a.addEventListener('pointerenter', e => {if (e.pointerType === 'mouse') describe();});
    a.addEventListener('focus', describe);
    for (const type of ['pointerleave','blur','click']) a.addEventListener(type, () => {tip.hidden = true;});
  }

  const dialog = one('dialog'), panel = byID('panel');
  // Vereinfachter Text samt Position jedes Zeichens im Original, für die Markierung der Treffer
  const fold = raw => {
    let text = '';
    const map = [];
    for (let i = 0; i < raw.length; i++) {
      if (/\s/.test(raw[i]) && (!text || /[\s§]$/.test(text))) continue;
      for (const c of normal(raw[i]) || (/\s/.test(raw[i]) ? ' ' : '')) {text += c; map.push(i);}
    }
    return {text,map};
  };
  const normal = s => s.toLocaleLowerCase('de-AT').normalize('NFD').replace(/\p{M}/gu,'')
    .replace(/\u00ad/g,'').replace(/ß/g,'ss').replace(/§\s*/g,'§').trim().replace(/\s+/g,' ');
  const articles = all('#kurz,.part,article details[id],.law,.legal[data-page]').map(node => {
    const label = one('h2,summary,h3,th a',node).textContent.trim().replace(/\s+/g,' ');
    const chapter = node.closest('.chapter');
    const section = node.closest('.group,.lawgroup');
    const group = section ? one('h3',section).textContent : '';
    const prefix = chapter && chapter.id !== node.id ? one('h2',chapter).textContent.slice(0,2)+' · ' : '';
    const body = node.cloneNode(true);
    for (const el of all('sup,.perma,[hidden]',body)) el.remove();
    one('h2,summary,h3,th a',body).remove();
    for (const el of all('p,li,div,td,small,blockquote,a',body)) el.append(' ');
    const raw = body.textContent.replace(/\u00ad/g,'').replace(/\s+/g,' ').replace(/ ([.,;:)])/g,'$1').trim();
    return {id:node.id,page:node.dataset.page,label:prefix+label,raw,folded:fold(raw),name:normal(label),content:normal(group+' '+label+' '+raw)};
  });
  function excerpt(article, words) {
    const {raw,folded} = article, spots = [];
    for (const word of words) {
      for (let at = folded.text.indexOf(word); at >= 0; at = folded.text.indexOf(word,at+word.length)) {
        spots.push([folded.map[at],folded.map[at+word.length-1]+1]);
      }
    }
    spots.sort((a,b) => a[0]-b[0]);
    const first = spots.length ? spots[0][0] : 0;
    let from = Math.max(0,first-60), to = Math.min(raw.length,first+120);
    if (from) from = raw.indexOf(' ',from)+1 || from;
    if (from > first) from = first;
    if (to < raw.length) to = Math.max(raw.lastIndexOf(' ',to),spots.length ? spots[0][1] : 0);
    const p = make('p',from ? '… ' : '');
    p.className = 'hit';
    let at = from;
    for (const [start,end] of spots) {
      if (start < at || end > to) continue;
      p.append(raw.slice(at,start),make('mark',raw.slice(start,end)));
      at = end;
    }
    p.append(raw.slice(at,to)+(to < raw.length ? ' …' : ''));
    return p;
  }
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
      const hits = articles.filter(a => words.every(w => a.content.includes(w)))
        .sort((a,b) => words.every(w => b.name.includes(w)) - words.every(w => a.name.includes(w)));
      info.textContent = hits.length === 0 ? 'Keine Treffer. Bitte versuchen Sie einen kürzeren Suchbegriff.' : hits.length + ' Treffer';
      for (const hit of hits) {
        const li = make('li');
        const link = makeLink(hit.id,hit.label);
        if (hit.page) link.href = hit.page;
        li.append(link,excerpt(hit,words));
        list.append(li);
      }
    }
    input.addEventListener('input',update);
    update();
    panel.append(input,info,list);
  }
  function show(title, source, question) {
    panel.replaceChildren();
    byID('modal-heading').textContent = title;
    if (source) {
      for (const block of all(':scope > :not(.back)',source)) panel.append(block.cloneNode(true));
      const info = make('div');
      info.className = 'info';
      info.append(makeLink(source.id,'Zur Fußnote im Verzeichnis'));
      panel.append(info);
    } else if (title === 'Suche') search();
    else if (question) panel.append(make('p',one('summary',question).textContent),shareList(page+'#'+question.id,one('summary',question).textContent,true));
    else if (title === 'Teilen') panel.append(shareList(page,one('h1').textContent));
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

  const nav = all('.contents > a'), subs = all('.sub'), side = one('aside'), sections = all('.chapter,.utility,.notes');
  let active, activePart;
  const offset = () => one('header').offsetHeight + 60;
  function highlight() {
    const current = sections.filter(s => s.getBoundingClientRect().top <= offset()).pop() || sections[0];
    document.body.classList.toggle('lesen',sections[0].getBoundingClientRect().top < one('header').offsetHeight - 40);
    const links = all('#'+(current.id || 'keine')+'-unterpunkte a');
    const top = p => p.getBoundingClientRect().top;
    const passed = links.map(a => byID(a.hash.slice(1))).filter(p => p.getClientRects().length && top(p) <= offset());
    // Nebeneinander stehende Schritte liegen auf gleicher Höhe. Dann zählt der angesteuerte.
    const level = passed.filter(p => Math.abs(top(p) - top(passed.at(-1))) < 2);
    const part = level.find(p => '#'+p.id === location.hash) || level[0];
    if (current === active && part === activePart) return;
    active = current;
    activePart = part;
    for (const list of subs) list.hidden = list.previousElementSibling.hash !== '#'+current.id;
    for (const a of all('.sub a')) {
      if (part && a.hash === '#'+part.id) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
    where.firstElementChild.textContent = one('.contents > a[href="#'+current.id+'"]')?.textContent.replace(/^(\d\d)/,'$1 ')
      || (current.id === 'fussnoten' ? 'Fußnoten' : 'Quellen & Glossar');
    for (const a of nav) {
      if (a.hash === '#'+current.id) a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
    const mark = one('.sub:not([hidden]) [aria-current]',side) || one('.contents > [aria-current]',side);
    if (mark) {
      const m = mark.getBoundingClientRect(), s = side.getBoundingClientRect();
      if (m.top < s.top || m.bottom > s.bottom) side.scrollTop += m.top - s.top - s.height/2;
    }
  }
  function reveal(hash) {
    if (hash === '#suche') {if (!dialog.open) show('Suche'); return;}
    const target = byID(hash.slice(1));
    if (!target) return;
    if (target.closest('.law[hidden],.lawgroup[hidden]')) filter('Alle');
    const details = target.closest('details') || (target.matches('.notes') && one('details',target));
    if (details) details.open = true;
    requestAnimationFrame(() => {
      target.scrollIntoView({block:'start'});
      if (!target.matches('a,button,input,summary')) target.setAttribute('tabindex','-1');
      target.focus({preventScroll:true});
      highlight();
    });
  }
  document.addEventListener('click', e => {
    if (e.target === menu || where.contains(e.target)) return;
    if (!pop.hidden && !pop.contains(e.target) && !shareButton.contains(e.target)) setShare(false);
    if (!mobile.hidden) {
      setMenu(false);
      if (mobile.contains(e.target)) menu.focus({preventScroll:true});
    }
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.defaultPrevented) return;
    const tool = e.target.closest('[data-dialog]');
    if (tool === shareButton) {setShare(pop.hidden); return;}
    if (tool) {show(tool.dataset.dialog); return;}
    const share = e.target.closest('[data-share]');
    if (share) {show('Frage teilen',null,byID(share.dataset.share)); return;}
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
