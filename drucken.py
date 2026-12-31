"""Druckfassung aus derselben HTML-Datei erstellen, ohne externe Netzaufrufe."""
from pathlib import Path
import os
import fitz
from playwright.sync_api import sync_playwright
from bauen import ROOT, PAGE, TOC, LEGAL, AUTHOR_URL

PDF = ROOT / 'DiGA-G-Lesefassung.pdf'
FOOTER = """<div style="width:100%;margin:0 18mm 5mm;font:9pt Arial,sans-serif;color:#465564;display:flex;justify-content:space-between;border-top:1px solid #ccd3d8;padding-top:2mm">
<div>John Haas [↗] &nbsp; · &nbsp; Der DiGA-Gesetzentwurf in a nutshell</div>
<div><span class="pageNumber"></span> / <span class="totalPages"></span></div></div>"""

def local_page(browser):
    page=browser.new_page(viewport={'width':1366,'height':920},locale="de-AT")
    # Dateien wie auf GitHub Pages adressieren. Keine echten Statistikaufrufe.
    def local(route):
        url=route.request.url.split('#',1)[0]
        if url==PAGE or url in {PAGE+slug+'.html' for slug in LEGAL}:
            route.fulfill(path=ROOT/(url[len(PAGE):] or 'index.html'),content_type='text/html; charset=utf-8')
        elif url==PAGE+'schriften/inter.woff2':
            route.fulfill(path=ROOT/'schriften'/'inter.woff2',content_type='font/woff2')
        elif route.request.url == 'https://gc.zgo.at/count.js':
            route.fulfill(body='',content_type='application/javascript')
        else:
            route.abort()
    page.route('**/*',local)
    return page

def print_page(page):
    return page.pdf(format='A4', prefer_css_page_size=True, print_background=True, outline=True,
                    tagged=True, display_header_footer=True, header_template='<span></span>',footer_template=FOOTER)

def destinations(doc):
    toc = [key for key, title in TOC]
    pages = {lk.get('nameddest'):lk['page']+1 for lk in doc[0].get_links() if lk.get('page',-1)>0}
    if all(key in pages for key in toc):
        return [pages[key] for key in toc]
    return list(dict.fromkeys(lk['page']+1 for lk in doc[0].get_links()
                              if lk.get('page',-1)>0 and lk['from'].y0>490))

def drucken():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        page=local_page(browser)
        page.goto(PAGE)
        page.emulate_media(media="print")
        page.evaluate("document.querySelectorAll('details').forEach(el => el.open=true)")
        page.evaluate("document.fonts.ready")
        pdf = print_page(page)
        with fitz.open('pdf',pdf) as doc:
            nums=destinations(doc)
            print('Inhalt',nums)
            assert len(nums) == len(TOC), 'Inhaltsverzeichnis prüfen'
            page.eval_on_selector_all('.tocprint a > span','(els,nums) => els.forEach((s,i)=>s.textContent=nums[i])',nums)
            pdf=print_page(page)
        with fitz.open('pdf',pdf) as doc:
            print(len(doc),'Seiten')
            assert destinations(doc)==nums
            assert not any('file:' in lk.get('uri','') for p in doc for lk in p.get_links())
            assert all(p.get_text().strip() for p in doc)
            toc = doc.get_toc()
            for item in toc:
                # Chromium kann Überschriften unmittelbar nach einem Seitenwechsel doppelt melden.
                title=item[1]
                if title and title[:len(title)//2] == title[len(title)//2:]:
                    item[1]=title[:len(title)//2]
                for num,title,start in zip(['01','02','03','04','05'],['Der Gesetzentwurf','Das Verfahren','Fragen & Antworten','Rechtsbezüge im Überblick','Rechtsrahmen'],nums):
                    if item[1].startswith(num) and title in item[1]:
                        item[1:3]=[num+'   '+title,start]
            if toc:
                # <summary> erzeugt kein eigenes Lesezeichen für Quellen und Glossar.
                for (key,title),num in zip(TOC,nums):
                    if key in ('quellen','glossar') and not any(entry[1]==title for entry in toc):
                        pos=next(i for i,entry in enumerate(toc) if entry[2]>=num)
                        toc.insert(pos,[2,title,num])
                doc.set_toc(toc)
            # Chromium übernimmt in Fußzeilen keine Links.
            for p in doc:
                spot=p.search_for('John Haas',clip=fitz.Rect(0,p.rect.height-60,p.rect.width/2,p.rect.height))
                assert len(spot)==1,('Fußzeile',p.number+1)
                p.insert_link({'kind':fitz.LINK_URI,'from':spot[0]+(0,0,14,0),'uri':AUTHOR_URL})
            doc.set_metadata({**doc.metadata, 'author':'John Haas, Diplompsychologe', 'subject':'Lesefassung zum Begutachtungsentwurf vom 23. Dezember 2026'})
            doc.save(PDF, garbage=3,deflate=True)
        browser.close()
if __name__=='__main__': drucken()
