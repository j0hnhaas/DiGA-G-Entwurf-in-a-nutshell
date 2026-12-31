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

STAND='<time datetime="2026-12-31">31.12.2026</time> (V11)'
LOGO=read('logo.svg').replace('<svg ','<svg aria-hidden="true" ')
def brand(target):
    return (f'<a class="brand" href="{target}" aria-label="Der DiGA-Gesetzentwurf in a nutshell, zum Anfang">{LOGO}'
            '<span>Der <strong>DiGA-Gesetzentwurf</strong> <em lang="en">in a nutshell</em></span></a>')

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
         '<p>30 Fragen aus der Praxis, beantwortet anhand des Gesetzentwurfs und der Begleitunterlagen. Zu jeder Antwort gehört ein Auszug aus den Originaldokumenten. Die hochgestellte Zahl führt zur Fundstelle.</p>',
         '<div class="hinweis" role="note" aria-label="Hinweis zu den Antworten">'
         '<p><b>So sind die Antworten entstanden:</b> Sie beruhen auf einer Analyse des Entwurfs, erstellt mit ChatGPT Astra 6.3 Max, geprüft und überarbeitet mit Claude Opus 5.6. Die redaktionelle Verantwortung trägt John G. Haas. KI-gestützte Texte können Fehler enthalten. Maßgeblich ist der Wortlaut der Originaldokumente.</p>'
         '<p><b>Keine Rechtsauskunft:</b> Die Antworten dienen der allgemeinen Information und ersetzen keine rechtliche, medizinische oder psychologische Beratung. Sie beziehen sich auf einen Entwurf, der sich noch ändern kann. Mehr dazu im <a href="haftungsausschluss.html">Haftungsausschluss</a>.</p></div>',
         '<div class="expand-tools"><button data-toggle="fragen">Alle Antworten öffnen</button></div>']
    n=groups=0
    for line in rows('fragen.txt'):
        if line.startswith('@'):
            if n: out.append('</div>')
            groups+=1
            out.append(f'<div class="group" id="fragen-thema-{groups}"><h3>'+h(line[1:])+'</h3>')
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

BOXES = [('Mittelbar','Mittelbar','Bezug über Begleitunterlagen oder andere Vorschriften'),
         ('Direkt','Direkt genannt','Der Gesetzestext nennt sie ausdrücklich'),
         ('Änderung','Würde geändert','Das Gesetzespaket würde sie ändern'),
         ('Ausgestaltung','Ausgestaltung','Soll Einzelheiten später regeln'),
         ('Ergänzend','Ergänzend','Kein ausdrücklicher Bezug im Entwurf')]

def diagram():
    """Klickbare Übersicht der Rechtsbezüge aus denselben Zeilen wie das Kapitel Rechtsrahmen."""
    entries=[line.split('|') for line in rows('recht.txt') if not line.startswith('@')]
    box={}
    for kind,title,note in BOXES:
        items=[]
        for slug,k,name,_,short,_,_,label in entries:
            if k!=kind: continue
            brief,topic=label.split(';')
            items.append(f'<li><a href="#recht-{slug}" data-voll="{h(name)}" data-stelle="{h(short)}"><b>{h(brief)}</b><small>{h(topic)}</small></a></li>')
        css={'Änderung':'aenderung','Ergänzend':'ergaenzend'}.get(kind,kind.lower())
        box[kind]=(f'<div class="bezug {css}"><h3><a href="#rechtsfilter" data-filter="{kind}">{title} <span>({len(items)})</span></a></h3>'
                   f'<p>{note}</p><ul>{"".join(items)}</ul></div>')
    assert len(entries)==33
    arrow=lambda name: f'<div class="pfeil {name}" aria-hidden="true"></div>'
    return (heading('rechtsbezuege','04','Rechtsbezüge im Überblick')+
        '<p>Der Gesetzentwurf zu digitalen Gesundheitsanwendungen (DiGA) steht mit 33 Vorschriften, Standards und Planungsgrundlagen in Zusammenhang. Das Diagramm ordnet sie nach der Art des Bezugs. <span class="no-print">Ein Klick auf einen Eintrag führt zur Erklärung im Kapitel Rechtsrahmen. Ein Klick auf eine Überschrift zeigt dort nur diese Kategorie.</span></p>'
        '<figure class="bezuege" aria-label="Diagramm der Rechtsbezüge">'
        +box['Mittelbar']+arrow('von-mittelbar')+box['Direkt']+arrow('von-direkt')
        +'<a class="mitte" href="#entwurf"><b>DiGA-Gesetz</b><small>Entwurf vom 23.\u00a0Dezember 2026</small></a>'
        +arrow('zu-aenderung')+box['Änderung']+arrow('zu-ausgestaltung')+box['Ausgestaltung']+box['Ergänzend']
        +'<div class="tipp" hidden></div></figure></section>')

