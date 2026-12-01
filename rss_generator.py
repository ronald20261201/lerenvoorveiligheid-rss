import html, re, requests
from datetime import datetime
from email.utils import format_datetime
from urllib.parse import urljoin
from xml.etree.ElementTree import Element, SubElement, ElementTree

SOURCE='https://www.lerenvoorveiligheid.nl/nieuws'
OUT='public/rss.xml'
headers={'User-Agent':'Mozilla/5.0 (compatible; lerenvoorveiligheid-rss/1.0; +https://github.com/ronald20261201/lerenvoorveiligheid-rss)','Accept':'text/html,application/xhtml+xml'}
r=requests.get(SOURCE,headers=headers,timeout=30); r.raise_for_status(); page=r.text
pat=re.compile(r'<a[^>]+href=["\'](?P<href>/nieuws/[^"\'#?]+)["\'][^>]*>(?P<title>.*?)</a>',re.I|re.S)
items=[]; seen=set()
for m in pat.finditer(page):
    url=urljoin(SOURCE,m.group('href'))
    if url in seen: continue
    title=html.unescape(re.sub(r'<[^>]+>',' ',m.group('title'))); title=re.sub(r'\s+',' ',title).strip()
    if not title: continue
    seen.add(url); nearby=page[m.end():m.end()+2500]
    text=html.unescape(re.sub(r'<[^>]+>',' ',nearby)); text=re.sub(r'\s+',' ',text).strip()
    dm=re.search(r'(\d{2}-\d{2}-\d{4})\s*\|\s*(\d{1,2}:\d{2})',text)
    summary=(text[:dm.start()] if dm else text[:500]).strip(); dt=None
    if dm:
        try: dt=datetime.strptime(dm.group(1)+' '+dm.group(2),'%d-%m-%Y %H:%M').astimezone()
        except ValueError: pass
    items.append((title,url,summary,dt))
if not items: raise RuntimeError('Geen nieuwsitems gevonden; paginavorm of toegang is gewijzigd.')
rss=Element('rss',version='2.0'); ch=SubElement(rss,'channel')
SubElement(ch,'title').text='Leren voor Veiligheid - Nieuws'; SubElement(ch,'link').text=SOURCE
SubElement(ch,'description').text='Onofficiele RSS-feed van de nieuwspagina van Leren voor Veiligheid.'; SubElement(ch,'language').text='nl-NL'
for title,url,summary,dt in items:
    it=SubElement(ch,'item'); SubElement(it,'title').text=title; SubElement(it,'link').text=url; SubElement(it,'guid',isPermaLink='true').text=url
    if summary: SubElement(it,'description').text=summary
    if dt: SubElement(it,'pubDate').text=format_datetime(dt)
ElementTree(rss).write(OUT,encoding='utf-8',xml_declaration=True)
print(f'{len(items)} items naar {OUT}')
