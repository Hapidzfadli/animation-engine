"""Rakit klip uji: frame Blender + suara + subtitle + label. python rakit.py keluar.mp4"""
import sys,json,subprocess,numpy as np,cv2 as cv
E=str(__import__('pathlib').Path(__file__).resolve().parents[3]); sys.path.insert(0,E)
from engine.export import caption,watermark
SR=48000; FPS=30; AD=[('hook',104,0.,.86),('armada',100,10.15,.86),('wijaya',90,46.,.86)]
W=json.load(open(E+'/stories/jebakan-wijaya/words.json')); rn=np.random.default_rng(4)
def baca(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
G=E+'/sfx/gen/'; T=sum(a[1] for a in AD)/FPS; n=round(T*SR); mix=np.zeros((n,2)); suara=np.zeros((n,2)); v=baca(E+'/stories/jebakan-wijaya/voice.mp3')
def tepi(x,a,b): x=x.copy(); a=int(a*SR); b=int(b*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; return x
def taruh(b,x,t,g):
    i=round(t*SR); x=x[max(0,-i):]; i=max(i,0); m=min(len(x),n-i)
    if m>0: b[i:i+m]+=x[:m]*g
def pita(det,lo,hi):
    X=np.fft.rfft(rn.normal(size=(int(det*SR),2)),axis=0); f=np.fft.rfftfreq(int(det*SR),1/SR)[:,None]; y=np.fft.irfft(X/(1+(lo/np.maximum(f,1))**4)**.5/(1+(f/hi)**4)**.5,axis=0); return y/np.abs(y).max()
KATA=[]; t0=0.; AW=[]
for (nm,N,a,_),ak in zip(AD,(3.40,13.42,48.905)):
    AW.append(t0); taruh(suara,tepi(v[int(a*SR):int(ak*SR)],.01,.03),t0,1.); KATA.append([dict(w=x['w'],s=x['s']-a,e=x['e']-a) for x in W if x['s']>=a and x['s']<ak-.05]); t0+=N/FPS
A,B,C=AW; g=lambda f:baca(G+f+'.wav')
taruh(mix,tepi(g('wijaya/musik')[:n+SR],.02,.02),0,.30)
hut=pita(3.6,1800,7000); taruh(mix,tepi(hut,.02,.2),A,.05)
for k in range(5): taruh(mix,g('wijaya/derap')[:int(.35*SR)],A+.12+k*.42,.10)
desis=pita(.55,500,5000)*np.hanning(int(.55*SR))[:,None]
for t,q in((1.42,.20),(1.58,.24),(1.72,.16)): taruh(mix,desis,A+t-.1,q)
daun=pita(1.3,2500,11000)*(np.exp(-np.linspace(0,5,int(1.3*SR)))*np.abs(np.sin(np.linspace(0,60,int(1.3*SR)))+.6))[:,None]; taruh(mix,daun,A+1.60,.22)
taruh(mix,g('wijaya/teriak'),A+1.60,.32); taruh(mix,g('peti/dentum'),A+1.62,.5); taruh(mix,g('wijaya/besi'),A+2.05,.22)
hj=pita(3.5,900,9000)+.8*pita(3.5,60,260); taruh(mix,tepi(hj,.06,.12),B-.12,.15); om=g('wijaya/ombak'); taruh(mix,om,B+.05,.30); taruh(mix,om,B+1.7,.25)
taruh(mix,g('peti/guntur'),B+34/30,.55); taruh(mix,g('peti/guntur'),B+77/30,.45)
taruh(mix,tepi(pita(3.2,1800,6000),.1,.3),C,.018); taruh(mix,g('wijaya/gong'),C+.02,.30); taruh(mix,g('wijaya/denting'),C+1.45,.22)
sb=np.sqrt(np.convolve((suara**2).mean(1),np.ones(4800)/4800,'same')); duck=1-.45*np.clip(sb/.06,0,1); duck=np.convolve(duck,np.ones(3600)/3600,'same')
out=tepi(suara+mix*duck[:,None],.004,.12); out.astype('f4').tofile('out/m.f32')
if __name__=='__main__' and len(sys.argv)>1:
    IN=['-f','f32le','-ac','2','-ar',str(SR),'-i','out/m.f32']
    r=subprocess.run(['ffmpeg','-hide_banner',*IN,'-af','loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; J=json.loads(r[r.rindex('{'):]); print({k:J[k] for k in('input_i','input_tp')})
    af=f"volume={-14-float(J['input_i']):.2f}dB,alimiter=limit=0.80:level=false:attack=3:release=60"
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(FPS),'-i','-',*IN,'-af',af,'-c:v','libx264','-preset','slow','-crf','15','-maxrate','30000k','-bufsize','40000k','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    for (nm,N,a,y),K in zip(AD,KATA):
        for f in range(1,N+1):
            im=cv.imread(f'f/{nm}/{f:04d}.png'); assert im is not None and im.shape==(1920,1080,3),(nm,f); caption(im,(f-1)/FPS,K,y,('Mongol','tanpa','senjata','Kubilai','Jawa','Boleh')); watermark(im,'PZClip'); p.stdin.write(im.tobytes())
    p.stdin.close(); print('kode',p.wait())
