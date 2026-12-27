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
