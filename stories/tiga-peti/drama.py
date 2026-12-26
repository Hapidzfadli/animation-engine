"""Tata cahaya dramatis Tiga Peti: sorot lampu dengan berkas yang terlihat, pancaran dari peti, petir, dan bilah layar lebar.

Semua angka dalam detik narasi dan satuan dunia; diubah menjadi GLSL oleh glsl().
"""
from istana import SC, PX, PY, PZ, tempat
from engine.core import V

W, D = tempat(5, 6), SC + V(-1.2, 0, 4.4)
P3 = (PX[2] + .5, PY, PZ - .3)
# (mulai, selesai, gelap, sasaran, jari-jari, miring sumber x/z, warna berkas)
EMAS, PUTIH, UNGU = (1.25, .82, .42), (1.05, .95, .85), (.62, .62, 1.15)
SOROT = [
    (0, 1.9, .42, (0, 0, 4.7), 3.6, (-.5, 1.2), EMAS), (3.5, 6.6, .5, (0, 0, 4.7), 3.6, (-.5, 1.2), EMAS), (63.45, 65.1, .42, (0, 0, 4.7), 3.6, (-.5, 1.2), EMAS),
    (6.6, 8.75, .4, (0, PY, PZ), 4.6, (4, 3), EMAS), (8.75, 12.95, .52, (0, PY, PZ), 4.0, (4, 3), EMAS), (12.95, 14.2, .35, (-1.2, PY, 0), 5.5, (4, 3), EMAS),
    (14.2, 15.62, .62, (5.7, PY, -2.3), 2.3, (-3, 2), EMAS), (15.62, 18.1, .58, P3, 3.8, (-4, 3), EMAS), (18.1, 20.72, .42, (2.0, PY, -2.6), 5.4, (-4, 3), EMAS),
    (20.72, 22.72, .34, (0, 0, .8), 4.4, (0, -3), EMAS), (22.72, 24.45, .34, (0, 0, 13), 6.2, (-4, -3), EMAS), (24.45, 28.45, .55, (-1.1, PY, -2.2), 3.2, (4, 3), EMAS),
    (28.45, 31.3, .42, tuple(SC + V(-1.4, 0, 0)), 5.5, (-5, 3), PUTIH), (31.3, 32.6, .5, tuple(SC + V(-1.3, 0, 2.4)), 5.4, (-1, 3), PUTIH), (32.6, 34.05, .52, tuple(SC + V(3.4, 0, 5.0)), 4.6, (-2, 3), PUTIH), (34.05, 36.85, .3, tuple(SC + V(0, 3, -8)), 14., (-4, 6), PUTIH),
    (36.85, 37.9, .55, tuple(D + V(.6, 0, 0)), 2.9, (-4, 2), PUTIH), (37.9, 40.85, .62, tuple(W + V(.8, 0, 0)), 2.7, (-3, 3), PUTIH), (40.85, 42.05, .58, tuple(D + V(.8, 0, 0)), 2.9, (-4, 2), PUTIH),
    (42.05, 43.65, .4, (0, PY, PZ), 4.6, (4, 3), EMAS), (43.65, 45.6, .5, (-2.7, PY, PZ + .3), 2.9, (4, 3), EMAS), (45.6, 47.4, .5, (1.1, PY, PZ), 3.4, (-4, 3), EMAS),
    (47.4, 50.95, .45, (1.6, PY, -1.7), 3.6, (-4, 3), PUTIH), (50.95, 53.35, .3, (0, 0, 14), 6., (4, -3), UNGU),
    (53.35, 55.6, .5, (0, 0, 4.7), 3.6, (-.5, 1.2), EMAS), (55.6, 57.9, .66, (0, PY, PZ - .5), 3.0, (3, 3), EMAS), (57.9, 59.68, .42, (0, 0, 4.7), 3.6, (4, -3), EMAS),
    (59.68, 60.95, .5, (-3.4, PY, PZ), 3.5, (4, 3), EMAS), (60.95, 63.45, .34, (0, 0, 12.8), 6.4, (-4, -3), EMAS),
]
# Pancaran dari benda: (mulai, puncak, selesai, tempat, warna, kuat)
PETI1, PETI2 = (PX[0], PY + 1.6, PZ), (0, PY + 1.5, PZ + .5)
SUAR = [
    (9.9, 10.1, 11.2, PETI1, (1., .62, .15), .75), (16.25, 17.0, 17.3, (PX[2], PY + 1.4, PZ + .4), (1., .66, .22), .7),
    (38.3, 39.4, 41.0, tuple(W + V(0, 1.6, .2)), (1., .66, .18), .75), (54.05, 54.2, 55.6, PETI2, (.2, 1., .45), .7),
    (55.7, 56.45, 56.75, PETI2, (1., .66, .2), 1.5), (59.76, 59.95, 60.75, PETI1, (1., .62, .15), .8),
]
PETIR = [.2, 1.36, 3.45, 14.68, 27.58, 47.45, 51.0, 52.68, 63.5]     # selalu jatuh di ketukan cerita, berjauhan
LEBAR = [(20.72, 22.72), (55.6, 57.9)]                             # bilah hitam sinema


def bingkai(a):
    """Bidikan berganti di awal frame; cahaya harus ikut berganti di frame yang sama."""
    return (round(a * 30) - .5) / 30


