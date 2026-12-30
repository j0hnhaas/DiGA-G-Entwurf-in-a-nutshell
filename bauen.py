"""Die statische Lesefassung aus den redaktionellen Quelldateien erzeugen."""
from html import escape as h
from pathlib import Path
from collections import defaultdict
import json, re, os

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
def read(file):
    return (ROOT / 'redaktion' / file).read_text(encoding='utf-8').strip()
def rows(file):
    return [l.strip() for l in read(file).splitlines() if l.strip() and not l.startswith('#')]

REPO='https://github.com/j0hnhaas/DiGA-G-Entwurf-in-a-nutshell'
PAGE='https://j0hnhaas.github.io/DiGA-G-Entwurf-in-a-nutshell/'
RIS='https://www.ris.bka.gv.at/Dokument.wxe?Abfrage=Begut&Dokumentnummer=BEGUT_745C5BBD_3467_479A_B9EB_6A4957312A52'
DOCS = {'G':('Gesetzestext','gesetzestext'), 'E':('Erläuterungen','erlaeuterungen'),
        'W':('Vorblatt und WFA','folgenabschaetzung'), 'T':('Textgegenüberstellung','textvergleich'),
        'S':('Begleitschreiben im RIS',None)}
LINKS=json.loads(read('links.json'))
CITES={}
for row in rows('belege.txt'):
    key, loc, title, quote = row.split('|')
    assert key not in CITES and loc[0] in DOCS
    name, file=DOCS[loc[0]]
    pages=loc[1:]
    url=('quellen/'+file+'.pdf#page='+pages.split('–')[0]) if file else RIS
    CITES[key]=(name+', S. '+pages, title, quote, url)

def link(url, label, cls=''):
    return f'<a class="{cls}" href="{h(url)}" target="_blank" rel="noopener noreferrer">{h(label)}</a>'
def other(keys):
    return ''.join(link(LINKS[k][1],LINKS[k][0]) for k in keys if k!='-')

NOTES={}
REFS=defaultdict(list)
def cite(keys, title, extra='-'):
    names=tuple(keys.split(','))
    for k in names:
        assert k in CITES,k
    group=(names,tuple(extra.split(',')))
    idx=NOTES.setdefault(group,len(NOTES)+1)
    aid=f'beleg-{idx}-{len(REFS[idx])+1}'
    REFS[idx].append(aid)
    label=re.sub(r'(§§?|Abs\.|Art\.|S\.|Z) (?=\d)',r'\1'+'\u00a0',h(title))
    return (f'<span class="citation" id="{aid}"><a href="#fn-{idx}" class="inline" data-note="{idx}">{label}</a>'
            f'<sup><a href="#fn-{idx}" data-note="{idx}" aria-label="Fußnote {idx}">{idx}</a></sup></span>')
def insert(s):
    def replace(m):
        key, label=m.group(1),m.group(2)
        return cite(key,label if label.startswith(('Erläuterungen','Vorblatt','WFA','Begleitschreiben')) else '('+label+')')
    return re.sub(r'\{([\w,]+):([^{}]+)\}',replace,s)
def heading(name, number, title):
    return f'<section class="chapter" id="{name}"><div class="heading"><h2><span>{number}</span>{h(title)}</h2></div>'
def permalink(id):
    return f'<a class="perma" href="#{id}">Direktlink</a>'
def faq():
    out=[heading('fragen','03','Fragen & Antworten'),
         '<p>30 Fragen aus der Praxis. Jede Antwort enthält einen Auszug aus dem Entwurf oder den Materialien. Die hochgestellte Zahl führt zur Fundstelle.</p>',
         '<div class="expand-tools"><button data-toggle="fragen">Alle Antworten öffnen</button></div>']
    n=0
    for line in rows('fragen.txt'):
        if line.startswith('@'):
            if n: out.append('</div>')
            out.append('<div class="group"><h3>'+h(line[1:])+'</h3>')
            continue
        slug,question,answer,short,keys=line.split('|')
        id='frage-'+slug
        q=CITES[keys.split(',')[0]][2]
        out.append(f'<details id="{id}" class="qa"><summary>{h(question)}</summary><div><p>{answer}</p>'
                   f'<blockquote>„{h(q)}“</blockquote><div class="cite">{cite(keys,short)}</div>{permalink(id)}</div></details>')
        n+=1
    assert n==30
    return '\n'.join(out+['</div></section>'])

def lawname(value):
    for word in ('Versicherungs', 'versicherungs', 'Ernährungs', 'sicherheits', 'Sozial', 'Medizinprodukte', 'medizinprodukte', 'Datenschutz', 'Verwaltungs', 'verfahrens', 'Psychologen', 'Gesundheits', 'Finanzierung', 'psychotherapie', 'Konsultations', 'Durchführungs', 'Einreich', 'Folgen', 'Berufs', 'Gebühren', 'Durchführung', 'Kranken', 'Beschwerde'):
        value=re.sub(word+r'(?=[a-zäöü])',word+'\u00ad',value)
    return h(value)

