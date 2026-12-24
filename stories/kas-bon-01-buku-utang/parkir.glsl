// Agen Kas Bon ep 1: parkiran sore cerah. Material 150-199 permukaan, 200-215 menyala, 230-255 warna & pakaian.
void deform(inout vec3 p, inout vec3 n) {}
const vec3 SURYA = vec3(-.52,.62,.585);
float beku() {return smoothstep(21.75,22.0,sec)*(1.-smoothstep(30.45,30.55,sec));}
float andai() {return step(30.5,sec)*(1.-smoothstep(33.35,33.6,sec));}

float puff(vec2 p,vec2 c,vec2 r) {return length((p-c)/r);}
vec3 suasana(vec3 c) {
    // Dunia membeku: biru dingin; "kalau pilih A": sepia. Tokoh dan kartu tidak ikut.
    float l = dot(c,vec3(.25,.6,.15));
    c = mix(c, mix(vec3(l),c,.35)*vec3(.62,.8,1.25), .8*beku());
    return mix(c, mix(vec3(l),c,.3)*vec3(1.2,.98,.7), .8*andai());
}
vec3 siang(vec3 d) {
    float h = max(0.,d.y);
    vec3 c = mix(vec3(1.2,.93,.68), vec3(.45,.8,.98), smoothstep(.0,.3,h));
    c = mix(c, vec3(.08,.42,.88), smoothstep(.26,.8,h));
    vec2 p = d.xz/max(.1,d.y)*.18;
    float cloud = min(puff(p,vec2(-.42,.18),vec2(.26,.09)), puff(p,vec2(-.3,.24),vec2(.12,.11)));
    cloud = min(cloud, puff(p,vec2(.34,-.3),vec2(.24,.12)));
    cloud = min(cloud, puff(p,vec2(.46,-.24),vec2(.12,.1)));
    cloud = min(cloud, puff(p,vec2(-.1,-.62),vec2(.3,.07)));
    cloud = min(cloud, puff(p,vec2(.05,.55),vec2(.22,.08)));
    cloud = min(cloud, puff(p,vec2(-.55,-.2),vec2(.16,.1)));
    cloud += .07*(noise(p*4.)-.5);
    vec3 cumulus = mix(vec3(1.2,1.04,.92), vec3(.95,.9,.96), smoothstep(.8,.95,cloud));
    c = mix(c, cumulus, (1.-smoothstep(.97,1.01,cloud))*smoothstep(.04,.14,h));
    float sd = length(d-normalize(SURYA));
    c += vec3(1.,.75,.45)*(.45*exp(-sd*5.)+.6*(1.-smoothstep(.05,.054,sd)));
    return suasana(c);
}
#define sky siang

