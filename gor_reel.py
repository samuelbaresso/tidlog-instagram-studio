"""Manus (json) -> färdig Reel med röst, 3D och ljud.  python3 gor_reel.py manus/x.json ut/x.mp4"""
import json,sys,base64,subprocess,os,re,warnings; warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf
from multiprocessing import Process
from skarmar import FOTON
# Utan detta visar vissa spelare filmen med utbrända ljusa färger (jpeg har fullt omfång, video har begränsat)
FARG=['-vf','scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
FPS=30; SR=44100; TYPER={'stampla','kvitto','liggare','schema','dag','mitt','ansokan','ledigt','glomd','narvaro','franvaro','lon','lonekorning','slut','foto'}
UTTAL=[(r'\btidlog\.se\b','tidlogg punkt se'),(r'\btidlog\b','tidlogg'),(r'\bVAB\b','vabb'),(r'\bAGI\b','a g i'),(r'\bOB\b','o b')]
def kolla(sp):
    q=sp.get('scener') or []; assert 3<=len(q)<=8,'3-8 scener krävs'; assert q[-1]['typ'] in('slut','foto'),'Sista scenen måste vara slut eller foto'
    for x in q:
        assert x['typ'] in TYPER,'Okänd scen: '+str(x['typ']); assert x['typ']!='foto' or x.get('foto'),'Fotoscen saknar foto'; assert not x.get('foto') or str(x['foto']) in FOTON,'Okänt foto'; assert 3<=len(x['tal'])<=170,'tal måste vara 3-170 tecken'; d=x['rubrik'].split('|'); assert len(d)<=2 and all(len(y.strip('*'))<=22 for y in d),'rubrik: högst 2 rader à 22 tecken'
def saga(x):
    """ElevenLabs. Nyckeln läses bara från miljövariabeln och skrivs aldrig ut."""
    import urllib.request,urllib.error,time
    url=os.environ.get('ELEVEN_URL','https://api.elevenlabs.io')+'/v1/text-to-speech/'+os.environ.get('ELEVEN_ROST','tPrL2xYfkQnwJhHMMdRM')+'?output_format=mp3_44100_128'
    d=json.dumps({'text':x,'model_id':os.environ.get('ELEVEN_MODELL','eleven_v4'),'language_code':'sv'}).encode()
    for i in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,d,{'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'}),timeout=90).read(); break
        except urllib.error.HTTPError as e:
            if e.code not in(429,500,502,503) or i==2: sys.exit(f'ElevenLabs svarade {e.code}: '+e.read().decode(errors='replace')[:300])
            time.sleep(4*(i+1))
    p=subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ac','1','-ar',str(SR),'-'],input=r,capture_output=True,check=True); return np.frombuffer(p.stdout,np.float32).astype(float),SR
def provton(x):
    """Bara för teknisk provkörning: en svag ton i stället för tal."""
    n=int(SR*max(1.5,len(re.sub(r'\[[^\]]*\]','',x))/16)); return np.sin(np.arange(n)*2*np.pi*220/SR)*.05,SR
LUGNA={'curious','warmly','friendly'}
def ton(x):
    """Tomas 2026-12-27: aldrig överdrivet glad eller tillgjord röst. Bara lugna anvisningar släpps igenom, allt annat blir vänligt."""
    return re.sub(r'\[([^\]]*)\]',lambda m:m[0] if m[1].strip().lower() in LUGNA else '[friendly]',x).replace('!','.')
def tala(sp):
    if os.environ.get('PROVROST')=='true': rost=provton
    elif os.environ.get('ELEVENLABS_API_KEY'): rost=saga
    else: sys.exit('ELEVENLABS_API_KEY saknas. Ingen video görs med robotröst.')
    t=0; ut=[]
    for i,q in enumerate(sp['scener']):
        x=ton(q['tal'])
        for a,b in UTTAL: x=re.sub(a,b,x,flags=re.I)
        s,sr=rost(x); z=np.where(abs(s)>.012)[0]; assert len(z),'Tyst ljud'; s=s[max(0,z[0]-int(.03*sr)):z[-1]+int(.08*sr)]
        s=np.interp(np.arange(int(len(s)*SR/sr))*sr/SR,np.arange(len(s)),s); d=len(s)/SR; q['langd']=round(max(2.4,d+(.42 if i else .6)+(1.3 if q is sp['scener'][-1] else 0)),3); ut.append((t+(.45 if i==0 else .26),s)); q['start']=t; t+=q['langd']
    return ut,t