def laws():
    labels=['Alle','Änderung','Direkt','Mittelbar','Ergänzend','Ausgestaltung']
    out=[heading('rechtsrahmen','05','Rechtsrahmen'),
         '<p>Welche Vorschriften würde das Paket ändern, und welche sind für sein Verständnis wichtig? Die fünf Kategorien zeigen, wie eine Vorschrift oder Quelle mit dem Entwurf zusammenhängt. Die Übersicht enthält auch technische Standards, strategische Ziele und künftige Regelungen.</p>',
         '<ul class="aside-text">'
         '<li><b>Änderung:</b> Das Paket würde dieses Gesetz ändern.</li>'
         '<li><b>Direkt:</b> Der Gesetzestext des Entwurfs nennt die Vorschrift ausdrücklich.</li>'
         '<li><b>Mittelbar:</b> Der Gesetzestext nennt sie nicht. Der Bezug ergibt sich aus den Begleitunterlagen oder aus anderen Vorschriften.</li>'
         '<li><b>Ergänzend:</b> Der Entwurf stellt keinen ausdrücklichen Bezug her. Die Vorschrift hilft bei der fachlichen Einordnung.</li>'
         '<li><b>Ausgestaltung:</b> Verordnungen und Satzungen, die Einzelheiten später regeln sollen.</li></ul>',
         '<div class="filters" id="rechtsfilter" role="group" aria-label="Nach Art des Bezugs filtern">'+
         ''.join(f'<button data-kind="{l}" aria-pressed="{str(i==0).lower()}">{l}</button>' for i,l in enumerate(labels))+
         '</div><p role="status" id="treffer" class="aside-text">33 Bezüge</p>']
    n=groups=0
    for line in rows('recht.txt'):
        if line.startswith('@'):
            if n: out.append('</tbody></table></div>')
            groups+=1
            out.append(f'<div class="lawgroup" id="recht-thema-{groups}"><h3>{h(line[1:])}</h3><table aria-label="{h(line[1:])}"><thead><tr><th scope="col">Vorschrift oder Quelle</th><th scope="col">Bedeutung für DiGA</th><th scope="col">Fundstelle</th></tr></thead><tbody>')
            continue
        slug,kind,name,text,short,keys,urls,_=line.split('|')
        assert kind in labels[1:]
        n+=1
        out.append(f'<tr class="law" data-type="{kind}" id="recht-{slug}"><th scope="row"><a href="#recht-{slug}">{lawname(name)}</a><small>{kind}</small><a class="perma" href="#rechtsbezuege">Zum Diagramm</a></th>'
                   f'<td>{h(text)}</td><td>{cite(keys,short,urls)}<span class="urls">{other(urls.split(","))}</span></td></tr>')
    assert n==33
    return '\n'.join(out+['</tbody></table></div></section>'])

def notes():
    out=['<section id="fussnoten" class="notes"><details><summary><h2>Fußnoten</h2>'
         f'<small>{len(NOTES)} Belege</small></summary><div><ol>']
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
    return '\n'.join(out+['</ol></div></details></section>'])

def glossary():
    return ''.join(f'<dt>{h(a)}</dt><dd>{h(b)}</dd>' for a,b in (s.split('|') for s in rows('glossar.txt')))

LEGAL = {
    'impressum': 'Impressum & Offenlegung',
    'datenschutz': 'Datenschutz',
    'haftungsausschluss': 'Haftungsausschluss',
}
TOC = [('entwurf','01  Der Gesetzentwurf'),('verfahren','02  Das Verfahren'),
       ('fragen','03  Fragen & Antworten'),('rechtsbezuege','04  Rechtsbezüge im Überblick'),('rechtsrahmen','05  Rechtsrahmen'),
       ('quellen','Quellen & Methodik'),('glossar','Glossar'),
       *LEGAL.items(),('fussnoten','Fußnoten')]
