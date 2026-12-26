"""Tata cahaya dramatis Jebakan Wijaya: sorot berkabut, pancaran api dan ledakan, petir, bilah layar lebar, lampu tiap tempat."""
from dunia import H, L, I, B, K, D, ZT
from engine.core import V

EMAS, PUTIH, HIJAU, UNGU, API = (1.25, .82, .42), (1.05, .95, .85), (.75, 1.15, .8), (.7, .55, 1.2), (1.35, .6, .25)


def _t(o, x, y, z):
    return tuple(o + V(x, y, z))


# (mulai, selesai, gelap, sasaran, jari-jari, miring sumber x/z, warna berkas)
SOROT = [
    (0, 3.4, .42, _t(H, 0, 0, 3.4), 4.6, (-7, -6), HIJAU), (3.4, 6.5, .4, _t(H, 0, 0, 16.8), 4.4, (-6, -4), EMAS),
    (15.4, 17.4, .5, _t(I, 0, 0, 8), 5.0, (0, 9), EMAS), (17.4, 19.3, .6, _t(I, 0, 1, -8.6), 3.6, (3, 6), PUTIH), (19.3, 21.15, .55, _t(I, 0, 1, -8.4), 3.6, (-3, 5), UNGU),
    (21.15, 24.3, .4, _t(B, 0, 0, 0), 4.6, (-5, -4), EMAS),
    (42.62, 43.95, .45, _t(H, 0, 0, 4), 4.0, (4, 5), API), (43.95, 47.25, .42, _t(H, 0, 0, 2), 5.6, (0, -6), PUTIH),
    (51.15, 53.1, .3, _t(H, 0, 0, 8), 6.0, (-7, -6), HIJAU), (53.1, 54.3, .56, _t(H, 0, 0, 12), 4.2, (-5, -5), HIJAU), (54.3, 55.6, .3, _t(H, 0, 0, 10), 8.0, (-7, -4), HIJAU),
    (62.05, 64.6, .34, _t(H, 0, 0, 20.5), 4.6, (-5, -4), EMAS), (64.6, 66, .42, _t(H, 0, 0, 3.4), 4.6, (-7, -6), HIJAU),
]
SUAR = [
    (15.62, 15.8, 17.3, _t(I, 0, 4, 14), (1.3, .8, .35), 2.2), (34.46, 34.56, 35.7, _t(D, 0, 4, ZT + 2.5), (1.5, .7, .2), 3.0),
    (60.2, 60.7, 62.0, _t(H, 0, 9, 40), (1.4, .85, .3), 3.0),
]
PETIR = [7.75, 10.35, 12.5, 19.5, 23.24, 45.3, 54.34]
LEBAR = [(53.1, 54.3), (23.2, 24.3)]
# Lampu tiap tempat: (x awal, x akhir, [(posisi, kuat)])
LAMPU = [
    (-150, 150, [(_t(H, -2.9, 4.2, 20.6), .8), (_t(H, 2.9, 4.2, 20.6), .8), (_t(H, -5, 2.6, 2), .55), (_t(H, 5, 2.6, 2), .55)]),
    (150, 450, [(_t(L, 0, 5, 0), .25)]),
    (450, 750, [(_t(I, s * 6.4, 5, z), 1.) for s in (-1, 1) for z in (-9., -2., 5., 12.)]),
    (1050, 1350, [(_t(K, -5.4, 2.2, -2.6), .9), (_t(K, 5.4, 2.2, -2.6), .9)]),
    (1350, 1650, [(_t(D, -7, 3, ZT + 5), 1.2), (_t(D, 7, 3, ZT + 5), 1.2), (_t(D, -20, 10, ZT + 4), 1.4), (_t(D, 20, 10, ZT + 4), 1.4)]),
]
KUAT = (.7, .3, .5, .08, .7, 1.5, .4, .4, .3)                    # per suasana


def lampu():
    s = '    const float KUAT[9]=float[9](%s);\n' % ','.join('%.2f' % x for x in KUAT)
    for a, b, l in LAMPU:
        s += '    if(p.x>%.1f&&p.x<%.1f) {\n' % (a, b)
        for q, k in l:
            s += '        l=%s-p; d2=dot(l,l); s+=%.2f*(.3+.7*max(0.,dot(n,l/sqrt(d2))))/(1.+.045*d2+.0006*d2*d2);\n' % (_v(q), k)
        s += '    }\n'
    return s + '    s*=KUAT[suasana()];'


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