def ljud(sp,tal,T,fil):
    n=int(T*SR); t=np.arange(n)/SR; m=np.zeros(n); R=np.random.default_rng(4); f=lambda k:220*2**(k/12)
    ack=[[-12,-5,0,4,11],[-15,-3,0,4,7],[-10,-3,2,5,9],[-17,-5,-1,2,7]]; b=60/104
    for i in range(int(T/(4*b))+1):
        a=int(i*4*b*SR); L=int(4.6*b*SR); u=np.arange(L)/SR; e=np.minimum(1,u/.5)*np.minimum(1,(L/SR-u)/.7); p=sum(np.sin(2*np.pi*f(k)*u+.6*np.sin(2*np.pi*f(k)*1.003*u))+.4*np.sin(2*np.pi*f(k)*.5*u) for k in ack[i%4])*e*.032; q=p[:max(0,n-a)]; m[a:a+len(q)]+=q
        for j in range(16):
            a=int((i*4+j/4)*b*SR); k=ack[i%4][[1,2,3,4,2,3,4,3][j%8]]+12; u=np.arange(int(.45*SR))/SR; p=(np.sin(2*np.pi*f(k)*u)+.35*np.sin(4*np.pi*f(k)*u))*np.exp(-u*9)*(.05 if j%4 else .075); q=p[:max(0,n-a)]; m[a:a+len(q)]+=q
        for j in range(4):
            a=int((i*4+j)*b*SR); u=np.arange(int(.28*SR))/SR; p=np.sin(2*np.pi*(46*u+22*(1-np.exp(-u*32))/8))*np.exp(-u*13)*.24; q=p[:max(0,n-a)]; m[a:a+len(q)]+=q
            a=int((i*4+j+.5)*b*SR); h=np.diff(R.normal(0,1,int(.06*SR)+1))*np.exp(-np.arange(int(.06*SR))/SR*70)*.022; q=h[:max(0,n-a)]; m[a:a+len(q)]+=q
    for q in sp['scener'][1:]:
        a=int(max(0,q['start']-.12)*SR); L=int(.75*SR); u=np.linspace(0,1,L); w=R.normal(0,1,L); w=np.cumsum(w-w.mean()); w=w-np.convolve(w,np.ones(90)/90,'same'); w=w/abs(w).max()*np.sin(np.pi*u)**2*.17; z=w[:max(0,n-a)]; m[a:a+len(z)]+=z
    r=np.zeros(n)
    for a,s in tal: a=int(a*SR); s=s/abs(s).max()*.86; s=s[:n-a]; r[a:a+len(s)]+=s
    env=np.convolve((abs(r)>.02).astype(float)[::441],np.ones(28)/28,'same'); env=np.interp(t,np.arange(len(env))*441/SR,np.minimum(1,env*2.4)); m*=1-.58*env; m*=np.minimum(1,t/.25)*np.minimum(1,(T-t)/1.1)
    d=int(.011*SR); V=r+m; H=r+np.concatenate([np.zeros(d),m[:-d]])*.92; X=np.stack([V,H],1); X=np.tanh(X*1.1)*.92; sf.write(fil,X,SR)
FOTODATA={}
def del_(sp,a,b,fil):
    from playwright.sync_api import sync_playwright; import skarmar
    with sync_playwright() as p:
        w=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); bi=skarmar.rita(w); bi['foton']=FOTODATA; g=w.new_page(); g.set_content(f'<style>{skarmar.typsnitt()}</style><body></body>'); g.add_script_tag(path='scen.min.js'); g.evaluate('([a,b])=>starta(a,b)',[sp,bi])
        f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-',*FARG,'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),fil],stdin=subprocess.PIPE)
        for i in range(a,b): f.stdin.write(base64.b64decode(g.evaluate('t=>ruta(t)',i/FPS).split(',')[1]))
        f.stdin.close(); assert f.wait()==0
if __name__=='__main__':
    sp=json.load(open(sys.argv[1])); ut=sys.argv[2]; os.makedirs(os.path.dirname(ut) or '.',exist_ok=True); kolla(sp); import skarmar; FOTODATA.update(skarmar.foton(sp['scener'])); tal,T=tala(sp); N=int(T*FPS); T=N/FPS; b=ut[:-4]; ljud(sp,tal,T,b+'.wav'); print('längd',round(T,1),'s',flush=True)
    if len(sys.argv)>3: sys.exit()
    k=max(1,min(4,os.cpu_count() or 1)); g=[N*i//k for i in range(k+1)]; P=[Process(target=del_,args=(sp,g[i],g[i+1],f'{b}_{i}.mp4')) for i in range(k)]; [p.start() for p in P]; [p.join() for p in P]; assert all(p.exitcode==0 for p in P)
    open(b+'.txt','w').write(''.join(f"file '{os.path.basename(b)}_{i}.mp4'\n" for i in range(k)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',b+'.txt','-i',b+'.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',b+'.tmp.mp4'],check=True); os.replace(b+'.tmp.mp4',ut)
    for i in range(k): os.remove(f'{b}_{i}.mp4')
    os.remove(b+'.txt'); os.remove(b+'.wav'); print('klar',ut)
