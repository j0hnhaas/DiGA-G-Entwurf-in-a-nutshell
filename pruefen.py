"""Prüfung der Belege, Sprungmarken, mobilen Darstellung und PDF-Verweise."""
from pathlib import Path
import os, re, subprocess, sys
from playwright.sync_api import sync_playwright
import fitz
from bauen import ROOT, PAGE, DOCS, rows, TOC, LEGAL, BYLINE, CREDIT
from drucken import PDF, destinations, local_page

def norm(s):
    return re.sub(r'\s+',' ',re.sub(r'(\w)-\s*\n\s*(\w)',r'\1-\2',s)).strip()

def originalstellen(schreiben):
    count=0
    for code,(titel,datei) in DOCS.items():
        path=ROOT/'quellen'/(datei+'.pdf') if datei else schreiben
        if not path:
            print(titel,'– für den Abgleich das PDF als Argument angeben')
            continue
        pages=subprocess.check_output(['pdftotext','-layout',path,'-']).decode('utf-8').split('\f')
        for line in rows('belege.txt'):
            key,ref,_,quote=line.split('|')
            if ref[0]!=code: continue
            n=list(map(int,ref[1:].split('–')))
            text=' '.join(re.sub(r'\b\d+ von \d+\b','',s) for s in pages[n[0]-1:n[-1]])
            assert norm(quote) in norm(text), (key,ref,quote)
            assert norm(quote) in norm(pages[n[0]-1]), ('Zielseite',key)
            count+=1
    print(count,'Auszüge mit den Originalseiten verglichen')

def audit(page):
    labels=['Begutachtungsentwurf:', 'Ende der Begutachtungsfrist:', 'Analysestand:']
    dates=['23.12.2026', '18.01.2027', '31.12.2026 (V11)']
    assert page.locator('.metadata b').all_text_contents()==labels
    assert page.locator('.metadata > span').all_text_contents()==[k+' '+v for k,v in zip(labels,dates)]
    assert page.locator('header .tools button').all_text_contents()==['Suche','Glossar','Quellen','Teilen']
    assert page.locator('header .brand').get_attribute('href')=='#oben'
    assert re.sub(r'\s+',' ',page.locator('.facts .state').inner_text())=='Analysestand 31.12.2026 (V11)'
    assert (ROOT/'bilder'/'vorschau.png').exists() and page.locator('meta[property="og:image"]').get_attribute('content')==PAGE+'bilder/vorschau.png'
    assert page.locator('header .nameplate,.intro .category,.intro .ki-hinweis').count()==0
    assert page.locator('.intro .standfirst').text_content()==BYLINE
    assert page.locator('.facts > a').text_content()=='Original im RIS'
    problems=page.evaluate("""() => {
      const ids=Array.from(document.querySelectorAll('[id]'), n => n.id);
      if (new Set(ids).size!==ids.length) return 'Doppelte ID';
      return Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>a.hash).filter(h=>!ids.includes(h.slice(1)));
    }""")
    assert not problems, problems
    assert page.locator('#kurz .kern').count()==6 and page.locator('#kurz .kern strong').count()==6
    assert page.locator('.qa').count()==30 and page.locator('.law').count()==33
    assert page.locator('#fragen .hinweis a[href="haftungsausschluss.html"]').count()==1 and 'Claude Opus 5.6' in page.locator('#fragen .hinweis').text_content()
    assert page.locator('.qa blockquote').count()==30 and page.locator('.route details').count()==7
    assert page.locator('script[data-goatcounter="https://j0hnhaas.goatcounter.com/count"]').count()==1
    html=page.content()
    assert not re.search('Lorem ipsum|@[A-Z]{3,}|TT.MM.JJJJ',html)
    assert 'type="password"' not in html
    assert page.evaluate("""() => [...document.querySelectorAll('.citation')].every(c => {
        const a=c.querySelector('a.inline');
        return a.hash===c.querySelector('sup a').hash && document.querySelector(a.hash+' .back a[href="#'+c.id+'"]');
    })""")
    print(page.locator('.citation').count(),'Verweise und Rücksprünge,',page.locator('.notes li').count(),'Fußnoten')
    with fitz.open(PDF) as doc:
        uri={l['uri'] for p in doc for l in p.get_links() if 'uri' in l}
        html_sources=set(page.locator('article .proof a,article .normlinks a').evaluate_all('(links)=>links.map(a=>a.href)'))
        assert html_sources <= uri,html_sources-uri
        pages=destinations(doc)
        assert len(pages)==len(TOC)
        chapters={title:page for level,title,page in doc.get_toc() if level==2}
        assert all(chapters.get(title)==num for (key,title),num in zip(TOC,pages) if key in LEGAL)
        first=norm(re.sub(r'\s*\[\u2197\ufe0e?\]','',doc[0].get_text()))
        assert BYLINE in first and all(k in first for k in labels+dates)
        assert '365 Tagen' in ' '.join(norm(p.get_text()) for p in doc)
        assert not any('file:' in u or 'localhost' in u for u in uri)
        print(len(html_sources),'gemeinsame Fundstellen-URLs in HTML und PDF')