def laws():
    labels=['Alle','Änderung','Direkt','Mittelbar','Ergänzend','Ausgestaltung']
    out=[heading('rechtsrahmen','04','Der Rechtsrahmen'),
         '<p>Welche Vorschriften würde das Paket ändern und welche setzt es voraus? Die fünf Kategorien beschreiben die Verbindung zum Entwurf. Die Übersicht enthält auch technische Standards, strategische Ziele und künftige Regelungen.</p>',
         '<p class="aside-text"><b>Direkt</b> bedeutet ausdrücklich im Gesetzestext genannt. <b>Mittelbar</b> führt über Materialien oder weitere Bestimmungen. <b>Ergänzend</b> kennzeichnet fachlichen Kontext. <b>Ausgestaltung</b> umfasst nachfolgende Detailregelungen.</p>',
         '<div class="filters" role="group" aria-label="Nach Art des Bezugs filtern">'+
         ''.join(f'<button data-kind="{l}" aria-pressed="{str(i==0).lower()}">{l}</button>' for i,l in enumerate(labels))+
         '</div><p role="status" id="treffer" class="aside-text">33 Bezüge</p>']
    n=0
    for line in rows('recht.txt'):
        if line.startswith('@'):
            if n: out.append('</tbody></table></div>')
            out.append(f'<div class="lawgroup"><h3>{h(line[1:])}</h3><table aria-label="{h(line[1:])}"><thead><tr><th scope="col">Vorschrift oder Quelle</th><th scope="col">Bedeutung für DiGA</th><th scope="col">Fundstelle</th></tr></thead><tbody>')
            continue
        slug,kind,name,text,short,keys,urls=line.split('|')
        assert kind in labels[1:]
        n+=1
        out.append(f'<tr class="law" data-type="{kind}" id="recht-{slug}"><th scope="row"><a href="#recht-{slug}">{lawname(name)}</a><small>{kind}</small></th>'
                   f'<td>{h(text)}</td><td>{cite(keys,short,urls)}<span class="urls">{other(urls.split(","))}</span></td></tr>')
    assert n==33
    return '\n'.join(out+['</tbody></table></div></section>'])

def notes():
    out=['<section id="fussnoten" class="notes"><h2>Fußnoten</h2><ol>']
    for (keys,ext),i in NOTES.items():
        src=[]
        for k in keys:
            name,title,quote,url=CITES[k]
            src.append(f'<div class="proof">{link(url,name)} · {h(title)}<span class="quote">„{h(quote)}“</span></div>')
        s='<div class="sources">' + ''.join(src) + '</div>'
        if ext!=('-',):
            s+='<div class="normlinks">'+other(ext)+'</div>'
        back=''.join(f'<a href="#{aid}">Textstelle{(" "+str(j)) if len(REFS[i])>1 else ""}</a>' for j,aid in enumerate(REFS[i],1))
        out.append(f'<li id="fn-{i}">{s}<span class="back">Zurück zu {back}</span></li>')
    return '\n'.join(out+['</ol></section>'])

def glossary():
    return ''.join(f'<dt>{h(a)}</dt><dd>{h(b)}</dd>' for a,b in (s.split('|') for s in rows('glossar.txt')))

def build():
    toc=[('entwurf','01  Der Gesetzesentwurf'),('verfahren','02  Das Verfahren'),('fragen','03  Fragen & Antworten'),('rechtsrahmen','04  Der Rechtsrahmen'),('quellen','Quellen & Methodik'),('glossar','Glossar'),('impressum','Impressum & Datenschutz'),('fussnoten','Fußnoten')]
    printtoc='<nav class="only-print tocprint"><h2>Inhalt</h2>'+''.join(f'<a href="#{id}">{h(t)}<span></span></a>' for id,t in toc)+f'<p>Die Verweise im Text führen zu den Fußnoten. <a style="display:inline;border:0" href="{PAGE}">Interaktive Fassung auf GitHub Pages</a></p></nav>'
    article=insert(read('lesefassung.html')).replace('</section>',printtoc+'</section>',1)
    article+=insert(read('verfahren.html'))+faq()+laws()
    article+=read('infos.html').replace('@GLOSSAR',glossary()).replace('@KONTAKT',read('kontakt.html')).replace('@RIS',h(RIS)).replace('@REPO',REPO)
    article+=notes()
    css=read('layout.css')+'\n'+read('erweiterung.css')
    tracking='''<script>window.goatcounter={path:location.pathname,title:document.title,referrer:"",no_events:true};</script>
<script data-goatcounter="https://j0hnhaas.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'''
    s=f'''<!doctype html>
<html lang="de-AT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Der DiGA-Gesetzentwurf in a nutshell</title>
<meta name="author" content="John Haas, Diplompsychologe">
<meta name="description" content="Österreichs DiGA-Gesetzentwurf vom 23. Dezember 2026 verständlich erklärt. Bewertung, Register, Kostenübernahme, 30 Fragen und der Rechtsrahmen mit Fundstellen.">
<link rel="canonical" href="{PAGE}">
<style>{css}</style>
<noscript><style>.tools,.menubtn,.filters,.expand-tools{{display:none}}@media(max-width:830px){{aside{{display:block;position:static;max-height:none;margin-bottom:32px}}}}</style></noscript>
</head><body id="oben">
{read('start.html')}
<article aria-label="Lesefassung">{article}</article></div></main>
<footer class="frame"><div class="end"><span>(c) John Haas, Diplompsychologe unter Inanspruchnahme von ChatGPT 6.3. Astra Max.</span>
<nav aria-label="Fußbereich"><a href="#impressum">Impressum &amp; Datenschutz</a><a href="#oben">Zum Seitenanfang</a></nav></div>
<p>Redaktionelle Lesefassung · Begutachtungsentwurf vom 23. Dezember 2026 · <a href="{REPO}">Dokumentation auf GitHub</a></p></footer>
<dialog aria-labelledby="modal-heading"><div class="d-head"><h2 id="modal-heading"></h2><form method="dialog"><button>Schließen</button></form></div><div id="panel"></div></dialog>
<script>{read('lesen.js')}</script>
{tracking}
</body></html>'''
    (ROOT/'index.html').write_text(s,encoding='utf-8')
    print(f'{len(CITES)} Belegstellen, {len(NOTES)} Fußnoten, {sum(map(len,REFS.values()))} Verweise.')
if __name__=='__main__':build()

