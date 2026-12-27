"""Manus (json) -> färdiga bilder i samma 3D-stil som videorna.  python3 gor_bild.py manus.json ut/namn
{"format":"inlagg|story","bilder":[{"typ":"stampla","ton":"mork|ljus|teal","rubrik":"Rad ett|*Rad två*","text":"kort text"}]}"""
import json,sys,os,base64
TYPER={'stampla','kvitto','liggare','schema','dag','mitt','narvaro','franvaro','lon','lonekorning','slut'}
def kolla(m):
    b=m.get('bilder') or []; assert m.get('format') in('inlagg','story'),'format måste vara inlagg eller story'
    assert 1<=len(b)<=(1 if m['format']=='story' else 6),'fel antal bilder'
    for x in b:
        assert x['typ'] in TYPER,'Okänd bild: '+str(x['typ']); assert x.get('ton','mork') in('mork','ljus','teal'),'Okänd ton'
        d=x['rubrik'].split('|'); assert len(d)<=2 and all(0<len(y.strip('*'))<=22 for y in d),'rubrik: högst 2 rader à 22 tecken'; assert len(x.get('text',''))<=110,'text: högst 110 tecken'
if __name__=='__main__':
    m=json.load(open(sys.argv[1])); ut=sys.argv[2]; kolla(m); os.makedirs(os.path.dirname(ut) or '.',exist_ok=True)
    from playwright.sync_api import sync_playwright; import skarmar
    with sync_playwright() as p:
        w=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); bi=skarmar.rita(w); g=w.new_page()
        g.set_content(f'<style>{skarmar.typsnitt()}</style><body></body>'); g.add_script_tag(path='scen.min.js')
        g.evaluate('([a,b])=>starta(a,b)',[{'scener':[{**x,'langd':5} for x in m['bilder']]},bi])
        for i in range(len(m['bilder'])): open(f'{ut}-{i+1}.jpg','wb').write(base64.b64decode(g.evaluate('([i,s])=>bild(i,s)',[i,m['format']=='story']).split(',')[1]))
    print('klar',len(m['bilder']),'bilder')