def interaction(page):
    page.locator('aside a[href="#fragen"]').click()
    page.locator('#frage-psychologie summary').click()
    page.locator('#frage-psychologie sup a').click()
    assert page.locator('dialog[open] .proof').count()==3
    page.locator('dialog .info a').click()
    page.locator('.notes li:target .back a').first.click()
    assert '#beleg-' in page.url
    page.locator('.tools [data-dialog=Suche]').click()
    page.locator('dialog input').fill('§ 5')
    assert '§ 5' in page.locator('dialog .hit mark').all_text_contents()
    page.locator('dialog input').fill('Psychologengesetz')
    page.locator('dialog a[href="#recht-beruf"]').click()
    page.locator('[data-kind="Änderung"]').click()
    assert page.locator('.law:visible').count()==5
    page.evaluate("location.hash='recht-online'")
    page.locator('#recht-online').wait_for(state='visible')
    assert page.locator('.law:visible').count()==33
    diagramm(page)
    page.locator('.tools [data-dialog="Glossar"]').click()
    assert page.locator('dialog dt').count()>=24
    page.keyboard.press('Escape')
    page.locator('.tools [data-dialog="Quellen & Methodik"]').click()
    assert page.locator('dialog .sources li').count()==5
    page.keyboard.press('Escape')
    for section in ['fragen','verfahren','entwurf']:
        page.locator('[data-toggle='+section+']').click()
        assert page.locator('#'+section+' details:not([open])').count()==0
        page.locator('[data-toggle='+section+']').click()
        assert page.locator('#'+section+' details[open]').count()==0
    page.goto(PAGE+'#frage-psychologie')
    page.locator('#frage-psychologie[open]').wait_for()
    page.set_viewport_size({'width':375,'height':750})
    page.locator('.menubtn').click()
    assert page.locator('#mobile [data-dialog]').all_text_contents()==['Glossar','Quellen','Teilen']
    page.locator('#mobile [data-dialog=Glossar]').click()
    assert page.locator('dialog dt').count()>=24
    page.locator('dialog button').click()
    page.locator('.menubtn').click()
    page.locator('#mobile [href="#verfahren"]').click()
    page.locator('#schritt-ages summary').click()
    assert page.locator('#schritt-ages[open]').count()
    page.locator('#schritt-ages a.inline').click()
    assert 'quellen/gesetzestext.pdf#page=3' in page.locator('dialog .proof a').first.get_attribute('href')
    page.keyboard.press('Escape')
    print('Menüs, Dialoge, Filter, Suche, Direktlinks und Quellenfenster geprüft')

def diagramm(page):
    """Jeder Eintrag des Diagramms führt zur passenden Zeile, jede Überschrift filtert."""
    links=page.locator('.bezuege [data-voll]')
    assert links.count()==33
    assert page.evaluate("""() => [...document.querySelectorAll('.bezuege .bezug')].every(box => {
        const kind=box.querySelector('[data-filter]').dataset.filter, a=[...box.querySelectorAll('[data-voll]')];
        return a.length===document.querySelectorAll('.law[data-type="'+kind+'"]').length
          && a.every(x=>document.querySelector(x.hash).dataset.type===kind) && box.querySelector('h3 span').textContent==='('+a.length+')';
    })""")
    for kind,n in [('Änderung',5),('Direkt',8),('Mittelbar',9),('Ergänzend',8),('Ausgestaltung',3)]:
        page.locator(f'[data-filter="{kind}"]').click()
        assert page.locator('.law:visible').count()==n and page.locator('[data-kind][aria-pressed=true]').text_content()==kind
    page.locator('.bezuege a[href="#recht-mdr"]').hover()
    assert 'EU-Medizinprodukteverordnung' in page.locator('.tipp').text_content() and page.locator('.tipp').is_visible()
    page.locator('.bezuege a[href="#recht-mdr"]').click()
    page.locator('#recht-mdr:target').wait_for(state='visible')
    assert page.locator('.law:visible').count()==33 and not page.locator('.tipp').is_visible()
    page.locator('#recht-mdr a[href="#rechtsbezuege"]').click()
    page.locator('#rechtsbezuege:target').wait_for()
    print('Diagramm mit 33 Einträgen und fünf Kategorien geprüft')