STANDRECHT = {slug:'<time datetime="2026-12-30">30. Dezember 2026</time>' for slug in LEGAL}
STANDRECHT['datenschutz'] = STANDRECHT['impressum'] = '<time datetime="2026-12-31">31. Dezember 2026</time>'
TITLE = 'Der DiGA-Gesetzentwurf in a nutshell'
BYLINE = 'Ein quellenbasierter Überblick samt einer strukturierten Analyse von Mag. John Haas, Diplompsychologe - unterstützt von ChatGPT Astra 6.3 Max und Claude Opus 5.6'
CREDIT = '(c) John Haas, Diplompsychologe unter Inanspruchnahme von ChatGPT Astra 6.3 Max und Claude Opus 5.6.'
TRACKING = '''<script>window.goatcounter={path:location.pathname,title:document.title,referrer:"",no_events:true};</script>
<script data-goatcounter="https://j0hnhaas.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'''

def byline():
    line=h(BYLINE)
    for phrase in ('von Mag. John Haas,', '- unterstützt', 'ChatGPT Astra 6.3 Max', 'Claude Opus 5.6'):
        line=line.replace(phrase, f'<span>{phrase}</span>')
    return line

def legal_links(current=None):
    links=[]
    for slug, title in LEGAL.items():
        here=' aria-current="page"' if slug==current else ''
        links.append(f'<a href="{slug}.html"{here}>{h(title)}</a>')
    return '\n'.join(links)

def footer(current=None):
    return f'''<footer class="frame"><div class="end"><span>{CREDIT}</span>
<nav aria-label="Fußbereich">{legal_links(current)}
<a href="#oben">Zum Seitenanfang</a></nav></div>
<p>Redaktionelle Lesefassung · Begutachtungsentwurf vom 23. Dezember 2026 · <a href="{REPO}">Dokumentation auf GitHub</a></p></footer>'''

AUTHOR_URL = 'https://www.mindster.at/'
def author_links(body):
    """Jede Nennung des Herausgebers im sichtbaren Text verlinken. Das Pfeilsymbol [↗] ergänzt das Stylesheet."""
    link=(f'<a class="autor" href="{AUTHOR_URL}" target="_blank" rel="noopener noreferrer" '
          r'title="mindster.at, öffnet in einem neuen Tab">\g<0></a>')
    return ''.join(part if part.startswith('<') else re.sub(r'(?:Mag\. )?John (?:G\. )?Haas',link,part)
                   for part in re.split(r'(<[^>]*>)',body))

def write_page(body, description, slug=None):
    body=author_links(body)
    title=(LEGAL[slug]+' · ' if slug else '')+TITLE
    file=slug+'.html' if slug else 'index.html'
    url=PAGE+file if slug else PAGE
    styles=['layout.css','rechtstexte.css','kopf.css'] if slug else ['layout.css','erweiterung.css','rechtstexte.css','kopf.css']
    css='\n'.join(read(path) for path in styles)
    fallback='' if slug else '<noscript><style>.tools,.mtools,.filters,.expand-tools{display:none}@media(max-width:830px){aside{display:block;position:static;max-height:none;margin-bottom:32px}}</style></noscript>'
    s=f'''<!doctype html>
<html lang="de-AT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{h(title)}</title>
<meta name="author" content="John Haas, Diplompsychologe">
<meta name="description" content="{h(description)}">
<link rel="canonical" href="{url}">
<link rel="preload" href="schriften/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" type="image/svg+xml" href="bilder/logo.svg">
<link rel="icon" type="image/png" sizes="32x32" href="bilder/symbol-32.png">
<link rel="apple-touch-icon" href="bilder/symbol-180.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="de_AT">
<meta property="og:site_name" content="{h(TITLE)}">
<meta property="og:title" content="{h(title)}">
<meta property="og:description" content="{h(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{PAGE}bilder/vorschau.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Handy mit Paragraphenzeichen, daneben der Titel {h(TITLE)}">
<meta name="twitter:card" content="summary_large_image">
<style>{css}</style>
{fallback}</head><body id="oben"{' class="legal-page"' if slug else ""}>
{body}
{TRACKING}
</body></html>'''
    (ROOT/file).write_text(s,encoding='utf-8')

