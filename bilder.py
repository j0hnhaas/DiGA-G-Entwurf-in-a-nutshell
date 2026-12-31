"""Symbole und Vorschaubild für geteilte Links aus redaktion/logo.svg erzeugen."""
import base64, os
from playwright.sync_api import sync_playwright
from bauen import ROOT, LOGO

OUT = ROOT / 'bilder'
FONT = base64.b64encode((ROOT/'schriften'/'inter.woff2').read_bytes()).decode()
CARD = f'''<style>@font-face{{font-family:Inter;font-weight:100 900;src:url(data:font/woff2;base64,{FONT})}}body{{margin:0;width:1200px;height:630px;box-sizing:border-box;background:#fff;border-bottom:18px solid #174e77;
display:flex;align-items:center;gap:34px;padding:0 70px;color:#191e23;font-family:Inter,Arial,sans-serif}}
svg{{width:280px;height:280px;flex:none}}h1{{font:400 62px/1.2 Inter,Arial,sans-serif;letter-spacing:-.03em;margin:0 0 26px;white-space:nowrap}}
p{{font-size:31px;line-height:1.4;margin:0;color:#414850}}</style>{LOGO}<div><h1>Der <b style="font-weight:650">DiGA-Gesetzentwurf</b><br><span style="color:#58616b">in a nutshell</span></h1>
<p>Verständlich erklärt, mit 30 Fragen,<br>Antworten und Fundstellen im Original</p></div>'''

def bilder():
    OUT.mkdir(exist_ok=True)
    (OUT/'logo.svg').write_text((ROOT/'redaktion'/'logo.svg').read_text(encoding='utf-8'),encoding='utf-8')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        page=browser.new_page(viewport={'width':1200,'height':630})
        page.set_content(CARD)
        page.evaluate('document.fonts.ready')
        page.screenshot(path=OUT/'vorschau.png')
        for size,back,pad in ((32,'transparent',0),(180,'#fff',18)):
            page.set_viewport_size({'width':size,'height':size})
            page.set_content(f'<style>body{{margin:0;background:{back};padding:{pad}px}}svg{{display:block;width:{size-2*pad}px;height:{size-2*pad}px}}</style>{LOGO}')
            page.screenshot(path=OUT/f'symbol-{size}.png',omit_background=True)
        browser.close()
if __name__=='__main__': bilder()