def navigation(browser):
    """Unterpunkte, Teilen, Fußnoten und Fristanzeige."""
    page=local_page(browser); page.set_default_timeout(4000)
    page.goto(PAGE)
    assert page.locator('.notes details:not([open])').count()==1
    current=lambda: page.locator('aside [aria-current]').all_text_contents()
    for hash,expected in [('fragen-thema-3',['03Fragen & Antworten','Gesundheitsberufe und Psychologie']),
                          ('schritt-ages',['02Das Verfahren','AGES']),('recht-thema-2',['05Rechtsrahmen','Medizinprodukte und technische Standards'])]:
        page.evaluate("h=>location.hash=h",hash)
        page.wait_for_function("t=>[...document.querySelectorAll('aside [aria-current]')].at(-1)?.textContent===t",arg=expected[-1])
        assert current()==expected,current()
        top=page.locator('#'+hash).evaluate("n=>n.getBoundingClientRect().top-document.querySelector('header').offsetHeight")
        assert 0<=top<60,(hash,top)
    share=page.locator('.tools [data-dialog=Teilen]')
    y=page.evaluate('scrollY')
    box=share.bounding_box()
    page.mouse.click(box['x']+5,box['y']+15)
    assert page.locator('#teilen').is_visible() and page.evaluate('scrollY')==y
    links=page.locator('#teilen a').evaluate_all('a=>a.map(x=>[x.textContent,x.href])')
    assert [n for n,_ in links]==['LinkedIn','WhatsApp','Facebook','E-Mail']
    assert all('j0hnhaas.github.io%2FDiGA-G-Entwurf-in-a-nutshell%2F' in u for _,u in links)
    page.keyboard.press('Escape')
    assert not page.locator('#teilen').is_visible()
    page.evaluate("location.hash='frage-psychologie'")
    page.locator('#frage-psychologie [data-share]').click()
    assert all('%23frage-psychologie' in u for u in page.locator('#panel .share a').evaluate_all('a=>a.map(x=>x.href)'))
    page.keyboard.press('Escape')
    page.goto(PAGE+'datenschutz.html')
    page.locator('.tools a[href="./#suche"]').click()
    page.locator('dialog[open] input').wait_for()
    page.close()
    for now,text,open_ in [('2026-12-31T12:00:00Z','noch 18 Tage',True),('2027-01-17T12:00:00Z','noch 1 Tag',True),
                           ('2027-01-18T22:30:00Z','letzter Tag',True),('2027-01-18T23:30:00Z','Frist beendet',False)]:
        page=local_page(browser); page.set_default_timeout(4000)
        page.clock.set_fixed_time(now)
        page.goto(PAGE)
        assert page.locator('#rest strong').text_content()==text
        assert page.locator('[data-frist=offen]').is_visible()==open_ and page.locator('[data-frist=beendet]').is_visible()!=open_
        page.close()
    page=local_page(browser); page.set_default_timeout(4000)
    page.set_viewport_size({'width':375,'height':750})
    page.goto(PAGE+'#frage-psychologie')
    page.wait_for_function("[...document.querySelectorAll('#mobile .sub [aria-current]')].at(-1)?.textContent==='Gesundheitsberufe und Psychologie'")
    page.goto(PAGE+'#recht-thema-2')
    page.locator('.where').click()
    assert page.locator('.where > span').first.text_content()=='05 Rechtsrahmen'
    page.locator('#mobile a[href="#recht-thema-3"]').click()
    page.locator('#mobile').wait_for(state='hidden')
    page.close()
    print('Unterpunkte, Teilen, Fußnoten, Fristanzeige und Kapitelleiste geprüft')