def legal_content(slug, in_book=False):
    """Derselbe Text steht auf der Unterseite und als Kapitel in der Druckfassung."""
    text=read(slug+'.html').replace('@KONTAKT',read('kontakt.html'))
    if in_book:
        text=re.sub(r'<(/?)h([23])\b',lambda m:'<'+m[1]+'h'+str(int(m[2])+1),text)
    level='h2' if in_book else 'h1'
    return f'<{level} class="legal-title">{h(LEGAL[slug])}</{level}>\n'+text

def legal_page(slug):
    content=legal_content(slug)
    if slug=='datenschutz':
        sections=[('datenschutz','Bereitstellung und Suche'), ('statistik','Automatische Zugriffsstatistik'),
                  ('kontakt-und-rechte','Kontakt und Ihre Rechte')]
    else:
        sections=re.findall(r'<h2 id="([^"]+)" class="legal-heading">([^<]+)</h2>',content)
    links='\n'.join(f'<a href="#{key}">{text}</a>' for key,text in sections)
    desc=re.search(r'<p class="lead">(.*?)</p>',content).group(1)
    body=f'''<a class="skip" href="#{slug}">Zum Inhalt</a>
<header><div class="frame mast">
 {brand("./")}
 <nav class="tools" aria-label="Nachschlagen"><a class="return-home" href="./">Zur Lesefassung</a><a class="keep" href="./#suche">Suche</a><a href="./#glossar">Glossar</a><a href="./#quellen">Quellen</a></nav>
</div></header>
<main class="frame">
 <div class="intro">
  <p class="legal-byline byline">{byline()}</p>
  <nav class="legal-nav" aria-label="Rechtliche Hinweise">{legal_links(slug)}</nav>
 </div>
 <div class="layout legal-layout">
  <aside><h2>Auf dieser Seite</h2><nav aria-label="Abschnitte">{links}</nav></aside>
  <article id="{slug}" class="legal">
   <p class="legal-stand">Stand {STANDRECHT[slug]}</p>
   {content}
  </article>
 </div>
</main>
{footer(slug)}'''
    write_page(body,re.sub(r'<[^>]+>','',desc),slug)

def build():
    printtoc='<nav class="only-print tocprint"><h2>Inhalt</h2>'+''.join(f'<a href="#{id}">{h(t)}<span></span></a>' for id,t in TOC)+f'<p>Die Verweise im Text führen zu den Fußnoten. <a style="display:inline;border:0" href="{PAGE}">Interaktive Fassung auf GitHub Pages</a></p></nav>'
    article=printtoc+insert(read('lesefassung.html').replace('@RIS',h(RIS)))
    article+=insert(read('verfahren.html'))+faq()+diagram()+laws()
    article+=read('infos.html').replace('@GLOSSAR',glossary()).replace('@RIS',h(RIS)).replace('@REPO',REPO)
    for slug in LEGAL:
        legal_page(slug)
        article+=f'<section class="only-print legal" id="{slug}" data-page="{slug}.html">\n{legal_content(slug,True)}\n</section>\n'
    article+=notes()
    start=read('start.html').replace('@BYLINE',byline()).replace('@RECHT',legal_links())
    start=start.replace('@LOGO',brand('#oben')).replace('@STAND',STAND).replace('@RIS',h(RIS))
    body=f'''{start}
<article aria-label="Lesefassung">{article}</article></div></main>
{footer()}
<dialog aria-labelledby="modal-heading"><div class="d-head"><h2 id="modal-heading"></h2><form method="dialog"><button>Schließen</button></form></div><div id="panel"></div></dialog>
<script>{read('lesen.js')}</script>'''
    write_page(body,'Österreichs DiGA-Gesetzentwurf vom 23. Dezember 2026 verständlich erklärt. Bewertung, Register, Kostenübernahme, 30 Fragen und der Rechtsrahmen mit Fundstellen.')
    print(f'{len(CITES)} Belegstellen, {len(NOTES)} Fußnoten, {sum(map(len,REFS.values()))} Verweise.')
if __name__=='__main__':build()