def _v(p):
    return 'vec3(%.3f,%.3f,%.3f)' % tuple(p)


def glsl():
    s = 'float gelap=0.,rad=1.; vec3 sas=vec3(0.),sum=vec3(0.,1.,0.),wrn=vec3(0.);\nvoid sorot(){\n gelap=0.;\n'
    for a, b, g, p, r, (x, z), w in SOROT:
        s += ' if(sec>=%.3f&&sec<%.3f){gelap=%.3f;sas=%s;rad=%.2f;sum=%s;wrn=%s;return;}\n' % (bingkai(a), bingkai(b), g, _v(p), r, _v((p[0] + x, p[1] + 13.5, p[2] + z)), _v(w))
    s += '}\nfloat petir(){float d,s=0.;\n'
    for a in PETIR:
        s += ' d=sec-%.3f; if(d>=0.&&d<.6)s+=exp(-d*9.);\n' % a
    s += ' return s;}\nfloat bilah(){return max(0.,%s);}\n' % '+'.join('smoothstep(%.3f,%.3f,sec)*step(sec,%.3f)' % (a, a + .22, bingkai(b)) for a, b in LEBAR)
    s += 'vec3 suar(vec3 p,vec3 n,vec3 o,vec3 d,float L,out vec3 kabut){vec3 c=vec3(0.),q,l; float u,b,h; kabut=vec3(0.);\n'
    for a, m, b, p, w, k in SUAR:
        s += (' if(sec>%.3f&&sec<%.3f){u=%.3f*smoothstep(%.3f,%.3f,sec)*(1.-smoothstep(%.3f,%.3f,sec))*(.92+.08*sin(sec*31.)); q=%s; l=q-p;'
              ' c+=%s*u*(.35+.65*max(0.,dot(n,normalize(l))))*1.6/(1.+.5*dot(l,l));'
              ' b=dot(q-o,d); h=max(.35,length(q-o-d*b)); kabut+=%s*u*.16*(atan((L-b)/h)+atan(b/h))/h;}\n') % (a, b, k, a, m, m + .6 * (b - m), b, _v(p), _v(w), _v(w))
    return s + ' return c;}\n' + BERKAS


BERKAS = '''
float dalamSorot(vec3 p){
    vec3 a=normalize(sas-sum); float H=length(sas-sum), h=dot(p-sum,a), r=length(p-sum-a*h);
    return (1.-smoothstep(.78,1.08,r/(rad*mix(.34,1.,clamp(h/H,0.,1.25)))))*step(0.,h);
}
vec3 berkas(vec3 o,vec3 d,float L){                             // berkas cahaya di udara berdebu
    float s=0.; L=min(L,34.); float j=hash(floor(d.xy*900.)+floor(d.zz*700.));
    for(int i=0;i<18;i++){
        float x=L*(float(i)+j)/18.; vec3 q=o+d*x;
        float m=dalamSorot(q);
        if(m>0.) s+=m*(.55+.9*noise(q.xy*.7+q.zz*.5+vec2(sec*.25,-sec*.4)))*smoothstep(1.5,5.,x)*(.45+.55*smoothstep(sas.y,sum.y,q.y));
    }
    return wrn*s*L/18.;
}
float layar(vec3 p){vec4 q=vp*vec4(p,1.); return q.y/max(.001,q.w);}
vec3 sinema(vec3 c,vec3 p,float kontras){
    vec4 q=vp*vec4(p,1.); vec2 u=q.xy/max(.001,q.w);
    c*=1.-.34*gelap*smoothstep(.55,1.5,length(u*vec2(.8,.95)));
    if(kontras>0.) {float l=dot(c,vec3(.2126,.7152,.0722));
        c=mix(c,c*c*(3.-2.*min(c,vec3(1.)))*1.02,kontras*step(l,1.));}        // kontras: gelap lebih dalam, terang utuh
    return mix(c,vec3(.012,.008,.02),step(1.-.17*bilah(),abs(u.y))*step(.001,bilah()));
}
vec3 dramatis(vec3 c,int k,vec3 p,vec3 n,bool nyala){
    sorot(); vec3 o=eye,d=p-eye; float L=length(d); d/=L; vec3 kb;
    float m=dalamSorot(p);
    vec3 su=suar(p,n,o,d,L,kb);
    vec3 redup=k<20?vec3(.78,.74,.89):vec3(.36,.33,.60);
    if(!nyala){
        c*=mix(vec3(1.),mix(redup,k<20?vec3(1.02,.99,.95):vec3(1.12,1.08,1.),m),gelap/.6);
        if(k==4){                                                // cahaya tepi hangat di pipi, wajah tidak silau
            float nv=dot(n,-d);
            c*=mix(1.,.955,smoothstep(.36,.56,nv)); c+=vec3(.34,.25,.14)*smoothstep(.12,.18,nv)*(1.-smoothstep(.29,.38,nv));
        }
        c+=c*su*(k<20?.3:1.3);
        c*=1.+petir()*(k<20?.12:.5)*vec3(.8,.95,1.5);
    }
    c+=berkas(o,d,L)*gelap*.05+kb*(k<20?.45:1.);
    return sinema(c,p,k<20?0.:.3);
}
'''