vec3 warna5(int i) {
    return i==0?vec3(.96,.25,.36):i==1?vec3(.12,.66,.92):i==2?vec3(1.,.78,.12):i==3?vec3(.26,.8,.46):vec3(.62,.38,.94);
}
vec3 dasar(int k, vec3 p, vec3 n, float a) {
    if(k>=230&&k<235) return warna5(k-230);
    // Pakaian (busana.py)
    if(k==240) return vec3(.055,.06,.085)*(.9+.1*sin(p.x*70.+p.z*70.));
    if(k==241) return vec3(1.,.6,.1);
    if(k==242) return vec3(.97,.955,.93);
    if(k==243) return vec3(.84,.08,.14);
    if(k==244) return vec3(1.,.42,.05);
    if(k==245) return vec3(.95,.3,.55);
    if(k==246) return vec3(.98,.97,.99);
    if(k==249) return vec3(.2,.5,.85);
    if(k==250) return vec3(.98,.97,.95);
    if(k==252) return vec3(.93,.93,.95);
    if(k==253) return vec3(.78,.5,.26);
    if(k==254) return vec3(.87,.14,.18);
    if(k==255) return vec3(.1,.55,.38);
    if(k==251) return vec3(.14,.62,.55);
    if(k==150) {                                                // aspal, garis parkir, panah
        vec3 c = mix(vec3(.3,.33,.41), vec3(.25,.27,.35), noise(p.xz*.11));
        c += (noise(p.xz*1.9)-.5)*.045 + (hash(floor(p.xz*22.))-.5)*.03;
        float g = 0.;
        float ax = abs(p.x);
        if(p.x<100.) {
            if(p.z<8.&&p.z>-104.) {
                g = max(g, step(abs(ax-4.7),.09)*step(p.z,-16.));
                g = max(g, step(abs(ax-4.7),.09)*step(-16.,p.z)*step(.45,fract(p.z*.45)));
                if(p.z<-1.) g = max(g, step(abs(fract((p.z+25.7)/4.6)-.5),.018)*step(4.7,ax)*step(ax,12.6));
                vec2 q = vec2(p.x, mod(p.z,17.)-6.);              // panah arah keluar
                g = max(g, step(abs(q.x),.13)*step(abs(q.y),1.3)*step(p.z,-18.));
                g = max(g, step(abs(q.x),.62-(q.y-1.2)*.62)*step(1.2,q.y)*step(q.y,2.2)*step(p.z,-18.));
            }
        }
        return mix(c, vec3(.95,.92,.84), g*(.75+.25*noise(p.xz*2.)));
    }
    if(k==151) return vec3(.22,.24,.3)+step(abs(p.z-13.5),.1)*step(.4,fract(p.x*.25))*vec3(.7,.66,.4);
    if(k==152) return vec3(.74,.73,.72)*(.93+.1*noise(p.xz*1.3+p.y));
    if(k==155) return mix(vec3(.5,.26,.12), vec3(.84,.54,.28), .5+.25*sin(p.y*3.+p.x*1.7+p.z*2.3)+.1*sin(p.y*40.+p.x*9.));
    if(k==156) return vec3(.16,.17,.21);
    if(k==157) return vec3(.78,.82,.88);
    if(k==158) return vec3(1.,.72,.16);
    if(k==159) return vec3(1.,.96,.88);
    if(k==160) return vec3(.055,.055,.075);
    if(k==161) return vec3(.88,.13,.15);
    if(k==162) return mix(vec3(.16,.56,.24), vec3(.42,.76,.22), a*.6+.4*noise(p.xz*2.+p.y));
    if(k==163) return vec3(.44,.27,.16);
    if(k==164) return vec3(.62,.36,.22);
    if(k==165) return mix(vec3(.96,.68,.2), vec3(.72,.42,.1), step(.5,fract((p.z+p.y+p.x)*4.)));
    if(k==166) return vec3(.02,.02,.03);
    if(k==168) return mix(vec3(.5,.66,.86), vec3(.66,.62,.84), a)*(.92+.12*step(.5,fract(p.y*.42))*step(.3,fract((p.x+p.z)*.3)));
    if(k==169) {
        vec3 c = a<.2?vec3(.98,.8,.55):a<.4?vec3(.55,.82,.78):a<.6?vec3(.98,.68,.6):a<.8?vec3(.72,.74,.95):vec3(.99,.9,.68);
        return c*(.95+.07*noise(p.zy*.8+p.x));
    }
    if(k==170) return vec3(.075,.07,.11);
    if(k==171) return vec3(.12,.42,.88);
    if(k==172) return vec3(.95,.95,.94);
    if(k==173) return vec3(.87,.14,.18);
    if(k==174) return vec3(.1,.55,.38);
    if(k==175) return vec3(.7,.74,.8);
    if(k==176) return vec3(1.,.47,.08);
    if(k==177) return vec3(.08,.66,.68);
    if(k==183) return vec3(.11,.09,.13);
    if(k==184) return vec3(1.,.8,.1);
    if(k==185) {                                                // kertas bergaris, tepi halaman terbaca
        vec3 c = mix(vec3(1.,.97,.87), vec3(.98,.88,.76), step(.02,mod(a+.001,.3)));
        return c*(n.y<.5?.78+.22*step(.5,fract(a*1.67)):1.);
    }
    if(k==186) return vec3(.05,.05,.07);
    if(k==187) {                                                // halaman raksasa: garis dan coretan utang
        vec3 c = mix(vec3(1.,.97,.86), vec3(1.,.86,.84), step(.5,a));
        if(abs(n.y)>.5) {
            float z = p.z*.75, w = .014+.0016*distance(eye,p);
            c = mix(c, vec3(.4,.62,.95), .55*(1.-smoothstep(w,w*2.,abs(fract(z)-.5)))*(1.-smoothstep(.15,.4,w)));
        } else c *= mix(.72,.86,step(.5,a));
        return c;
    }
    if(k==188) return vec3(.12,.24,.36);
    if(k==189) return vec3(.72,.4,.26);
    if(k==190) return vec3(.55,.56,.62);
    if(k==192) return vec3(.55,.85,.4);
    return vec3(.5);
}
bool menyala(int k) {return k==80||k==178||k==195||(k>=200&&k<216);}
vec3 cahaya(int k, vec3 p) {
    if(k==80) return siang(normalize(p-eye));
    if(k==178) return vec3(3.,1.5,.4);
    if(k==195) return vec3(3.,2.5,1.4);
    if(k==200) return vec3(1.35,.42,.06);                        // panah tarikan
    if(k==201) return vec3(1.25,1.22,1.05);                      // lampu depan
    if(k==202) return vec3(1.05,.07,.06);                        // lampu belakang
    if(k==203) return vec3(.1,.5,1.15);                          // panah jepitan
    if(k==204) return vec3(1.02,.98,.9);                         // kartu
    if(k==205) return vec3(.95,.2,.24);                          // kartu A
    if(k==206) return vec3(.08,.52,.98);                         // kartu B
    if(k==207) return vec3(1.3,.95,.12);                         // hitungan
    if(k==208) return vec3(.09,.07,.12);
    if(k==209) return vec3(.13,.7,.36);
    return vec3(1.);
}