def autor(page):
    """Jede sichtbare Namensnennung führt in einem neuen Tab zu mindster.at."""
    n=0
    for file in ['',*(slug+'.html' for slug in LEGAL)]:
        page.goto(PAGE+file)
        offen,links=page.evaluate("""() => {
          const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT), offen=[];
          while (walk.nextNode()) {const t=walk.currentNode;
            if (/Haas/.test(t.data) && !t.parentElement.closest('a.autor,script,style')) offen.push(t.data);}
          return [offen,[...document.querySelectorAll('a.autor')].map(a=>[a.href,a.target,getComputedStyle(a,'::after').content])];
        }""")
        assert not offen,offen
        assert links and all(u=='https://www.mindster.at/' and t=='_blank' and '[\u2197' in c for u,t,c in links),links
        n+=len(links)
    with fitz.open(PDF) as doc:
        assert all(any(l.get('uri')=='https://www.mindster.at/' for l in p.get_links()) for p in doc)
    page.goto(PAGE)
    print(n,'Namensnennungen auf',len(LEGAL)+1,'Seiten und jede PDF-Seite verlinkt')

def layout(page):
    page.evaluate("document.querySelectorAll('details').forEach(el => el.open=true)")
    page.evaluate('document.activeElement.blur();scrollTo(0,0)')
    page.wait_for_function("!document.body.classList.contains('lesen')")
    for width in [320,360,390,540,601,768,830,831,850,999,1024,1130,1366,1920]:
        page.set_viewport_size({'width':width,'height':800})
        sizes=page.evaluate("() => [document.documentElement.scrollWidth,document.documentElement.clientWidth]")
        assert sizes[0]<=sizes[1],(width,sizes)
        assert page.locator('.mast').evaluate('(m)=>m.scrollWidth <= m.clientWidth+1'),width
        assert page.locator('.facts').is_visible()
        assert page.locator('.msearch' if width<=830 else '.tools [data-dialog=Suche]').is_visible(),width
        assert page.locator('.facts').evaluate('(m)=>m.scrollWidth <= m.clientWidth+1'),width
    print('14 Fensterbreiten von 320 bis 1920 Pixel geprüft')

def rechtstexte(page):
    page.goto(PAGE)
    original={slug:norm(page.locator('#'+slug).text_content()) for slug in LEGAL}
    assert BYLINE == page.locator('.byline').text_content()
    page.goto(PAGE+'#impressum')
    page.locator('#impressum address').wait_for(state='visible')
    for slug,title in LEGAL.items():
        page.locator(f'footer a[href="{slug}.html"]').click()
        page.wait_for_url(PAGE+slug+'.html')
        assert page.locator('h1').all_text_contents()==[title]
        assert norm(page.locator('.legal').evaluate("""node=>Array.from(node.children)
          .filter(n=>!n.classList.contains('legal-stand')).map(n=>n.textContent).join(' ')"""))==original[slug]
        assert page.locator('.byline').text_content()==BYLINE
        assert page.locator('footer .end > span').text_content()==CREDIT
        assert page.locator('script[data-goatcounter="https://j0hnhaas.goatcounter.com/count"]').count()==1
        assert page.locator('footer nav a[href$=".html"]').count()==len(LEGAL)
        assert page.locator('.legal-nav a[aria-current="page"]').get_attribute('href')==slug+'.html'
        assert page.evaluate("""() => [...document.querySelectorAll('a[href^="#"]')].every(a=>document.getElementById(a.hash.slice(1)))""")
        for width in [320,375,430,768,830,831,1024,1366]:
            page.set_viewport_size({'width':width,'height':750})
            assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth'),(slug,width)
        if slug=='datenschutz':
            page.locator('.legal a[href="#kontakt-und-rechte"]').click()
            page.locator('#kontakt-und-rechte:target').wait_for()
    page.locator('.return-home').click()
    page.wait_for_url(PAGE)
    page.locator('.tools [data-dialog=Suche]').click()
    page.locator('dialog input').fill('GoatCounter')
    page.locator('dialog a[href="datenschutz.html"]').click()
    page.wait_for_url(PAGE+'datenschutz.html')
    print('Rechtstexte, Fußzeilen, Direktlinks, Suchergebnis und acht Fensterbreiten je Unterseite geprüft')

def main():
    schreiben=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
    originalstellen(schreiben)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        page=local_page(browser)
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_default_timeout(4000)
        page.goto(PAGE)
        audit(page)
        interaction(page)
        navigation(browser)
        autor(page)
        layout(page)
        rechtstexte(page)
        assert not errors,errors
        browser.close()

if __name__=='__main__':main()
