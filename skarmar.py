"""Riktiga skärmbilder ur TidLog (demoenheten Bistro Exempel, påhittade personer och belopp).
Inget här är ritat för hand. Bilderna är fotograferade i en lokal TidLog och ska bytas ut när systemet ändras."""
import base64,glob,os,json
H=os.path.dirname(os.path.abspath(__file__))
def _b(f): return base64.b64encode(open(f,'rb').read()).decode()
def typsnitt():
    import re
    return ''.join(f'@font-face{{font-family:PJ;font-weight:{re.search(r"([0-9]+)",os.path.basename(f))[1]};src:url(data:font/ttf;base64,{_b(f)})}}' for f in sorted(glob.glob(H+'/typsnitt/pjs*.ttf')))
def rita(_=None):
    ut={os.path.basename(f)[:-4]:'data:image/jpeg;base64,'+_b(f) for f in glob.glob(H+'/skarmar/*.jpg')}
    return {'bilder':ut,'matt':json.load(open(H+'/skarmar/skarmar.json'))}

FOTON=json.load(open(H+'/foton.json'))
def foton(lista):
    """Foton från Pexels (fri licens). Hämtas när bilden byggs; bara numren ligger i projektet."""
    import urllib.request,time
    ut={}
    for i in {str(x['foto']) for x in lista if x.get('foto')}:
        prov=os.environ.get('PROVFOTO')
        if prov: ut[i]='data:image/jpeg;base64,'+_b(prov); continue
        u=f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&fit=crop&w=1300&h=2200'
        for n in range(4):
            try: d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read(); assert len(d)>20000; break
            except Exception as e:
                if n==3: raise SystemExit(f'Fotot {i} gick inte att hämta: {e}')
                time.sleep(5*(n+1))
        ut[i]='data:image/jpeg;base64,'+base64.b64encode(d).decode()
    return ut
