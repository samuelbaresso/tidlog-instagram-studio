"""Manus (json) -> färdiga bilder i samma 3D-stil som videorna.  python3 gor_bild.py manus.json ut/namn
{"format":"inlagg|story","bilder":[{"typ":"stampla","ton":"mork|ljus|teal","rubrik":"Rad ett|*Rad två*","text":"kort text"}]}"""
import json,sys,os,base64
from skarmar import FOTON
LAYOUT={'3d','foto','fraga','delad','lista','narbild','fotoskarm'}; MED_FOTO={'foto','fraga','delad','lista','fotoskarm'}
TYPER={'stampla','kvitto','liggare','schema','dag','mitt','ansokan','ledigt','glomd','narvaro','franvaro','lon','lonekorning','slut'}
def kolla(m):
    b=m.get('bilder') or []; assert m.get('format') in('inlagg','story'),'format måste vara inlagg eller story'
    assert 1<=len(b)<=(1 if m['format']=='story' else 6),'fel antal bilder'
    for x in b:
        l=x.setdefault('layout','3d'); assert l in LAYOUT,'Okänd layout: '+str(l)
        if l in('foto','fraga','delad','lista'): x['typ']='foto'
        else: assert x['typ'] in TYPER,'Okänd bild: '+str(x['typ'])
        assert l not in MED_FOTO or str(x.get('foto')) in FOTON,'Foto saknas eller är okänt'
        if l not in MED_FOTO: x.pop('foto',None)
        assert l!='lista' or (2<=len(x.get('punkter') or [])<=4 and all(len(p)<=60 for p in x['punkter'])),'lista: 2-4 punkter à högst 60 tecken'
        assert x.get('ton','mork') in('mork','ljus','teal'),'Okänd ton'
        d=x['rubrik'].split('|'); assert len(d)<=2 and all(0<len(y.strip('*'))<=22 for y in d),'rubrik: högst 2 rader à 22 tecken'; assert len(x.get('text',''))<=110,'text: högst 110 tecken'
if __name__=='__main__':
    m=json.load(open(sys.argv[1])); ut=sys.argv[2]; kolla(m); os.makedirs(os.path.dirname(ut) or '.',exist_ok=True)
    from playwright.sync_api import sync_playwright; import skarmar
    with sync_playwright() as p:
        w=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); bi=skarmar.rita(w); bi['foton']=skarmar.foton(m['bilder']); g=w.new_page()
        g.set_content(f'<style>{skarmar.typsnitt()}</style><body></body>'); g.add_script_tag(path='scen.min.js')
        g.evaluate('([a,b])=>starta(a,b)',[{'scener':[{**x,'langd':5} for x in m['bilder']]},bi])
        for i in range(len(m['bilder'])): open(f'{ut}-{i+1}.jpg','wb').write(base64.b64decode(g.evaluate('([i,s])=>bild(i,s)',[i,m['format']=='story']).split(',')[1]))
    print('klar',len(m['bilder']),'bilder')