void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit) {
    if(k<80)return;
    a = sceneSeed;
    if(k==187&&dot(n,eye-p)<0.) n = -n;
    vec3 c;
    vec3 v = normalize(eye-p);
    if(menyala(k)) {
        c = cahaya(k,p);
    } else {
        vec3 base = dasar(k,p,n,a);
        vec3 sc = (solar*vec4(p,1.)).xyz*.5+.5;
        sc.z -= .0009;
        float direct = 0.;
        for(int i=0;i<4;i++){
            float ang = float(i)*1.5708;
            direct += .25*texture(shade, sc+vec3(cos(ang)*.0005,sin(ang)*.0005,0.));
        }
        float l = dot(n, normalize(SURYA));
        float key = .6*smoothstep(-.28,-.02,l)+.4*smoothstep(.3,.5,l);
        vec3 light = mix(vec3(.5,.62,.84), vec3(1.16,1.03,.86), key*mix(.35,1.,direct));
        if(k==187) light = mix(vec3(.74,.8,.95), vec3(1.1,1.03,.92), n.y>.5?.9:n.y<-.5?.35:.75);
        light *= .93+.09*n.y;
        light += vec3(.07,.12,.17)*pow(1.-abs(dot(n,v)),3.);
        c = base*light;
        vec3 r = reflect(-v,n);
        if(k==188) c = mix(c, siang(r.y>0.?r:vec3(r.x,-r.y*.3,r.z))*.8, .25+.6*pow(1.-abs(dot(n,v)),2.));
        if(k>=170&&k<=177) {                                     // cat mobil mengilap
            float f = .06+.5*pow(1.-abs(dot(n,v)),4.);
            c = mix(c, siang(vec3(r.x,max(.05,r.y),r.z)), f*step(-.1,r.y));
            c += vec3(1.,.92,.8)*pow(max(0.,dot(r,normalize(SURYA))),70.)*.9*direct;
        }
        if(k==157||k==158) c += base*(.45*pow(max(0.,r.y),4.)+.7*pow(max(0.,dot(r,normalize(SURYA))),24.));
    }
    bool bebas = (k>=203&&k<=209)||(k>=240&&k<=255);
    if(!bebas) c = k==80?c:suasana(c);
    float d = distance(eye,p);
    float haze = k==80?0.:1.-exp(-.0042*max(d-26.,0.));
    if(k!=80) c = mix(c, suasana(vec3(.74,.86,.96)), haze);
    float lum = dot(c, vec3(.2126,.7152,.0722));
    c = max(vec3(0.), mix(vec3(lum), c, 1.1));
    // Netralkan kabut alpine engine yang diterapkan sesudah hook ini.
    float fogBase = 1.-exp(-mix(.0068,.00153,wide)*max(0.,d-6.));
    float f = min(.6, mix(fogBase, 1.-exp(-.014*d), storm));
    vec3 hz = mix(mix(air, vec3(1.,.745,.671), dawn*.69), vec3(.157,.261,.489), storm);
    col = max(vec3(0.), (c-f*hz)/(1.-f));
}
